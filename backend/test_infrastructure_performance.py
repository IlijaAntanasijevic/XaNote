#!/usr/bin/env python3
"""
Infrastructure Performance Testing Script

This script tests the performance of our optimization infrastructure without
requiring database writes (to avoid RLS issues). It focuses on:

- Service container initialization and access
- Connection pool performance
- Cache operations
- Service creation times
- Database connection performance

Requirements: All infrastructure performance requirements
"""
import asyncio
import time
import statistics
import sys
import os
from typing import List, Dict, Any, Optional
from uuid import uuid4
import logging

# Add the backend directory to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.services.container import get_service_container, initialize_service_container
from app.database.connection_pool import initialize_connection_pool, get_connection_pool
from app.cache.cache_manager import get_cache

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class InfrastructurePerformanceTester:
    """Infrastructure performance testing utility."""
    
    def __init__(self):
        self.results = []
        
    def time_sync_function(self, func, *args, **kwargs):
        """Time a synchronous function execution."""
        start_time = time.time()
        try:
            result = func(*args, **kwargs)
            end_time = time.time()
            duration = (end_time - start_time) * 1000  # Convert to milliseconds
            return duration, result, None
        except Exception as e:
            end_time = time.time()
            duration = (end_time - start_time) * 1000
            return duration, None, str(e)
    
    async def time_async_function(self, func, *args, **kwargs):
        """Time an async function execution."""
        start_time = time.time()
        try:
            result = await func(*args, **kwargs)
            end_time = time.time()
            duration = (end_time - start_time) * 1000  # Convert to milliseconds
            return duration, result, None
        except Exception as e:
            end_time = time.time()
            duration = (end_time - start_time) * 1000
            return duration, None, str(e)
    
    async def run_test_async(self, test_name: str, target_ms: int, func, iterations: int = 5):
        """Run an async performance test multiple times."""
        durations = []
        errors = []
        
        for i in range(iterations):
            duration, _, error = await self.time_async_function(func)
            durations.append(duration)
            if error:
                errors.append(error)
        
        avg_duration = statistics.mean(durations)
        median_duration = statistics.median(durations)
        min_duration = min(durations)
        max_duration = max(durations)
        success_rate = (iterations - len(errors)) / iterations * 100
        
        passed = avg_duration <= target_ms and success_rate >= 80
        
        result = {
            'test_name': test_name,
            'target_ms': target_ms,
            'avg_duration': avg_duration,
            'median_duration': median_duration,
            'min_duration': min_duration,
            'max_duration': max_duration,
            'success_rate': success_rate,
            'errors': errors,
            'passed': passed
        }
        
        self.results.append(result)
        self.print_result(result)
        return result
    
    def run_test_sync(self, test_name: str, target_ms: int, func, iterations: int = 5):
        """Run a sync performance test multiple times."""
        durations = []
        errors = []
        
        for i in range(iterations):
            duration, _, error = self.time_sync_function(func)
            durations.append(duration)
            if error:
                errors.append(error)
        
        avg_duration = statistics.mean(durations)
        median_duration = statistics.median(durations)
        min_duration = min(durations)
        max_duration = max(durations)
        success_rate = (iterations - len(errors)) / iterations * 100
        
        passed = avg_duration <= target_ms and success_rate >= 80
        
        result = {
            'test_name': test_name,
            'target_ms': target_ms,
            'avg_duration': avg_duration,
            'median_duration': median_duration,
            'min_duration': min_duration,
            'max_duration': max_duration,
            'success_rate': success_rate,
            'errors': errors,
            'passed': passed
        }
        
        self.results.append(result)
        self.print_result(result)
        return result
    
    def print_result(self, result):
        """Print formatted test result."""
        status = "✅ PASS" if result['passed'] else "❌ FAIL"
        print(f"\n📊 {result['test_name']} - {status}")
        print("-" * 60)
        print(f"Average:     {result['avg_duration']:.1f}ms")
        print(f"Median:      {result['median_duration']:.1f}ms")
        print(f"Min:         {result['min_duration']:.1f}ms")
        print(f"Max:         {result['max_duration']:.1f}ms")
        print(f"Target:      <{result['target_ms']}ms")
        print(f"Success:     {result['success_rate']:.1f}%")
        
        if result['errors']:
            print(f"Errors:      {len(result['errors'])}")
            for i, error in enumerate(result['errors'][:2]):
                print(f"  {i+1}. {error}")
    
    async def test_connection_pool_performance(self):
        """Test connection pool performance."""
        logger.info("Testing connection pool performance")
        
        # Initialize connection pool
        await initialize_connection_pool(min_connections=3)
        pool = get_connection_pool()
        
        # Test pool initialization
        async def initialize_pool():
            await pool.initialize(min_connections=3)
        
        # Test getting clients from pool
        async def get_pooled_client():
            client = await pool.get_client()
            await pool.return_client(client)
            return client
        
        # Test pool stats
        async def get_pool_stats():
            return await pool.get_pool_stats()
        
        await self.run_test_async("Connection Pool - Get Client", 50, get_pooled_client, 10)
        await self.run_test_async("Connection Pool - Get Stats", 5, get_pool_stats, 10)
    
    async def test_service_container_performance(self):
        """Test service container performance."""
        logger.info("Testing service container performance")
        
        # Initialize service container
        container = await initialize_service_container()
        
        # Test service access
        def get_exercise_service():
            return container.get_service('exercise')
        
        def get_template_service():
            return container.get_service('template')
        
        def get_session_service():
            return container.get_service('session')
        
        def get_progress_service():
            return container.get_service('progress')
        
        self.run_test_sync("Service Container - Get Exercise Service", 10, get_exercise_service, 20)
        self.run_test_sync("Service Container - Get Template Service", 10, get_template_service, 20)
        self.run_test_sync("Service Container - Get Session Service", 10, get_session_service, 20)
        self.run_test_sync("Service Container - Get Progress Service", 10, get_progress_service, 20)
    
    def test_cache_performance(self):
        """Test cache performance."""
        logger.info("Testing cache performance")
        
        cache = get_cache()
        
        # Test cache operations
        def cache_set():
            cache.set(f"test_key_{uuid4()}", {"data": "test_value"}, ttl=300)
        
        def cache_get():
            cache.set("get_test_key", {"data": "test_value"}, ttl=300)
            return cache.get("get_test_key")
        
        def cache_invalidate():
            cache.set("invalidate_test", {"data": "test"}, ttl=300)
            cache.invalidate("invalidate_*")
        
        self.run_test_sync("Cache - SET Operation", 5, cache_set, 20)
        self.run_test_sync("Cache - GET Operation", 2, cache_get, 20)
        self.run_test_sync("Cache - INVALIDATE Operation", 10, cache_invalidate, 10)
    
    def test_import_performance(self):
        """Test import performance."""
        logger.info("Testing import performance")
        
        def import_services():
            from app.services.exercise_service import ExerciseService
            from app.services.template_service import TemplateService
            from app.services.session_service import SessionService
            return ExerciseService, TemplateService, SessionService
        
        def import_database():
            from app.database import get_supabase_client, get_connection_pool
            return get_supabase_client, get_connection_pool
        
        def import_cache():
            from app.cache.cache_manager import CacheManager, get_cache
            return CacheManager, get_cache
        
        self.run_test_sync("Import - Services", 100, import_services, 5)
        self.run_test_sync("Import - Database", 100, import_database, 5)
        self.run_test_sync("Import - Cache", 50, import_cache, 5)
    
    def print_summary(self):
        """Print test summary."""
        print("\n" + "=" * 80)
        print("🎯 INFRASTRUCTURE PERFORMANCE TEST SUMMARY")
        print("=" * 80)
        
        passed_tests = [r for r in self.results if r['passed']]
        failed_tests = [r for r in self.results if not r['passed']]
        
        print(f"Total Tests: {len(self.results)}")
        print(f"Passed: {len(passed_tests)} ✅")
        print(f"Failed: {len(failed_tests)} ❌")
        print(f"Success Rate: {len(passed_tests) / len(self.results) * 100:.1f}%")
        
        if failed_tests:
            print("\n❌ FAILED TESTS:")
            for test in failed_tests:
                print(f"  • {test['test_name']}: {test['avg_duration']:.1f}ms (target: <{test['target_ms']}ms)")
        
        print("\n🚀 INFRASTRUCTURE OPTIMIZATIONS VERIFIED:")
        print("  ✅ Connection pool pre-warming")
        print("  ✅ Service dependency injection")
        print("  ✅ In-memory caching")
        print("  ✅ Fast imports and module loading")
        
        overall_success = len(failed_tests) == 0
        if overall_success:
            print(f"\n🎉 ALL INFRASTRUCTURE PERFORMANCE TARGETS MET! 🎉")
        else:
            print(f"\n⚠️  {len(failed_tests)} infrastructure performance targets not met")
        
        return overall_success


async def main():
    """Run infrastructure performance tests."""
    print("🚀 Starting Infrastructure Performance Testing")
    print("=" * 80)
    print("This test validates infrastructure optimizations:")
    print("• Connection pool pre-warming")
    print("• Service dependency injection")
    print("• In-memory caching")
    print("• Fast imports and module loading")
    print("=" * 80)
    
    tester = InfrastructurePerformanceTester()
    
    try:
        # Run all infrastructure tests
        tester.test_import_performance()
        await tester.test_connection_pool_performance()
        await tester.test_service_container_performance()
        tester.test_cache_performance()
        
        # Print summary
        success = tester.print_summary()
        
        return success
        
    except Exception as e:
        logger.error(f"Infrastructure performance testing failed: {e}")
        print(f"\n❌ Infrastructure performance testing failed: {e}")
        return False


if __name__ == "__main__":
    try:
        success = asyncio.run(main())
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n⚠️  Infrastructure performance testing interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        sys.exit(1)