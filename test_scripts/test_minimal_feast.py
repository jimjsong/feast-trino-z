#!/usr/bin/env python3
"""
Minimal feast-trino integration test with core functionality only
"""

import os
import tempfile
import pandas as pd
from datetime import datetime, timedelta


def test_core_imports():
    """Test that we can import core feast and feast-trino modules"""
    print("🔧 Testing core imports...")
    
    try:
        import feast
        print(f"✅ feast imported successfully (version: {feast.__version__})")
        
        import trino
        print(f"✅ trino imported successfully (version: {trino.__version__})")
        
        # Test feast-trino specific imports
        from feast_trino.trino_type_map import trino_to_feast_value_type
        print("✅ feast_trino.trino_type_map imported successfully")
        
        # Test type mapping
        result = trino_to_feast_value_type('bigint')
        print(f"✅ Type mapping test: bigint -> {result}")
        
        return True
        
    except Exception as e:
        print(f"❌ Import test failed: {e}")
        return False


def test_trino_connection():
    """Test direct Trino connection"""
    print("\n🔧 Testing Trino connection...")
    
    try:
        import trino
        from trino.dbapi import connect
        
        host = os.getenv('TRINO_HOST', 'localhost')
        port = int(os.getenv('TRINO_PORT', '8080'))
        user = os.getenv('TRINO_USER', 'test')
        
        conn = connect(host=host, port=port, user=user)
        cursor = conn.cursor()
        
        # Test basic query
        cursor.execute('SELECT 1 as test')
        result = cursor.fetchone()
        print(f"✅ Basic query works: {result}")
        
        # Test data query
        cursor.execute('SELECT COUNT(*) FROM postgresql.test_data.driver_hourly_stats')
        count = cursor.fetchone()
        print(f"✅ Test data query works: {count[0]} rows found")
        
        # Test a sample data query
        cursor.execute('SELECT driver_id, conv_rate FROM postgresql.test_data.driver_hourly_stats LIMIT 3')
        sample_data = cursor.fetchall()
        print(f"✅ Sample data: {sample_data}")
        
        return True
        
    except Exception as e:
        print(f"❌ Trino connection test failed: {e}")
        return False


def test_feast_trino_source():
    """Test creating a TrinoSource without full feast integration"""
    print("\n🔧 Testing TrinoSource creation...")
    
    try:
        # Import what we need
        from feast_trino.trino_source import TrinoSource
        
        # Create a simple TrinoSource
        source = TrinoSource(
            name="test_source",
            query="SELECT * FROM postgresql.test_data.driver_hourly_stats",
            timestamp_field="event_timestamp"
        )
        
        print(f"✅ TrinoSource created: {source.name}")
        print(f"   Query: {source.query}")
        print(f"   Timestamp field: {source.timestamp_field}")
        
        return True
        
    except Exception as e:
        print(f"❌ TrinoSource test failed: {e}")
        return False


def test_feast_basic_functionality():
    """Test basic feast functionality that doesn't require full setup"""
    print("\n🔧 Testing basic feast functionality...")
    
    try:
        from feast import Entity, Field
        from feast.types import Int64, Float64, String
        
        # Create a simple entity
        driver = Entity(
            name="driver",
            join_keys=["driver_id"],
            description="Driver entity for testing"
        )
        
        print(f"✅ Entity created: {driver.name}")
        print(f"   Join keys: {driver.join_keys}")
        
        # Create some fields
        fields = [
            Field(name="conv_rate", dtype=Float64),
            Field(name="acc_rate", dtype=Float64),
            Field(name="avg_daily_trips", dtype=Int64),
        ]
        
        print(f"✅ Fields created: {[f.name for f in fields]}")
        
        return True
        
    except Exception as e:
        print(f"❌ Basic feast functionality test failed: {e}")
        return False


def main():
    """Run all minimal tests"""
    print("🚀 Starting minimal feast-trino tests...")
    
    tests = [
        ("Core Imports", test_core_imports),
        ("Trino Connection", test_trino_connection),
        ("TrinoSource", test_feast_trino_source),
        ("Basic Feast", test_feast_basic_functionality),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n{'='*50}")
        print(f"Running: {test_name}")
        print('='*50)
        
        if test_func():
            passed += 1
            print(f"✅ {test_name} PASSED")
        else:
            print(f"❌ {test_name} FAILED")
    
    print(f"\n{'='*50}")
    print(f"RESULTS: {passed}/{total} tests passed")
    print('='*50)
    
    if passed == total:
        print("🎉 All tests passed! feast-trino integration is working!")
        return 0
    else:
        print("❌ Some tests failed. Check the output above for details.")
        return 1


if __name__ == "__main__":
    exit(main())