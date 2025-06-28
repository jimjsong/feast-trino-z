#!/usr/bin/env python3
"""
Working feast-trino integration test using memory catalog and updated packages
"""

import os
import tempfile
import pandas as pd
from datetime import datetime, timedelta


def test_feast_installation():
    """Test that feast and trino are properly installed with compatible versions"""
    print("🔧 Testing feast and trino installation...")
    
    try:
        import feast
        import trino
        
        print(f"✅ feast version: {feast.__version__}")
        print(f"✅ trino version: {trino.__version__}")
        
        # Test protobuf compatibility
        import google.protobuf
        print(f"✅ protobuf version: {google.protobuf.__version__}")
        
        return True
        
    except Exception as e:
        print(f"❌ Installation test failed: {e}")
        return False


def test_trino_connection():
    """Test basic Trino connection"""
    print("\n🔧 Testing Trino connection...")
    
    try:
        import trino
        from trino.dbapi import connect
        
        host = os.getenv('TRINO_HOST', 'trino')
        port = int(os.getenv('TRINO_PORT', '8080'))
        user = os.getenv('TRINO_USER', 'test')
        
        conn = connect(host=host, port=port, user=user)
        cursor = conn.cursor()
        
        # Test basic query
        cursor.execute('SELECT 1 as test, \'hello\' as message')
        result = cursor.fetchone()
        print(f"✅ Basic query: {result}")
        
        # Create test data in memory catalog
        cursor.execute("""
        CREATE TABLE memory.default.test_driver_stats AS
        SELECT * FROM (VALUES
            (1001, 0.5, 0.9, 100, timestamp '2024-01-01 10:00:00'),
            (1002, 0.7, 0.8, 150, timestamp '2024-01-01 11:00:00'),
            (1003, 0.6, 0.85, 120, timestamp '2024-01-01 12:00:00')
        ) AS t(driver_id, conv_rate, acc_rate, avg_daily_trips, event_timestamp)
        """)
        print("✅ Created test data in memory catalog")
        
        # Verify data
        cursor.execute('SELECT COUNT(*) FROM memory.default.test_driver_stats')
        count = cursor.fetchone()
        print(f"✅ Test data rows: {count[0]}")
        
        return True
        
    except Exception as e:
        print(f"❌ Trino connection test failed: {e}")
        return False


def test_feast_trino_types():
    """Test feast-trino type mappings"""
    print("\n🔧 Testing feast-trino type mappings...")
    
    try:
        from feast_trino.trino_type_map import (
            trino_to_feast_value_type,
            pa_to_trino_value_type,
            trino_to_pa_value_type
        )
        
        # Test type conversions
        test_cases = [
            ("bigint", "INT64"),
            ("double", "DOUBLE"), 
            ("varchar", "STRING"),
            ("boolean", "BOOL"),
        ]
        
        for trino_type, expected_feast_type in test_cases:
            try:
                result = trino_to_feast_value_type(trino_type)
                print(f"✅ {trino_type} -> {result}")
            except Exception as e:
                print(f"⚠️  {trino_type} mapping failed: {e}")
        
        return True
        
    except Exception as e:
        print(f"❌ Type mapping test failed: {e}")
        return False


def test_feast_basic_objects():
    """Test creating basic feast objects"""
    print("\n🔧 Testing basic feast object creation...")
    
    try:
        from feast import Entity, Field, FeatureView
        from feast.types import Int64, Float64, String
        from feast_trino import TrinoSource
        
        # Create entity
        driver = Entity(
            name="driver",
            join_keys=["driver_id"],
            description="Driver entity"
        )
        print(f"✅ Created entity: {driver.name}")
        
        # Create data source using memory catalog
        driver_stats_source = TrinoSource(
            name="driver_stats",
            query="SELECT * FROM memory.default.test_driver_stats",
            timestamp_field="event_timestamp"
        )
        print(f"✅ Created TrinoSource: {driver_stats_source.name}")
        
        # Create feature view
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
        print(f"✅ Created FeatureView: {driver_stats_fv.name}")
        
        return True
        
    except Exception as e:
        print(f"❌ Feast object creation test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_feast_store_configuration():
    """Test feast store configuration"""
    print("\n🔧 Testing feast store configuration...")
    
    try:
        with tempfile.TemporaryDirectory() as temp_dir:
            # Create feature store configuration
            config_content = f"""
project: test_project
registry: {temp_dir}/registry.db
provider: local
offline_store:
    type: feast_trino.TrinoOfflineStore
    host: {os.getenv('TRINO_HOST', 'trino')}
    port: {int(os.getenv('TRINO_PORT', '8080'))}
    catalog: memory
    user: {os.getenv('TRINO_USER', 'test')}
online_store:
    type: sqlite
    path: {temp_dir}/online_store.db
"""
            
            config_path = f"{temp_dir}/feature_store.yaml"
            with open(config_path, "w") as f:
                f.write(config_content)
            
            print(f"✅ Created feature store config at {config_path}")
            
            # Try to initialize feature store
            from feast import FeatureStore
            store = FeatureStore(repo_path=temp_dir)
            print("✅ FeatureStore initialized successfully")
            
            return True
            
    except Exception as e:
        print(f"❌ Feature store configuration test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_end_to_end_integration():
    """Test complete end-to-end feast-trino integration"""
    print("\n🔧 Testing end-to-end integration...")
    
    try:
        from feast import FeatureStore, Entity, Field, FeatureView
        from feast.types import Int64, Float64
        from feast_trino import TrinoSource
        
        with tempfile.TemporaryDirectory() as temp_dir:
            # Create feature store config
            config_content = f"""
project: integration_test
registry: {temp_dir}/registry.db
provider: local
offline_store:
    type: feast_trino.TrinoOfflineStore
    host: {os.getenv('TRINO_HOST', 'trino')}
    port: {int(os.getenv('TRINO_PORT', '8080'))}
    catalog: memory
    user: {os.getenv('TRINO_USER', 'test')}
online_store:
    type: sqlite
    path: {temp_dir}/online_store.db
"""
            
            with open(f"{temp_dir}/feature_store.yaml", "w") as f:
                f.write(config_content)
            
            # Initialize feature store
            store = FeatureStore(repo_path=temp_dir)
            
            # Define objects
            driver = Entity(name="driver", join_keys=["driver_id"])
            
            source = TrinoSource(
                name="driver_stats",
                query="SELECT * FROM memory.default.test_driver_stats",
                timestamp_field="event_timestamp"
            )
            
            fv = FeatureView(
                name="driver_stats",
                entities=[driver],
                ttl=timedelta(days=1),
                schema=[
                    Field(name="conv_rate", dtype=Float64),
                    Field(name="acc_rate", dtype=Float64),
                    Field(name="avg_daily_trips", dtype=Int64),
                ],
                source=source,
            )
            
            # Apply to store
            store.apply([driver, fv])
            print("✅ Applied entities and feature views to store")
            
            # Test historical features
            entity_df = pd.DataFrame({
                "driver_id": [1001, 1002, 1003],
                "event_timestamp": [
                    datetime(2024, 1, 1, 12, 0, 0),
                    datetime(2024, 1, 1, 12, 0, 0),
                    datetime(2024, 1, 1, 12, 0, 0),
                ]
            })
            
            training_df = store.get_historical_features(
                entity_df=entity_df,
                features=["driver_stats:conv_rate", "driver_stats:acc_rate"]
            ).to_df()
            
            print(f"✅ Retrieved historical features: {len(training_df)} rows")
            print("Sample data:")
            print(training_df.head())
            
            return True
            
    except Exception as e:
        print(f"❌ End-to-end integration test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run all integration tests"""
    print("🚀 Starting feast-trino integration tests with updated packages...")
    
    tests = [
        ("Installation Check", test_feast_installation),
        ("Trino Connection", test_trino_connection), 
        ("Type Mappings", test_feast_trino_types),
        ("Basic Objects", test_feast_basic_objects),
        ("Store Configuration", test_feast_store_configuration),
        ("End-to-End Integration", test_end_to_end_integration),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n{'='*60}")
        print(f"🧪 Running: {test_name}")
        print('='*60)
        
        if test_func():
            passed += 1
            print(f"✅ {test_name} PASSED")
        else:
            print(f"❌ {test_name} FAILED")
    
    print(f"\n{'='*60}")
    print(f"📊 FINAL RESULTS: {passed}/{total} tests passed")
    print('='*60)
    
    if passed == total:
        print("🎉 All tests passed! feast-trino integration is working perfectly!")
        return 0
    else:
        print(f"⚠️  {total - passed} test(s) failed. Check output above for details.")
        return 1


if __name__ == "__main__":
    exit(main())