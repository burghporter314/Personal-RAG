from .vector_store import VectorStore
from src.startup.data_reader.extractor import Extractor
from weaviate.classes.config import Configure, Property, DataType
from sentence_transformers import SentenceTransformer
from weaviate.util import generate_uuid5

class VectorUpload:
    def __init__(self, vector_store: VectorStore):
        self.vector_store = vector_store

    def upload(self, Extractor):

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