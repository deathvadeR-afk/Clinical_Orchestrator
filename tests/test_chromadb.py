import sys
import os
import pytest

# Add workspace root to Python path to resolve 'shared' module
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from shared.chromadb_client import get_chroma_client, get_or_create_collections

@pytest.fixture(scope="module")
def chroma_client():
    return get_chroma_client()

@pytest.fixture(scope="module")
def collections(chroma_client):
    return get_or_create_collections(chroma_client)

def test_cdisc_cdash_collection_exists(collections):
    """Test that cdisc_cdash collection exists."""
    cdisc_cdash, _, _ = collections
    assert cdisc_cdash is not None
    assert cdisc_cdash.name == "cdisc_cdash"

def test_feedback_exemplars_collection_exists(collections):
    """Test that feedback_exemplars collection exists."""
    _, feedback_exemplars, _ = collections
    assert feedback_exemplars is not None
    assert feedback_exemplars.name == "feedback_exemplars"

def test_protocol_chunks_collection_exists(collections):
    """Test that protocol_chunks collection exists."""
    _, _, protocol_chunks = collections
    assert protocol_chunks is not None
    assert protocol_chunks.name == "protocol_chunks"

def test_cdisc_cdash_count_above_threshold(collections):
    """Test that cdisc_cdash collection has ≥500 documents."""
    cdisc_cdash, _, _ = collections
    count = cdisc_cdash.count()
    assert count >= 500, f"cdisc_cdash count is {count}, expected ≥500"

def test_ae_query_returns_ae_domain(collections):
    """Test that query for 'adverse event' returns document with domain=AE in top-5."""
    cdisc_cdash, _, _ = collections
    results = cdisc_cdash.query(
        query_texts=["adverse event"],
        n_results=5
    )
    assert results is not None
    assert "metadatas" in results
    metadatas = results["metadatas"][0]
    # Check if any of the top 5 results has domain=AE
    ae_found = any(meta.get("domain") == "AE" for meta in metadatas)
    assert ae_found, "No AE domain document found in top 5 results for 'adverse event'"

def test_feedback_exemplars_collection_empty(collections):
    """Test that feedback_exemplars collection is empty (ready for runtime writes)."""
    _, feedback_exemplars, _ = collections
    count = feedback_exemplars.count()
    assert count == 0, f"feedback_exemplars should be empty, found {count} documents"

def test_protocol_chunks_collection_empty(collections):
    """Test that protocol_chunks collection is empty (ready for runtime writes)."""
    _, _, protocol_chunks = collections
    count = protocol_chunks.count()
    assert count == 0, f"protocol_chunks should be empty, found {count} documents"
