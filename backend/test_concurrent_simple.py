#!/usr/bin/env python3
"""
Simple Concurrent Request Handling Test

A focused test for concurrent request handling that runs quickly
and validates the core requirements.
"""
import asyncio
import time
import sys
import os
import logging
from typing import List
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading

# Add the backend directory to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.services.container import initialize_service_container
from app.database.connection_pool import initialize_connection_pool, get_connection_pool
from app.cache.cache_manager import get_cache
from app.dependencies import get_exercise_service, get_template_service

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def test_concurrent_connection_pool():
    """Test concurrent connection pool access."""
    print("🔄 Testing concurrent connection pool access...")
    
    pool = get_connection_pool()
    results = []
    
    async def pool_operation(user_id: int):
        """Single pool operation."""
        start_time = time.time()
        try:
            client = await pool.get_client()
            await asyncio.sleep(0.01)  # Simulate work
            await pool.return_client(client)
            duration = (time.time() - start_time) * 1000
            return {"user_id": user_id, "duration_ms": duration, "success": True}
        except Exception as e:
            duration = (time.time() - start_time) * 1000
            return {"user_id": user_id, "duration_ms": duration, "success": False, "error": str(e)}
    
    # Run 5 concurrent operations
    start_time = time.time()
    tasks = [pool_operation(i) for i in range(5)]
    results = await asyncio.gather(*tasks)
    total_time = (time.time() - start_time) * 1000
    
    # Analyze results
    successful = [r for r in results if r["success"]]
    avg_duration = sum(r["duration_ms"] for r in results) / len(results)
    success_rate = len(successful) / len(results) * 100
    
    print(f"  ✅ Pool Test: {len(successful)}/{len(results)} successful ({success_rate:.1f}%)")
    print(f"  ⏱️  Average duration: {avg_duration:.1f}ms, Total: {total_time:.1f}ms")
    
    return success_rate >= 80 and avg_duration < 500


def test_concurrent_service_access():
    """Test concurrent service access."""
    print("🔄 Testing concurrent service access...")
    
    def service_operation(user_id: int):
        """Single service access operation."""
        start_time = time.time()
        try:
            service1 = get_exercise_service()
            service2 = get_template_service()
            # Verify they're not None
            success = service1 is not None and service2 is not None
            duration = (time.time() - start_time) * 1000
            return {"user_id": user_id, "duration_ms": duration, "success": success}
        except Exception as e:
            duration = (time.time() - start_time) * 1000
            return {"user_id": user_id, "duration_ms": duration, "success": False, "error": str(e)}
    
    # Run 8 concurrent operations using ThreadPoolExecutor
    start_time = time.time()
    with ThreadPoolExecutor(max_workers=8) as executor:
        futures = [executor.submit(service_operation, i) for i in range(8)]
        results = [future.result() for future in as_completed(futures)]
    total_time = (time.time() - start_time) * 1000
    
    # Analyze results
    successful = [r for r in results if r["success"]]
    avg_duration = sum(r["duration_ms"] for r in results) / len(results)
    success_rate = len(successful) / len(results) * 100
    
    print(f"  ✅ Service Test: {len(successful)}/{len(results)} successful ({success_rate:.1f}%)")
    print(f"  ⏱️  Average duration: {avg_duration:.1f}ms, Total: {total_time:.1f}ms")
    
    return success_rate >= 95 and avg_duration < 50


def test_concurrent_cache_operations():
    """Test concurrent cache operations."""
    print("🔄 Testing concurrent cache operations...")
    
    cache = get_cache()
    
    def cache_operation(user_id: int):
        """Single cache operation."""
        start_time = time.time()
        try:
            # Set, get, and invalidate operations
            key = f"concurrent_test_{user_id}"
            cache.set(key, {"data": f"value_{user_id}"}, ttl=300)
            value = cache.get(key)
            cache.invalidate(f"concurrent_test_{user_id}")
            
            success = value is not None
            duration = (time.time() - start_time) * 1000
            return {"user_id": user_id, "duration_ms": duration, "success": success}
        except Exception as e:
            duration = (time.time() - start_time) * 1000
            return {"user_id": user_id, "duration_ms": duration, "success": False, "error": str(e)}
    
    # Run 6 concurrent operations
    start_time = time.time()
    with ThreadPoolExecutor(max_workers=6) as executor:
        futures = [executor.submit(cache_operation, i) for i in range(6)]
        results = [future.result() for future in as_completed(futures)]
    total_time = (time.time() - start_time) * 1000
    
    # Analyze results
    successful = [r for r in results if r["success"]]
    avg_duration = sum(r["duration_ms"] for r in results) / len(results)
    success_rate = len(successful) / len(results) * 100
    
    print(f"  ✅ Cache Test: {len(successful)}/{len(results)} successful ({success_rate:.1f}%)")
    print(f"  ⏱️  Average duration: {avg_duration:.1f}ms, Total: {total_time:.1f}ms")
    
    return success_rate >= 90 and avg_duration < 100


async def test_maintenance_non_interference():
    """Test that maintenance tasks don't interfere with requests."""
    print("🔄 Testing maintenance task non-interference...")
    
    pool = get_connection_pool()
    results = []
    
    # Make requests while maintenance is running
    for i in range(10):
        start_time = time.time()
        try:
            # Quick operations that should not be blocked by maintenance
            client = await pool.get_client()
            service = get_exercise_service()
            cache = get_cache()
            cache.set(f"maintenance_test_{i}", {"data": "test"}, ttl=60)
            await pool.return_client(client)
            
            duration = (time.time() - start_time) * 1000
            results.append({"duration_ms": duration, "success": True})
        except Exception as e:
            duration = (time.time() - start_time) * 1000
            results.append({"duration_ms": duration, "success": False, "error": str(e)})
        
        # Small delay between operations
        await asyncio.sleep(0.05)  # 50ms
    
    # Analyze results
    successful = [r for r in results if r["success"]]
    avg_duration = sum(r["duration_ms"] for r in results) / len(results)
    success_rate = len(successful) / len(results) * 100
    
    print(f"  ✅ Maintenance Test: {len(successful)}/{len(results)} successful ({success_rate:.1f}%)")
    print(f"  ⏱️  Average duration: {avg_duration:.1f}ms")
    
    return success_rate >= 95 and avg_duration < 200


async def main():
    """Run simple concurrent tests."""
    print("🚀 Starting Simple Concurrent Request Handling Tests")
    print("=" * 60)
    
    try:
        # Initialize system
        print("🔧 Initializing system...")
        await initialize_connection_pool(min_connections=3)
        await initialize_service_container()
        print("✅ System initialized")
        
        # Run tests
        test_results = []
        
        # Test 1: Connection pool concurrency
        result1 = await test_concurrent_connection_pool()
        test_results.append(("Connection Pool Concurrency", result1))
        
        # Test 2: Service access concurrency
        result2 = test_concurrent_service_access()
        test_results.append(("Service Access Concurrency", result2))
        
        # Test 3: Cache operations concurrency
        result3 = test_concurrent_cache_operations()
        test_results.append(("Cache Operations Concurrency", result3))
        
        # Test 4: Maintenance non-interference
        result4 = await test_maintenance_non_interference()
        test_results.append(("Maintenance Non-interference", result4))
        
        # Summary
        print("\n" + "=" * 60)
        print("📊 TEST SUMMARY")
        print("=" * 60)
        
        passed_tests = [name for name, result in test_results if result]
        failed_tests = [name for name, result in test_results if not result]
        
        for name, result in test_results:
            status = "✅ PASS" if result else "❌ FAIL"
            print(f"{status} {name}")
        
        print(f"\nPassed: {len(passed_tests)}/{len(test_results)}")
        
        if len(passed_tests) == len(test_results):
            print("\n🎉 ALL CONCURRENT HANDLING TESTS PASSED!")
            print("✅ Connection pool sharing works correctly")
            print("✅ Service container handles concurrent access")
            print("✅ Cache operations are thread-safe")
            print("✅ Maintenance tasks don't interfere with requests")
            return True
        else:
            print(f"\n⚠️  {len(failed_tests)} test(s) failed:")
            for test_name in failed_tests:
                print(f"  • {test_name}")
            return False
        
    except Exception as e:
        logger.error(f"Testing failed: {e}")
        print(f"\n❌ Testing failed: {e}")
        return False


if __name__ == "__main__":
    try:
        success = asyncio.run(main())
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n⚠️  Testing interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        sys.exit(1)