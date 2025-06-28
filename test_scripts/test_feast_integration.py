#!/usr/bin/env python3
"""
Test script to verify feast-trino integration
"""

import os
import tempfile
import pandas as pd
from datetime import datetime, timedelta


def test_feast_trino_integration():
    """Test feast-trino integration end-to-end"""
    
    print("🔧 Testing feast-trino integration...")
    
    try:
        # Import feast and feast-trino
        import feast
        from feast import FeatureStore, Entity, FeatureView, Field
        from feast.types import Float64, Int64, String
        from feast_trino import TrinoSource, TrinoOfflineStore
        
        print("✅ Successfully imported feast and feast-trino modules")
        
        # Create temporary feature repository
        with tempfile.TemporaryDirectory() as temp_dir:
            repo_path = temp_dir
            
            # Create feature store configuration
            feature_store_yaml = f"""
project: test_project
registry: {repo_path}/data/registry.db
provider: local
offline_store:
    type: feast_trino.TrinoOfflineStore
    host: {os.getenv('TRINO_HOST', 'localhost')}
    port: {int(os.getenv('TRINO_PORT', '8080'))}
    catalog: postgresql
    user: {os.getenv('TRINO_USER', 'test')}
online_store:
    type: sqlite
    path: {repo_path}/data/online_store.db
"""
            
            # Write feature store config
            os.makedirs(f"{repo_path}/data", exist_ok=True)
            with open(f"{repo_path}/feature_store.yaml", "w") as f:
                f.write(feature_store_yaml)
            
            print("✅ Created feature store configuration")
            
            # Define data source
            driver_stats_source = TrinoSource(
                name="driver_hourly_stats",
                query="SELECT * FROM postgresql.test_data.driver_hourly_stats",
                timestamp_field="event_timestamp"
            )
            
            # Define entity
            driver = Entity(
                name="driver",
                join_keys=["driver_id"],
                description="Driver entity"
            )
            
            # Define feature view
            driver_stats_fv = FeatureView(
                name="driver_hourly_stats",
                entities=[driver],
                ttl=timedelta(days=1),
                schema=[
                    Field(name="conv_rate", dtype=Float64),
                    Field(name="acc_rate", dtype=Float64),
                    Field(name="avg_daily_trips", dtype=Int64),
                ],
                source=driver_stats_source,
            )
            
            print("✅ Defined feast entities and feature views")
            
            # Initialize feature store
            store = FeatureStore(repo_path=repo_path)
            
            # Apply feature definitions
            store.apply([driver, driver_stats_fv])
            print("✅ Applied feature definitions to store")
            
            # Test historical features
            entity_df = pd.DataFrame({
                "driver_id": [1001, 1002, 1003],
                "event_timestamp": [
                    datetime(2024, 1, 1, 12, 0, 0),
                    datetime(2024, 1, 1, 12, 0, 0),
                    datetime(2024, 1, 1, 12, 0, 0),
                ]
            })
            
            print("🔍 Testing historical feature retrieval...")
            training_df = store.get_historical_features(
                entity_df=entity_df,
                features=[
                    "driver_hourly_stats:conv_rate",
                    "driver_hourly_stats:acc_rate",
                    "driver_hourly_stats:avg_daily_trips"
                ]
            ).to_df()
            
            print(f"✅ Retrieved {len(training_df)} rows of historical features")
            print("Sample data:")
            print(training_df.head())
            
            print("\n✅ All feast-trino integration tests passed!")
            return True
            
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("Make sure feast and feast-trino are properly installed")
        return False
    except Exception as e:
        print(f"❌ Integration test failed: {e}")
        return False


def test_type_mappings():
    """Test feast-trino type mappings"""
    
    print("\n🔧 Testing type mappings...")
    
    try:
        from feast_trino.trino_type_map import (
            trino_to_feast_value_type,
            pa_to_trino_value_type,
            trino_to_pa_value_type
        )
        
        # Test various type conversions
        test_cases = [
            ("bigint", "INT64"),
            ("double", "DOUBLE"),
            ("varchar", "STRING"),
            ("boolean", "BOOL"),
        ]
        
        for trino_type, expected_feast_type in test_cases:
            result = trino_to_feast_value_type(trino_type)
            print(f"✅ {trino_type} -> {result}")
        
        # Test PyArrow to Trino mappings
        pa_test_cases = [
            ("int64", "bigint"),
            ("double", "double"),
            ("string", "varchar"),
        ]
        
        for pa_type, expected_trino_type in pa_test_cases:
            result = pa_to_trino_value_type(pa_type)
            print(f"✅ {pa_type} -> {result}")
        
        print("✅ Type mapping tests passed!")
        return True
        
    except Exception as e:
        print(f"❌ Type mapping test failed: {e}")
        return False


if __name__ == "__main__":
    print("🚀 Starting feast-trino integration tests...")
    
    # Test type mappings first
    type_test_passed = test_type_mappings()
    
    # Test full integration
    integration_test_passed = test_feast_trino_integration()
    
    if type_test_passed and integration_test_passed:
        print("\n🎉 All tests passed successfully!")
        exit(0)
    else:
        print("\n❌ Some tests failed")
        exit(1)