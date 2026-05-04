"""
Test schema validation for issue-002.
Validates all 12 tables exist with expected columns.
"""
from sqlalchemy import inspect, create_engine
from dotenv import load_dotenv
import os
import pytest

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

@pytest.fixture(scope="module")
def engine():
    return create_engine(DATABASE_URL)

@pytest.fixture(scope="module")
def inspector(engine):
    with engine.connect() as conn:
        yield inspect(conn)

def test_all_12_tables_exist(inspector):
    """Test that all 12 tables are present in the database."""
    expected_tables = [
        "studies",
        "protocol_documents",
        "ecrf_specifications",
        "review_queue",
        "feedback_log",
        "data_queries",
        "patients",
        "sites",
        "risk_scores",
        "site_alerts",
        "audit_log",
        "users",
    ]
    actual_tables = inspector.get_table_names()
    for table in expected_tables:
        assert table in actual_tables, f"Table '{table}' not found in database"

def test_ecrf_specifications_columns(inspector):
    """Spot-check key columns on ecrf_specifications table."""
    columns = {col["name"] for col in inspector.get_columns("ecrf_specifications")}
    expected_columns = [
        "id", "study_id", "document_id", "field_name",
        "cdash_variable", "data_type", "domain", "required",
        "permissible_values", "edit_check", "confidence_score",
        "validation_status", "rave_ecrf_id", "created_at"
    ]
    for col in expected_columns:
        assert col in columns, f"Column '{col}' not found in ecrf_specifications"

def test_review_queue_columns(inspector):
    """Spot-check key columns on review_queue table."""
    columns = {col["name"] for col in inspector.get_columns("review_queue")}
    expected_columns = [
        "id", "agent_type", "item_id", "study_id", "item_data",
        "confidence_score", "status", "rejection_reason",
        "correction_context", "created_at", "resolved_at"
    ]
    for col in expected_columns:
        assert col in columns, f"Column '{col}' not found in review_queue"

def test_feedback_log_columns(inspector):
    """Spot-check key columns on feedback_log table."""
    columns = {col["name"] for col in inspector.get_columns("feedback_log")}
    expected_columns = [
        "id", "agent_type", "study_id", "original_extraction",
        "correction", "reviewer_id", "created_at", "embedded_at"
    ]
    for col in expected_columns:
        assert col in columns, f"Column '{col}' not found in feedback_log"
