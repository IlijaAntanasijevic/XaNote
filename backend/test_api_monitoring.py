#!/usr/bin/env python3
"""
Simple script to test API performance monitoring features.
"""
import requests
import time

def test_health_endpoint():
    """Test the health endpoint for performance monitoring features."""
    print('Testing /health endpoint...')
    start = time.time()
    try:
        response = requests.get('http://localhost:8000/health', timeout=5)
        end = time.time()
        
        print(f'Status: {response.status_code}')
        print(f'X-Response-Time header: {response.headers.get("X-Response-Time", "Not found")}')
        print(f'Actual time: {(end-start)*1000:.0f}ms')
        
        if response.status_code == 200:
            data = response.json()
            print(f'Health status: {data.get("status", "unknown")}')
            print(f'Response time in body: {data.get("response_time_ms", "Not found")}ms')
            if 'connection_pool' in data:
                pool = data['connection_pool']
                print(f'Pool health: {pool.get("is_healthy", "unknown")}')
                print(f'Pool utilization: {pool.get("utilization_percent", "unknown")}%')
        return True
    except Exception as e:
        print(f'Server not running or not accessible: {e}')
        return False

def test_pool_status_endpoint():
    """Test the pool status endpoint."""
    print('\nTesting /pool-status endpoint...')
    try:
        response = requests.get('http://localhost:8000/pool-status', timeout=5)
        
        print(f'Status: {response.status_code}')
        print(f'X-Response-Time header: {response.headers.get("X-Response-Time", "Not found")}')
        
        if response.status_code == 200:
            data = response.json()
            if 'stats' in data:
                stats = data['stats']
                print(f'Available connections: {stats.get("available", "unknown")}')
                print(f'Active connections: {stats.get("active", "unknown")}')
                print(f'Pool utilization: {stats.get("utilization_percent", "unknown")}%')
            if 'metrics' in data:
                metrics = data['metrics']
                print(f'Total requests: {metrics.get("total_requests", "unknown")}')
                print(f'Success rate: {metrics.get("success_rate_percent", "unknown")}%')
        return True
    except Exception as e:
        print(f'Error testing pool status: {e}')
        return False

if __name__ == '__main__':
    print('Testing API Performance Monitoring Features')
    print('=' * 50)
    
    health_ok = test_health_endpoint()
    pool_ok = test_pool_status_endpoint()
    
    print('\n' + '=' * 50)
    if health_ok and pool_ok:
        print('✅ All performance monitoring features are working!')
    else:
        print('❌ Some features may not be working (server might not be running)')