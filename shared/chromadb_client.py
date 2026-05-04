import os
import chromadb
from chromadb.config import Settings
from dotenv import load_dotenv

load_dotenv()

def get_chroma_client() -> chromadb.PersistentClient:
    """
    Returns a ChromaDB PersistentClient configured with the path from CHROMADB_PATH env var.
    Defaults to './data/chromadb' if not set.
    """
    chromadb_path = os.getenv("CHROMADB_PATH", "./data/chromadb")
    # Ensure the directory exists
    os.makedirs(chromadb_path, exist_ok=True)
    return chromadb.PersistentClient(
        path=chromadb_path,
        settings=Settings(allow_reset=True)
    )

def get_or_create_collections(client: chromadb.PersistentClient):
    """
    Get or create the 3 required ChromaDB collections:
    - cdisc_cdash
    - feedback_exemplars
    - protocol_chunks
    """
    cdisc_cdash = client.get_or_create_collection(
        name=os.getenv("CHROMA_CDASH_COLLECTION", "cdisc_cdash")
    )
    feedback_exemplars = client.get_or_create_collection(
        name=os.getenv("CHROMA_EXEMPLAR_COLLECTION", "feedback_exemplars")
    )
    protocol_chunks = client.get_or_create_collection(
        name=os.getenv("CHROMA_PROTOCOL_COLLECTION", "protocol_chunks")
    )
    return cdisc_cdash, feedback_exemplars, protocol_chunks
