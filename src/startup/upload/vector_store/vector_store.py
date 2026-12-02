from typing import Protocol
import os
from dotenv import load_dotenv
import weaviate
from weaviate.classes.init import Auth

load_dotenv()

class VectorStore(Protocol):
    '''
    Defines the interface for a basic store
    '''
    def get_name(self) -> bool: ...
    def get_connection(self) -> object: ...

class WeaviateStore:
    def __init__(self):
        self.url = os.environ["WEAVIATE_URL"]
        self.api_key = os.environ["WEAVIATE_API_KEY"]

        client = weaviate.connect_to_weaviate_cloud(
            cluster_url=os.environ["WEAVIATE_URL"],
            auth_credentials=Auth.api_key(os.environ["WEAVIATE_API_KEY"]),
        )

        self.client = client

    def get_connection(self):
        return self.client