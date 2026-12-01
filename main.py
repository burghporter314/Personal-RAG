import os
import weaviate
from weaviate.classes.init import Auth
from dotenv import load_dotenv
from weaviate.classes.config import Configure, Property, DataType
from sentence_transformers import SentenceTransformer
from weaviate.classes.query import MetadataQuery
import ollama
from weaviate.util import generate_uuid5

from src.startup.configuration import Config

load_dotenv()

# Load config instance
param_config = Config()

weaviate_url = os.environ["WEAVIATE_URL"]
weaviate_api_key = os.environ["WEAVIATE_API_KEY"]

COLLECTION = param_config.data["weaviate"]["collection"]
LLM_MODEL = param_config.data["system"]["model"]
QUESTION = "What is my education history?"

with open("facts.txt") as f:
    facts = [line.strip() for line in f if line.strip()]

embedder = SentenceTransformer("all-MiniLM-L6-v2")
vectors = embedder.encode(facts, normalize_embeddings=True)

# Connect to Weaviate Cloud
with weaviate.connect_to_weaviate_cloud(
    cluster_url=weaviate_url,
    auth_credentials=Auth.api_key(weaviate_api_key),
) as client:

    if not client.collections.exists(COLLECTION):
        client.collections.create(
            COLLECTION,
            vectorizer_config=Configure.Vectorizer.none(),
            properties=[Property(name="text", data_type=DataType.TEXT)],
        )

    facts_col = client.collections.get(COLLECTION)

    with facts_col.batch.dynamic() as batch:
        for text, vec in zip(facts, vectors):
            batch.add_object(properties={"text": text}, vector=vec.tolist(), uuid=generate_uuid5(text))

    if facts_col.batch.failed_objects:
        print("Some objects failed:", facts_col.batch.failed_objects[:3])


client = weaviate.connect_to_weaviate_cloud(
    cluster_url=os.environ["WEAVIATE_URL"],
    auth_credentials=Auth.api_key(os.environ["WEAVIATE_API_KEY"]),
)

try:
    facts_col = client.collections.get(COLLECTION)

    def retrieve(question, k = 5):
        qvec = embedder.encode(question, normalize_embeddings=True).tolist()
        res = facts_col.query.near_vector(
            near_vector=qvec,
            limit=k,
            return_metadata=MetadataQuery(distance=True),
        )
        return [(o.properties["text"], o.metadata.distance) for o in res.objects]

    def ask(question):
        hits = retrieve(question)
        context = "\n".join(f"- {text}" for text, _ in hits)
        response = ollama.chat(
            model=LLM_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": "Answer using only the facts provided. If the facts don't contain the answer, say you don't know."
                },
                {
                    "role": "user",
                    "content": f"<facts>\n{context}\n</facts>\n\nQuestion: {question}",
                }
            ]
        )
        return response["message"]["content"]

    for text, dist in retrieve (QUESTION):
        print(f"{dist:.3f} {text}")

    print(ask(QUESTION))
finally:
    client.close()