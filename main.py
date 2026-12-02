import os
import weaviate
from weaviate.classes.init import Auth
from weaviate.classes.query import MetadataQuery
import ollama

from src.startup.configuration import Config

# Load config instance
param_config = Config()



COLLECTION = param_config.data["weaviate"]["collection"]
LLM_MODEL = param_config.data["system"]["model"]
QUESTION = "What is my education history?"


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