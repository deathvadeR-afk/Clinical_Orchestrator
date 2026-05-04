import json
import pytest
from pathlib import Path
from collections import Counter

DATASET_PATH = "data/apex_301_dataset.json"
REQUIRED_FIELDS = ["patient_id", "site_id", "visit_data", "lab_values", "adverse_events", "anomaly_type"]


@pytest.fixture
def dataset():
    """Load and return the dataset."""
    path = Path(DATASET_PATH)
    assert path.exists(), f"Dataset file not found at {DATASET_PATH}"
    
    with open(path, "r") as f:
        data = json.load(f)
    
    return data


def test_dataset_file_exists():
    """Test that the dataset file exists."""
    path = Path(DATASET_PATH)
    assert path.exists(), f"Dataset file not found at {DATASET_PATH}"


def test_dataset_is_valid_json(dataset):
    """Test that the dataset is valid JSON and is a list."""
    assert isinstance(dataset, list), "Dataset should be a JSON array"


def test_dataset_has_200_patients(dataset):
    """Test that the dataset contains exactly 200 patients."""
    total_patients = len(dataset)
    assert total_patients == 200, f"Expected 200 patients, got {total_patients}"


def test_dataset_has_8_unique_sites(dataset):
    """Test that the dataset contains exactly 8 unique sites."""
    site_ids = [record.get("site_id") for record in dataset if "site_id" in record]
    unique_sites = set(site_ids)
    assert len(unique_sites) == 8, f"Expected 8 unique sites, got {len(unique_sites)}"
    
    # Check site IDs follow expected pattern
    expected_sites = {f"SITE-{i:03d}" for i in range(1, 9)}
    assert unique_sites == expected_sites, f"Site IDs mismatch. Expected {expected_sites}, got {unique_sites}"


def test_dataset_has_147_anomalies(dataset):
    """Test that the dataset contains at least 147 anomalies."""
    anomalies = [
        record for record in dataset 
        if record.get("anomaly_type") is not None
    ]
    total_anomalies = len(anomalies)
    assert total_anomalies >= 147, f"Expected ≥147 anomalies, got {total_anomalies}"
    
    # Check anomaly types are valid
    anomaly_types = Counter([a["anomaly_type"] for a in anomalies if "anomaly_type" in a])
    valid_types = {"missing_data", "out_of_range", "inconsistent_entry", "invalid_site", "missing_visit", "lab_unit_mismatch", "duplicate_patient", "future_date"}
    
    for a_type in anomaly_types.keys():
        assert a_type in valid_types, f"Invalid anomaly type: {a_type}"


def test_dataset_has_required_fields(dataset):
    """Test that all records have required fields."""
    for i, record in enumerate(dataset):
        for field in REQUIRED_FIELDS:
            assert field in record, f"Record {i} (patient_id: {record.get('patient_id')}) missing field: {field}"


def test_dataset_patient_ids_unique(dataset):
    """Test that all patient IDs are unique."""
    patient_ids = [record.get("patient_id") for record in dataset if "patient_id" in record]
    assert len(patient_ids) == len(set(patient_ids)), "Duplicate patient IDs found"


def test_dataset_site_distribution(dataset):
    """Test that patients are distributed across sites (no empty sites)."""
    site_counts = Counter([record.get("site_id") for record in dataset if "site_id" in record])
    
    for site, count in site_counts.items():
        assert count > 0, f"Site {site} has no patients"
    
    # Check approximate distribution (200 patients / 8 sites = 25 per site)
    for site, count in site_counts.items():
        assert 20 <= count <= 30, f"Site {site} has {count} patients (expected ~25)"


def test_dataset_anomaly_distribution(dataset):
    """Test that anomalies are spread across sites."""
    anomalies = [
        record for record in dataset 
        if record.get("anomaly_type") is not None
    ]
    
    anomaly_sites = Counter([a["site_id"] for a in anomalies if "site_id" in a])
    
    # Check that at least some sites have anomalies
    assert len(anomaly_sites) > 0, "No anomalies found in any site"
    
    # Check that anomalies are not all in one site
    max_anomalies_per_site = max(anomaly_sites.values()) if anomaly_sites else 0
    assert max_anomalies_per_site < 147, "All anomalies are in a single site"
