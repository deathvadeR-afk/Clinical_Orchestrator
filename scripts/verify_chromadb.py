import sys
import os

# Add workspace root to Python path to resolve 'shared' module
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from shared.chromadb_client import get_chroma_client, get_or_create_collections

def verify_chromadb():
    """Verify ChromaDB setup: list collections, check cdisc_cdash count ≥500."""
    try:
        client = get_chroma_client()
        print("Successfully connected to ChromaDB.")
    except Exception as e:
        print(f"Failed to connect to ChromaDB: {e}")
        return False
    
    # List all collections
    collections = client.list_collections()
    print(f"\nFound {len(collections)} collection(s):")
    for coll in collections:
        print(f"  - {coll.name}")
    
    # Get required collections
    try:
        cdisc_cdash, feedback_exemplars, protocol_chunks = get_or_create_collections(client)
    except Exception as e:
        print(f"Failed to get/create collections: {e}")
        return False
    
    # Verify cdisc_cdash count
    cdash_count = cdisc_cdash.count()
    print(f"\ncdisc_cdash collection count: {cdash_count}")
    if cdash_count < 500:
        print(f"ERROR: cdisc_cdash count ({cdash_count}) is less than required 500.")
        return False
    else:
        print("PASS: cdisc_cdash has ≥500 documents.")
    
    # Print collection details
    print("\nCollection Details:")
    for name, coll in [
        ("cdisc_cdash", cdisc_cdash),
        ("feedback_exemplars", feedback_exemplars),
        ("protocol_chunks", protocol_chunks)
    ]:
        count = coll.count()
        print(f"  {name}: {count} document(s)")
    
    # Test a sample query
    print("\nSample query for 'adverse event':")
    try:
        results = cdisc_cdash.query(
            query_texts=["adverse event"],
            n_results=5
        )
        if results and results.get("ids"):
            print(f"Top 5 results (IDs): {results['ids'][0]}")
            # Check if any result has domain=AE
            for i, metadata in enumerate(results.get("metadatas", [[]])[0]):
                if metadata.get("domain") == "AE":
                    print(f"Found AE domain result at index {i}")
                    break
        else:
            print("No results found for query.")
    except Exception as e:
        print(f"Query failed: {e}")
    
    print("\nChromaDB verification completed successfully.")
    return True

if __name__ == "__main__":
    success = verify_chromadb()
    sys.exit(0 if success else 1)
