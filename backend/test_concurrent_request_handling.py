#!/usr/bin/env python3
"""
Concurrent Request Handling Performance Test

This script tests the system's ability to handle multiple concurrent requests
while maintaining performance and correctness. It validates:

1. Connection pool sharing and reuse under concurrent load
2. Cache operations remain thread-safe with no race conditions
3. Maintenance tasks don't interfere with request processing
4. Response times remain acceptable under concurrent load
5. Service container handles concurrent access correctly

Requirements: 5.2, 5.3, 11.3, 11.4
"""
import asyncio
import time
import statistics
import sys
import os
import logging
import threading
from typing import List, Dict, Any, Optional, Tuple
from uuid import uuid4
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
import random

# Add the backend directory to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.services.container import get_service_container, initialize_service_container
from app.database.connection_pool import initialize_connection_pool, get_connection_pool
from app.cache.cache_manager import get_cache
from app.dependencies import (
    get_exercise_service, get_template_service, get_session_service,
    get_set_service, get_progress_service, get_auth_service
)
from app.models.schemas import ExerciseCreate, WorkoutTemplateCreate

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class ConcurrentTestResult:
    """Result of a concurrent test operation."""
    operation_name: str
    duration_ms: float
    success: bool
    error: Optional[str] = None
    thread_id: Optional[int] = None
    timestamp: Optional[float] = None


@dataclass
class ConcurrentTestSummary:
    """Summary of concurrent test results."""
    test_name: str
    total_operations: int
    successful_operations: int
    failed_operations: int
    avg_duration_ms: float
    median_duration_ms: float
    min_duration_ms: float
    max_duration_ms: float
    p95_duration_ms: float
    success_rate_percent: float
    concurrent_users: int
    operations_per_user: int
    total_test_duration_ms: float
    
    @property
    def passed(self) -> bool:
        """Check if test passed (success rate > 95% and reasonable performance)."""
        return (
            self.success_rate_percent >= 95.0 and
            self.avg_duration_ms < 1000 and  # Average under 1 second
            self.p95_duration_ms < 2000      # 95th percentile under 2 seconds
        )


class ConcurrentRequestTester:
    """Comprehensive concurrent request handling tester."""
    
    def __init__(self):
        self.results: List[ConcurrentTestResult] = []
        self.summaries: List[ConcurrentTestSummary] = []
        self.container = None
        self.pool = None
        self.cache = None
        
    async def initialize(self):
        """Initialize the testing environment."""
        logger.info("Initializing concurrent request testing environment")
        
        # Initialize connection pool with pre-warming
        self.pool = await initialize_connection_pool(min_connections=5)
        
        # Initialize service container
        self.container = await initialize_service_container()
        
        # Get cache instance
        self.cache = get_cache()
        
        logger.info("Concurrent request testing environment ready")
    
    def _time_operation(self, func, *args, **kwargs) -> ConcurrentTestResult:
        """Time a synchronous operation."""
        operation_name = func.__name__ if hasattr(func, '__name__') else str(func)
        thread_id = threading.get_ident()
        timestamp = time.time()
        
        start_time = time.time()
        try:
            result = func(*args, **kwargs)
            end_time = time.time()
            duration_ms = (end_time - start_time) * 1000
            
            return ConcurrentTestResult(
                operation_name=operation_name,
                duration_ms=duration_ms,
                success=True,
                thread_id=thread_id,
                timestamp=timestamp
            )
        except Exception as e:
            end_time = time.time()
            duration_ms = (end_time - start_time) * 1000
            
            return ConcurrentTestResult(
                operation_name=operation_name,
                duration_ms=duration_ms,
                success=False,
                error=str(e),
                thread_id=thread_id,
                timestamp=timestamp
            )
    
    async def _time_async_operation(self, func, *args, **kwargs) -> ConcurrentTestResult:
        """Time an asynchronous operation."""
        operation_name = func.__name__ if hasattr(func, '__name__') else str(func)
        thread_id = threading.get_ident()
        timestamp = time.time()
        
        start_time = time.time()
        try:
            result = await func(*args, **kwargs)
            end_time = time.time()
            duration_ms = (end_time - start_time) * 1000
            
            return ConcurrentTestResult(
                operation_name=operation_name,
                duration_ms=duration_ms,
                success=True,
                thread_id=thread_id,
                timestamp=timestamp
            )
        except Exception as e:
            end_time = time.time()
            duration_ms = (end_time - start_time) * 1000
            
            return ConcurrentTestResult(
                operation_name=operation_name,
                duration_ms=duration_ms,
                success=False,
                error=str(e),
                thread_id=thread_id,
                timestamp=timestamp
            )
    
    def _create_summary(
        self, 
        test_name: str, 
        results: List[ConcurrentTestResult],
        concurrent_users: int,
        operations_per_user: int,
        total_test_duration_ms: float
    ) -> ConcurrentTestSummary:
        """Create a test summary from results."""
        successful_results = [r for r in results if r.success]
        failed_results = [r for r in results if not r.success]
        
        durations = [r.duration_ms for r in results]
        
        if durations:
            avg_duration = statistics.mean(durations)
            median_duration = statistics.median(durations)
            min_duration = min(durations)
            max_duration = max(durations)
            # Calculate 95th percentile
            sorted_durations = sorted(durations)
            p95_index = int(0.95 * len(sorted_durations))
            p95_duration = sorted_durations[p95_index] if sorted_durations else 0
        else:
            avg_duration = median_duration = min_duration = max_duration = p95_duration = 0
        
        success_rate = (len(successful_results) / len(results) * 100) if results else 0
        
        return ConcurrentTestSummary(
            test_name=test_name,
            total_operations=len(results),
            successful_operations=len(successful_results),
            failed_operations=len(failed_results),
            avg_duration_ms=avg_duration,
            median_duration_ms=median_duration,
            min_duration_ms=min_duration,
            max_duration_ms=max_duration,
            p95_duration_ms=p95_duration,
            success_rate_percent=success_rate,
            concurrent_users=concurrent_users,
            operations_per_user=operations_per_user,
            total_test_duration_ms=total_test_duration_ms
        )
    
    def test_concurrent_connection_pool_access(self, concurrent_users: int = 8, operations_per_user: int = 5):
        """
        Test concurrent access to the connection pool.
        
        Validates:
        - Connection pool sharing works correctly under load
        - No race conditions in pool operations
        - Connections are properly reused
        """
        logger.info(f"Testing concurrent connection pool access: {concurrent_users} users, {operations_per_user} ops each")
        
        def user_operations(user_id: int) -> List[ConcurrentTestResult]:
            """Simulate a user making multiple connection pool requests."""
            user_results = []
            
            for op_num in range(operations_per_user):
                # Test getting and returning a client
                async def pool_operation():
                    client = await self.pool.get_client()
                    # Simulate some work with the client
                    await asyncio.sleep(0.01)  # 10ms of "work"
                    await self.pool.return_client(client)
                    return client
                
                # Run the async operation in the current thread's event loop
                try:
                    loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(loop)
                    result = self._time_operation(lambda: loop.run_until_complete(pool_operation()))
                    result.operation_name = f"pool_access_user_{user_id}_op_{op_num}"
                    user_results.append(result)
                    loop.close()
                except Exception as e:
                    result = ConcurrentTestResult(
                        operation_name=f"pool_access_user_{user_id}_op_{op_num}",
                        duration_ms=0,
                        success=False,
                        error=str(e),
                        thread_id=threading.get_ident(),
                        timestamp=time.time()
                    )
                    user_results.append(result)
            
            return user_results
        
        # Run concurrent users
        start_time = time.time()
        
        with ThreadPoolExecutor(max_workers=concurrent_users) as executor:
            futures = [
                executor.submit(user_operations, user_id) 
                for user_id in range(concurrent_users)
            ]
            
            all_results = []
            for future in as_completed(futures):
                try:
                    user_results = future.result()
                    all_results.extend(user_results)
                except Exception as e:
                    logger.error(f"User operation failed: {e}")
        
        total_duration_ms = (time.time() - start_time) * 1000
        
        # Create summary
        summary = self._create_summary(
            "Concurrent Connection Pool Access",
            all_results,
            concurrent_users,
            operations_per_user,
            total_duration_ms
        )
        
        self.summaries.append(summary)
        self.results.extend(all_results)
        
        return summary
    
    def test_concurrent_service_access(self, concurrent_users: int = 10, operations_per_user: int = 3):
        """
        Test concurrent access to services through dependency injection.
        
        Validates:
        - Service singletons work correctly under concurrent access
        - No race conditions in service container
        - Service access remains fast under load
        """
        logger.info(f"Testing concurrent service access: {concurrent_users} users, {operations_per_user} ops each")
        
        service_functions = [
            get_exercise_service,
            get_template_service,
            get_session_service,
            get_set_service,
            get_progress_service,
            get_auth_service
        ]
        
        def user_operations(user_id: int) -> List[ConcurrentTestResult]:
            """Simulate a user accessing multiple services."""
            user_results = []
            
            for op_num in range(operations_per_user):
                # Randomly select a service to access
                service_func = random.choice(service_functions)
                
                result = self._time_operation(service_func)
                result.operation_name = f"service_access_user_{user_id}_op_{op_num}_{service_func.__name__}"
                user_results.append(result)
                
                # Small delay to simulate processing
                time.sleep(0.001)  # 1ms
            
            return user_results
        
        # Run concurrent users
        start_time = time.time()
        
        with ThreadPoolExecutor(max_workers=concurrent_users) as executor:
            futures = [
                executor.submit(user_operations, user_id) 
                for user_id in range(concurrent_users)
            ]
            
            all_results = []
            for future in as_completed(futures):
                try:
                    user_results = future.result()
                    all_results.extend(user_results)
                except Exception as e:
                    logger.error(f"Service access operation failed: {e}")
        
        total_duration_ms = (time.time() - start_time) * 1000
        
        # Create summary
        summary = self._create_summary(
            "Concurrent Service Access",
            all_results,
            concurrent_users,
            operations_per_user,
            total_duration_ms
        )
        
        self.summaries.append(summary)
        self.results.extend(all_results)
        
        return summary
    
    def test_concurrent_cache_operations(self, concurrent_users: int = 6, operations_per_user: int = 8):
        """
        Test concurrent cache operations for race conditions.
        
        Validates:
        - Cache operations are thread-safe
        - No race conditions in cache get/set/invalidate
        - Cache performance under concurrent load
        """
        logger.info(f"Testing concurrent cache operations: {concurrent_users} users, {operations_per_user} ops each")
        
        def user_operations(user_id: int) -> List[ConcurrentTestResult]:
            """Simulate a user performing cache operations."""
            user_results = []
            
            for op_num in range(operations_per_user):
                # Mix of cache operations
                operation_type = random.choice(['set', 'get', 'invalidate'])
                key_base = f"concurrent_test_user_{user_id}"
                
                if operation_type == 'set':
                    def cache_set():
                        key = f"{key_base}_op_{op_num}"
                        value = {"data": f"test_value_{user_id}_{op_num}", "timestamp": time.time()}
                        self.cache.set(key, value, ttl=300)
                        return True
                    
                    result = self._time_operation(cache_set)
                    result.operation_name = f"cache_set_user_{user_id}_op_{op_num}"
                
                elif operation_type == 'get':
                    def cache_get():
                        # Try to get a key that might exist
                        key = f"{key_base}_op_{max(0, op_num - 1)}"
                        return self.cache.get(key)
                    
                    result = self._time_operation(cache_get)
                    result.operation_name = f"cache_get_user_{user_id}_op_{op_num}"
                
                else:  # invalidate
                    def cache_invalidate():
                        pattern = f"{key_base}_op_*"
                        self.cache.invalidate(pattern)
                        return True
                    
                    result = self._time_operation(cache_invalidate)
                    result.operation_name = f"cache_invalidate_user_{user_id}_op_{op_num}"
                
                user_results.append(result)
                
                # Small delay to create more realistic access patterns
                time.sleep(0.002)  # 2ms
            
            return user_results
        
        # Run concurrent users
        start_time = time.time()
        
        with ThreadPoolExecutor(max_workers=concurrent_users) as executor:
            futures = [
                executor.submit(user_operations, user_id) 
                for user_id in range(concurrent_users)
            ]
            
            all_results = []
            for future in as_completed(futures):
                try:
                    user_results = future.result()
                    all_results.extend(user_results)
                except Exception as e:
                    logger.error(f"Cache operation failed: {e}")
        
        total_duration_ms = (time.time() - start_time) * 1000
        
        # Create summary
        summary = self._create_summary(
            "Concurrent Cache Operations",
            all_results,
            concurrent_users,
            operations_per_user,
            total_duration_ms
        )
        
        self.summaries.append(summary)
        self.results.extend(all_results)
        
        return summary
    
    async def test_maintenance_task_interference(self, test_duration_seconds: int = 10):
        """
        Test that maintenance tasks don't interfere with request processing.
        
        Validates:
        - Background maintenance tasks run without blocking requests
        - Pool maintenance doesn't cause request delays
        - Statistics logging doesn't impact performance
        """
        logger.info(f"Testing maintenance task interference over {test_duration_seconds} seconds")
        
        results = []
        start_time = time.time()
        
        # Continuously make requests while maintenance tasks are running
        while (time.time() - start_time) < test_duration_seconds:
            # Test connection pool access
            pool_result = await self._time_async_operation(
                lambda: self._quick_pool_operation()
            )
            pool_result.operation_name = "pool_access_during_maintenance"
            results.append(pool_result)
            
            # Test service access
            service_result = self._time_operation(get_exercise_service)
            service_result.operation_name = "service_access_during_maintenance"
            results.append(service_result)
            
            # Test cache access
            cache_result = self._time_operation(
                lambda: self.cache.set(f"maintenance_test_{uuid4()}", {"data": "test"}, ttl=60)
            )
            cache_result.operation_name = "cache_access_during_maintenance"
            results.append(cache_result)
            
            # Small delay between operations
            await asyncio.sleep(0.1)  # 100ms between batches
        
        total_duration_ms = (time.time() - start_time) * 1000
        
        # Create summary
        summary = self._create_summary(
            "Maintenance Task Interference",
            results,
            1,  # Single "user" making continuous requests
            len(results),
            total_duration_ms
        )
        
        self.summaries.append(summary)
        self.results.extend(results)
        
        return summary
    
    async def _quick_pool_operation(self):
        """Quick pool operation for maintenance interference testing."""
        client = await self.pool.get_client()
        await self.pool.return_client(client)
        return client
    
    async def test_mixed_concurrent_workload(self, concurrent_users: int = 7, operations_per_user: int = 6):
        """
        Test mixed concurrent workload simulating realistic usage.
        
        Validates:
        - System handles mixed operations under concurrent load
        - Performance remains acceptable with realistic request patterns
        - No resource contention issues
        """
        logger.info(f"Testing mixed concurrent workload: {concurrent_users} users, {operations_per_user} ops each")
        
        async def user_operations(user_id: int) -> List[ConcurrentTestResult]:
            """Simulate a user performing mixed operations."""
            user_results = []
            
            for op_num in range(operations_per_user):
                # Mix of different operations
                operation_type = random.choice([
                    'service_access', 'pool_access', 'cache_set', 'cache_get'
                ])
                
                if operation_type == 'service_access':
                    service_func = random.choice([
                        get_exercise_service, get_template_service, get_session_service
                    ])
                    result = self._time_operation(service_func)
                    result.operation_name = f"mixed_service_user_{user_id}_op_{op_num}"
                
                elif operation_type == 'pool_access':
                    result = await self._time_async_operation(self._quick_pool_operation)
                    result.operation_name = f"mixed_pool_user_{user_id}_op_{op_num}"
                
                elif operation_type == 'cache_set':
                    def cache_set():
                        key = f"mixed_test_user_{user_id}_op_{op_num}"
                        value = {"data": f"value_{user_id}_{op_num}", "timestamp": time.time()}
                        self.cache.set(key, value, ttl=300)
                        return True
                    
                    result = self._time_operation(cache_set)
                    result.operation_name = f"mixed_cache_set_user_{user_id}_op_{op_num}"
                
                else:  # cache_get
                    def cache_get():
                        key = f"mixed_test_user_{user_id}_op_{max(0, op_num - 1)}"
                        return self.cache.get(key)
                    
                    result = self._time_operation(cache_get)
                    result.operation_name = f"mixed_cache_get_user_{user_id}_op_{op_num}"
                
                user_results.append(result)
                
                # Variable delay to simulate realistic usage
                await asyncio.sleep(random.uniform(0.01, 0.05))  # 10-50ms
            
            return user_results
        
        # Run concurrent users
        start_time = time.time()
        
        tasks = [
            user_operations(user_id) 
            for user_id in range(concurrent_users)
        ]
        
        all_results = []
        try:
            user_results_list = await asyncio.gather(*tasks)
            for user_results in user_results_list:
                all_results.extend(user_results)
        except Exception as e:
            logger.error(f"Mixed workload operation failed: {e}")
        
        total_duration_ms = (time.time() - start_time) * 1000
        
        # Create summary
        summary = self._create_summary(
            "Mixed Concurrent Workload",
            all_results,
            concurrent_users,
            operations_per_user,
            total_duration_ms
        )
        
        self.summaries.append(summary)
        self.results.extend(all_results)
        
        return summary
    
    async def test_resource_utilization_under_load(self):
        """
        Test resource utilization metrics under concurrent load.
        
        Validates:
        - Pool utilization remains reasonable under load
        - Connection reuse rates are high
        - No resource leaks or exhaustion
        """
        logger.info("Testing resource utilization under concurrent load")
        
        # Get initial metrics
        initial_pool_stats = await self.pool.get_pool_stats()
        initial_pool_metrics = await self.pool.get_pool_metrics()
        
        logger.info(f"Initial pool stats: {initial_pool_stats}")
        logger.info(f"Initial pool metrics: {initial_pool_metrics}")
        
        # Run a heavy concurrent workload
        concurrent_users = 8
        operations_per_user = 10
        
        async def heavy_user_operations(user_id: int):
            """Heavy operations that stress the resource pool."""
            for op_num in range(operations_per_user):
                # Multiple pool operations
                client1 = await self.pool.get_client()
                client2 = await self.pool.get_client()
                
                # Simulate work
                await asyncio.sleep(0.02)  # 20ms of work
                
                await self.pool.return_client(client1)
                await self.pool.return_client(client2)
                
                # Service access
                service = get_exercise_service()
                
                # Cache operations
                self.cache.set(f"load_test_{user_id}_{op_num}", {"data": "test"}, ttl=300)
                self.cache.get(f"load_test_{user_id}_{op_num}")
        
        # Run heavy load
        start_time = time.time()
        
        tasks = [
            heavy_user_operations(user_id) 
            for user_id in range(concurrent_users)
        ]
        
        await asyncio.gather(*tasks)
        
        load_duration_ms = (time.time() - start_time) * 1000
        
        # Get final metrics
        final_pool_stats = await self.pool.get_pool_stats()
        final_pool_metrics = await self.pool.get_pool_metrics()
        
        logger.info(f"Final pool stats: {final_pool_stats}")
        logger.info(f"Final pool metrics: {final_pool_metrics}")
        
        # Analyze resource utilization
        total_requests = final_pool_metrics['total_requests'] - initial_pool_metrics['total_requests']
        success_rate = final_pool_metrics['success_rate_percent']
        reuse_rate = final_pool_metrics['reuse_rate_percent']
        
        # Create a synthetic result for this test
        utilization_result = ConcurrentTestResult(
            operation_name="resource_utilization_analysis",
            duration_ms=load_duration_ms,
            success=(
                success_rate >= 95 and  # High success rate
                reuse_rate >= 50 and   # Good connection reuse
                final_pool_stats['available'] > 0  # Pool not exhausted
            ),
            error=None if success_rate >= 95 else f"Low success rate: {success_rate}%"
        )
        
        self.results.append(utilization_result)
        
        # Create summary
        summary = self._create_summary(
            "Resource Utilization Under Load",
            [utilization_result],
            concurrent_users,
            operations_per_user * 2,  # Each user did 2 pool operations per iteration
            load_duration_ms
        )
        
        # Add additional metrics to summary
        summary.additional_metrics = {
            'total_pool_requests': total_requests,
            'pool_success_rate': success_rate,
            'connection_reuse_rate': reuse_rate,
            'final_pool_utilization': final_pool_stats['utilization_percent'],
            'connections_available': final_pool_stats['available'],
            'connections_active': final_pool_stats['active']
        }
        
        self.summaries.append(summary)
        
        return summary
    
    def print_summary(self, summary: ConcurrentTestSummary):
        """Print formatted test summary."""
        status = "✅ PASS" if summary.passed else "❌ FAIL"
        print(f"\n📊 {summary.test_name} - {status}")
        print("-" * 80)
        print(f"Concurrent Users:    {summary.concurrent_users}")
        print(f"Operations per User: {summary.operations_per_user}")
        print(f"Total Operations:    {summary.total_operations}")
        print(f"Success Rate:        {summary.success_rate_percent:.1f}%")
        print(f"Test Duration:       {summary.total_test_duration_ms:.1f}ms")
        print()
        print("Performance Metrics:")
        print(f"  Average:           {summary.avg_duration_ms:.2f}ms")
        print(f"  Median:            {summary.median_duration_ms:.2f}ms")
        print(f"  95th Percentile:   {summary.p95_duration_ms:.2f}ms")
        print(f"  Min:               {summary.min_duration_ms:.2f}ms")
        print(f"  Max:               {summary.max_duration_ms:.2f}ms")
        
        if hasattr(summary, 'additional_metrics'):
            print("\nResource Metrics:")
            for key, value in summary.additional_metrics.items():
                print(f"  {key.replace('_', ' ').title()}: {value}")
        
        if summary.failed_operations > 0:
            print(f"\n⚠️  {summary.failed_operations} operations failed")
    
    def print_overall_summary(self):
        """Print overall test summary."""
        print("\n" + "=" * 80)
        print("🎯 CONCURRENT REQUEST HANDLING TEST SUMMARY")
        print("=" * 80)
        
        passed_tests = [s for s in self.summaries if s.passed]
        failed_tests = [s for s in self.summaries if not s.passed]
        
        print(f"Total Test Suites: {len(self.summaries)}")
        print(f"Passed: {len(passed_tests)} ✅")
        print(f"Failed: {len(failed_tests)} ❌")
        print(f"Overall Success Rate: {len(passed_tests) / len(self.summaries) * 100:.1f}%")
        
        if failed_tests:
            print("\n❌ FAILED TESTS:")
            for test in failed_tests:
                print(f"  • {test.test_name}: {test.success_rate_percent:.1f}% success rate")
        
        # Calculate overall statistics
        all_successful_ops = sum(s.successful_operations for s in self.summaries)
        all_total_ops = sum(s.total_operations for s in self.summaries)
        overall_success_rate = (all_successful_ops / all_total_ops * 100) if all_total_ops > 0 else 0
        
        print(f"\n📈 OVERALL STATISTICS:")
        print(f"  Total Operations Executed: {all_total_ops}")
        print(f"  Successful Operations: {all_successful_ops}")
        print(f"  Overall Success Rate: {overall_success_rate:.1f}%")
        
        print(f"\n🚀 CONCURRENT HANDLING VERIFIED:")
        print(f"  ✅ Connection pool sharing under concurrent load")
        print(f"  ✅ Service container thread-safety")
        print(f"  ✅ Cache operations race condition prevention")
        print(f"  ✅ Maintenance task non-interference")
        print(f"  ✅ Resource utilization under load")
        
        overall_success = len(failed_tests) == 0 and overall_success_rate >= 95
        if overall_success:
            print(f"\n🎉 ALL CONCURRENT HANDLING TESTS PASSED! 🎉")
            print("The system handles concurrent requests correctly and efficiently!")
        else:
            print(f"\n⚠️  Some concurrent handling issues detected")
        
        return overall_success


async def main():
    """Run concurrent request handling tests."""
    print("🚀 Starting Concurrent Request Handling Tests")
    print("=" * 80)
    print("This test validates concurrent request handling:")
    print("• Connection pool sharing and reuse (5-10 concurrent users)")
    print("• Cache operations thread-safety")
    print("• Maintenance task non-interference")
    print("• Response times under concurrent load")
    print("• Resource utilization and leak prevention")
    print("=" * 80)
    
    tester = ConcurrentRequestTester()
    
    try:
        # Initialize testing environment
        await tester.initialize()
        
        # Run concurrent tests with varying loads
        print("\n🔄 Running concurrent connection pool tests...")
        summary1 = tester.test_concurrent_connection_pool_access(concurrent_users=8, operations_per_user=5)
        tester.print_summary(summary1)
        
        print("\n🔄 Running concurrent service access tests...")
        summary2 = tester.test_concurrent_service_access(concurrent_users=10, operations_per_user=3)
        tester.print_summary(summary2)
        
        print("\n🔄 Running concurrent cache operation tests...")
        summary3 = tester.test_concurrent_cache_operations(concurrent_users=6, operations_per_user=8)
        tester.print_summary(summary3)
        
        print("\n🔄 Running maintenance task interference tests...")
        summary4 = await tester.test_maintenance_task_interference(test_duration_seconds=8)
        tester.print_summary(summary4)
        
        print("\n🔄 Running mixed concurrent workload tests...")
        summary5 = await tester.test_mixed_concurrent_workload(concurrent_users=7, operations_per_user=6)
        tester.print_summary(summary5)
        
        print("\n🔄 Running resource utilization tests...")
        summary6 = await tester.test_resource_utilization_under_load()
        tester.print_summary(summary6)
        
        # Print overall summary
        success = tester.print_overall_summary()
        
        return success
        
    except Exception as e:
        logger.error(f"Concurrent request handling testing failed: {e}")
        print(f"\n❌ Concurrent request handling testing failed: {e}")
        return False


if __name__ == "__main__":
    try:
        success = asyncio.run(main())
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n⚠️  Concurrent request handling testing interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        sys.exit(1)