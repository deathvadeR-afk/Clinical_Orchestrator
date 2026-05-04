import json
import sys
from collections import Counter
from pathlib import Path

def load_and_validate_dataset(dataset_path: str = "data/apex_301_dataset.json"):
    """Load and validate the APEX-301 synthetic dataset, printing summary statistics."""
    path = Path(dataset_path)
    
    # Check if file exists
    if not path.exists():
        print(f"❌ Error: Dataset file not found at {dataset_path}")
        return False
    
    # Load JSON data
    try:
        with open(path, "r") as f:
            dataset = json.load(f)
    except json.JSONDecodeError as e:
        print(f"❌ Error: Invalid JSON in dataset file: {e}")
        return False
    except Exception as e:
        print(f"❌ Error loading dataset: {e}")
        return False
    
    # Validate dataset structure
    if not isinstance(dataset, list):
        print("❌ Error: Dataset should be a JSON array")
        return False
    
    # Calculate statistics
    total_patients = len(dataset)
    site_ids = [record.get("site_id") for record in dataset if "site_id" in record]
    unique_sites = set(site_ids)
    site_counts = Counter(site_ids)
    
    # Count anomalies (records with non-null anomaly_type)
    anomalies = [
        record for record in dataset 
        if record.get("anomaly_type") is not None
    ]
    total_anomalies = len(anomalies)
    anomaly_types = Counter([a["anomaly_type"] for a in anomalies if "anomaly_type" in a])
    
    # Check for required fields in first record
    required_fields = ["patient_id", "site_id", "visit_data", "lab_values", "adverse_events", "anomaly_type"]
    if dataset:
        first_record = dataset[0]
        missing_fields = [field for field in required_fields if field not in first_record]
    else:
        missing_fields = required_fields
    
    # Print summary
    print("=" * 60)
    print("APEX-301 Dataset Validation Summary")
    print("=" * 60)
    print(f"📁 Dataset path: {dataset_path}")
    print(f"👥 Total patients: {total_patients}")
    print(f"🏥 Unique sites: {len(unique_sites)} (Expected: 8)")
    for site, count in sorted(site_counts.items()):
        print(f"   - {site}: {count} patients")
    
    print(f"⚠️  Total anomalies: {total_anomalies} (Expected: 147)")
    if anomaly_types:
        print("   Anomaly type breakdown:")
        for a_type, count in anomaly_types.most_common():
            print(f"   - {a_type}: {count}")
    
    print(f"📋 Required fields present: {not missing_fields}")
    if missing_fields:
        print(f"   Missing fields: {missing_fields}")
    
    # Validation checks
    print("\n" + "=" * 60)
    print("Validation Results")
    print("=" * 60)
    
    all_valid = True
    
    # Check total patients
    if total_patients == 200:
        print("✅ Total patients: 200 (PASS)")
    else:
        print(f"❌ Total patients: {total_patients} (FAIL - Expected 200)")
        all_valid = False
    
    # Check unique sites
    if len(unique_sites) == 8:
        print("✅ Unique sites: 8 (PASS)")
    else:
        print(f"❌ Unique sites: {len(unique_sites)} (FAIL - Expected 8)")
        all_valid = False
    
    # Check anomalies
    if total_anomalies >= 147:
        print(f"✅ Total anomalies: {total_anomalies} (PASS - ≥147)")
    else:
        print(f"❌ Total anomalies: {total_anomalies} (FAIL - Expected ≥147)")
        all_valid = False
    
    # Check required fields
    if not missing_fields:
        print("✅ Required fields present (PASS)")
    else:
        print(f"❌ Missing required fields: {missing_fields} (FAIL)")
        all_valid = False
    
    print("\n" + "=" * 60)
    if all_valid:
        print("🎉 All validation checks PASSED!")
    else:
        print("⚠️  Some validation checks FAILED")
    print("=" * 60)
    
    return all_valid

if __name__ == "__main__":
    dataset_path = sys.argv[1] if len(sys.argv) > 1 else "data/apex_301_dataset.json"
    success = load_and_validate_dataset(dataset_path)
    sys.exit(0 if success else 1)
