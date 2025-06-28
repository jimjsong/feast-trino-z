#!/usr/bin/env python3
"""
Test script to verify Trino connection and basic functionality
"""

import os
import time
import trino
from trino.dbapi import connect


def test_trino_connection():
    """Test basic Trino connection and queries"""
    
    # Connection parameters
    host = os.getenv('TRINO_HOST', 'localhost')
    port = int(os.getenv('TRINO_PORT', '8080'))
    user = os.getenv('TRINO_USER', 'test')
    
    print(f"Connecting to Trino at {host}:{port} as user {user}")
    
    try:
        # Create connection
        conn = connect(host=host, port=port, user=user)
        cursor = conn.cursor()
        
        # Test basic query
        print("Testing basic query...")
        cursor.execute('SELECT 1 as test_column')
        result = cursor.fetchone()
        print(f"✅ Basic query result: {result}")
        
        # Show catalogs
        print("\nShowing available catalogs...")
        cursor.execute('SHOW CATALOGS')
        catalogs = cursor.fetchall()
        print(f"✅ Available catalogs: {[row[0] for row in catalogs]}")
        
        # Test PostgreSQL catalog if available
        if any('postgresql' in str(row) for row in catalogs):
            print("\nTesting PostgreSQL catalog...")
            cursor.execute('SHOW SCHEMAS FROM postgresql')
            schemas = cursor.fetchall()
            print(f"✅ PostgreSQL schemas: {[row[0] for row in schemas]}")
            
            # Test sample data query
            try:
                cursor.execute('SELECT COUNT(*) FROM postgresql.test_data.driver_hourly_stats')
                count = cursor.fetchone()
                print(f"✅ Sample data count: {count[0]} rows")
            except Exception as e:
                print(f"⚠️  Sample data not ready yet: {e}")
        
        print("\n✅ All Trino connection tests passed!")
        return True
        
    except Exception as e:
        print(f"❌ Trino connection test failed: {e}")
        return False


def wait_for_trino(max_attempts=30, delay=5):
    """Wait for Trino to be ready"""
    print("Waiting for Trino to be ready...")
    
    for attempt in range(max_attempts):
        try:
            host = os.getenv('TRINO_HOST', 'localhost')
            port = int(os.getenv('TRINO_PORT', '8080'))
            user = os.getenv('TRINO_USER', 'test')
            
            conn = connect(host=host, port=port, user=user)
            cursor = conn.cursor()
            cursor.execute('SELECT 1')
            cursor.fetchone()
            print("✅ Trino is ready!")
            return True
            
        except Exception as e:
            print(f"Attempt {attempt + 1}/{max_attempts}: Trino not ready yet ({e})")
            time.sleep(delay)
    
    print("❌ Trino failed to become ready")
    return False


if __name__ == "__main__":
    print("🚀 Starting Trino connection tests...")
    
    # Wait for Trino to be ready
    if wait_for_trino():
        # Run connection tests
        test_trino_connection()
    else:
        print("❌ Cannot proceed with tests - Trino is not available")
        exit(1)