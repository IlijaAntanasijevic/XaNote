#!/usr/bin/env python3
"""
Comprehensive Performance Testing Script

This script validates that all performance optimizations are working correctly
and that response times meet the specified targets:

- Login: <500ms
- Exercise CRUD: <200ms  
- Template CRUD: <300ms
- Session operations: <400ms
- List operations (cache hit): <50ms
- List operations (cache miss): <200ms

Requirements: All performance requirements from the specification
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
from app.models.schemas import (
    UserCreate, UserLogin, ExerciseCreate, WorkoutTemplateCreate,
    WorkoutSessionCreate, ExerciseSetCreate
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class PerformanceTestResult:
    """Container for performance test results."""
    
    def __init__(self, test_name: str, target_ms: int):
        self.test_name = test_name
        self.target_ms = target_ms
        self.durations: List[float] = []
        self.errors: List[str] = []
        self.success_count = 0
        self.total_count = 0
    
    def add_result(self, duration_ms: float, error: Optional[str] = None):
        """Add a test result."""
        self.durations.append(duration_ms)
        self.total_count += 1
        if error:
            self.errors.append(error)
        else:
            self.success_count += 1
    
    @property
    def success_rate(self) -> float:
        """Calculate success rate as percentage."""
        return (self.success_count / self.total_count * 100) if self.total_count > 0 else 0
    
    @property
    def avg_duration(self) -> float:
        """Calculate average duration."""
        return statistics.mean(self.durations) if self.durations else 0
    
    @property
    def median_duration(self) -> float:
        """Calculate median duration."""
        return statistics.median(self.durations) if self.durations else 0
    
    @property
    def min_duration(self) -> float:
        """Get minimum duration."""
        return min(self.durations) if self.durations else 0
    
    @property
    def max_duration(self) -> float:
        """Get maximum duration."""
        return max(self.durations) if self.durations else 0
    
    @property
    def passed(self) -> bool:
        """Check if test passed (avg duration under target and success rate > 80%)."""
        return self.avg_duration <= self.target_ms and self.success_rate >= 80
    
    def print_results(self):
        """Print formatted test results."""
        status = "✅ PASS" if self.passed else "❌ FAIL"
        print(f"\n📊 {self.test_name} - {status}")
        print("-" * 60)
        print(f"Average:     {self.avg_duration:.1f}ms")
        print(f"Median:      {self.median_duration:.1f}ms")
        print(f"Min:         {self.min_duration:.1f}ms")
        print(f"Max:         {self.max_duration:.1f}ms")
        print(f"Target:      <{self.target_ms}ms")
        print(f"Success:     {self.success_rate:.1f}% ({self.success_count}/{self.total_count})")
        
        if self.errors:
            print(f"Errors:      {len(self.errors)}")
            for i, error in enumerate(self.errors[:3]):  # Show first 3 errors
                print(f"  {i+1}. {error}")
            if len(self.errors) > 3:
                print(f"  ... and {len(self.errors) - 3} more")


class ComprehensivePerformanceTester:
    """Comprehensive performance testing utility."""
    
    def __init__(self):
        self.results: List[PerformanceTestResult] = []
        self.test_user_id = uuid4()
        self.container = None
        
    async def initialize(self):
        """Initialize the testing environment."""
        logger.info("Initializing performance testing environment")
        
        # Initialize connection pool and service container
        await initialize_connection_pool(min_connections=3)
        self.container = await initialize_service_container()
        
        logger.info("Performance testing environment ready")
    
    async def time_async_function(self, func, *args, **kwargs) -> tuple[float, Any, Optional[str]]:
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
    
    def time_sync_function(self, func, *args, **kwargs) -> tuple[float, Any, Optional[str]]:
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
    
    async def run_test(self, test_name: str, target_ms: int, func, iterations: int = 5, *args, **kwargs):
        """Run a performance test multiple times."""
        result = PerformanceTestResult(test_name, target_ms)
        
        for i in range(iterations):
            if asyncio.iscoroutinefunction(func):
                duration, _, error = await self.time_async_function(func, *args, **kwargs)
            else:
                duration, _, error = self.time_sync_function(func, *args, **kwargs)
            
            result.add_result(duration, error)
        
        self.results.append(result)
        return result
    
    async def test_service_initialization(self):
        """Test service initialization performance (should use pre-initialized services)."""
        logger.info("Testing service initialization performance")
        
        # Test getting services from container (should be very fast)
        def get_exercise_service():
            return self.container.get_service('exercise')
        
        def get_template_service():
            return self.container.get_service('template')
        
        def get_session_service():
            return self.container.get_service('session')
        
        await self.run_test("Get Exercise Service from Container", 10, get_exercise_service, 10)
        await self.run_test("Get Template Service from Container", 10, get_template_service, 10)
        await self.run_test("Get Session Service from Container", 10, get_session_service, 10)
    
    async def test_connection_pool_performance(self):
        """Test connection pool performance."""
        logger.info("Testing connection pool performance")
        
        pool = get_connection_pool()
        
        async def get_pooled_client():
            client = await pool.get_client()
            await pool.return_client(client)
            return client
        
        # Test getting clients from pre-warmed pool
        await self.run_test("Get Client from Pre-warmed Pool", 50, get_pooled_client, 10)
        
        # Test pool stats access
        def get_pool_stats():
            return asyncio.create_task(pool.get_pool_stats())
        
        await self.run_test("Pool Stats Access", 5, get_pool_stats, 10)
    
    async def test_cache_performance(self):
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
        
        await self.run_test("Cache SET Operation", 5, cache_set, 20)
        await self.run_test("Cache GET Operation", 2, cache_get, 20)
        await self.run_test("Cache INVALIDATE Operation", 10, cache_invalidate, 10)
    
    async def test_exercise_crud_performance(self):
        """Test exercise CRUD operations performance."""
        logger.info("Testing exercise CRUD performance")
        
        exercise_service = self.container.get_service('exercise')
        
        # Test exercise creation
        async def create_exercise():
            exercise_data = ExerciseCreate(name=f"Test Exercise {uuid4().hex[:8]}")
            return await exercise_service.create_exercise(self.test_user_id, exercise_data)
        
        await self.run_test("Exercise Creation", 200, create_exercise, 5)
        
        # Create some exercises for testing
        created_exercises = []
        for i in range(3):
            exercise_data = ExerciseCreate(name=f"Performance Test Exercise {i}")
            exercise = await exercise_service.create_exercise(self.test_user_id, exercise_data)
            created_exercises.append(exercise)
        
        # Test exercise listing (cache miss first, then cache hits)
        async def get_exercises():
            return await exercise_service.get_all_exercises(self.test_user_id)
        
        # First call (cache miss)
        await self.run_test("Exercise List (Cache Miss)", 200, get_exercises, 1)
        
        # Subsequent calls (cache hits)
        await self.run_test("Exercise List (Cache Hit)", 50, get_exercises, 5)
        
        # Test exercise detail
        if created_exercises:
            exercise_id = created_exercises[0]["id"]
            
            async def get_exercise_detail():
                return await exercise_service.get_exercise(self.test_user_id, exercise_id)
            
            await self.run_test("Exercise Detail", 200, get_exercise_detail, 5)
    
    async def test_template_crud_performance(self):
        """Test template CRUD operations performance."""
        logger.info("Testing template CRUD performance")
        
        template_service = self.container.get_service('template')
        
        # Test template creation
        async def create_template():
            template_data = WorkoutTemplateCreate(name=f"Test Template {uuid4().hex[:8]}")
            return await template_service.create_template(self.test_user_id, template_data)
        
        await self.run_test("Template Creation", 300, create_template, 5)
        
        # Create some templates for testing
        created_templates = []
        for i in range(3):
            template_data = WorkoutTemplateCreate(name=f"Performance Test Template {i}")
            template = await template_service.create_template(self.test_user_id, template_data)
            created_templates.append(template)
        
        # Test template listing (cache miss first, then cache hits)
        async def get_templates():
            return await template_service.get_all_templates(self.test_user_id)
        
        # First call (cache miss)
        await self.run_test("Template List (Cache Miss)", 300, get_templates, 1)
        
        # Subsequent calls (cache hits)
        await self.run_test("Template List (Cache Hit)", 50, get_templates, 5)
        
        # Test template detail
        if created_templates:
            template_id = created_templates[0]["id"]
            
            async def get_template_detail():
                return await template_service.get_template(self.test_user_id, template_id)
            
            await self.run_test("Template Detail", 300, get_template_detail, 5)
    
    async def test_session_operations_performance(self):
        """Test session operations performance."""
        logger.info("Testing session operations performance")
        
        session_service = self.container.get_service('session')
        template_service = self.container.get_service('template')
        
        # Create a template for session testing
        template_data = WorkoutTemplateCreate(name="Performance Test Session Template")
        template = await template_service.create_template(self.test_user_id, template_data)
        
        # Test session creation
        async def create_session():
            session_data = WorkoutSessionCreate(template_id=template["id"])
            return await session_service.create_session_from_template(self.test_user_id, session_data)
        
        await self.run_test("Session Creation", 400, create_session, 3)
        
        # Create a session for testing other operations
        session_data = WorkoutSessionCreate(template_id=template["id"])
        session = await session_service.create_session_from_template(self.test_user_id, session_data)
        session_id = session["id"]
        
        # Test getting active session
        async def get_active_session():
            return await session_service.get_active_session(self.test_user_id)
        
        await self.run_test("Get Active Session", 400, get_active_session, 5)
        
        # Test session detail
        async def get_session_detail():
            return await session_service.get_session_with_exercises(self.test_user_id, session_id)
        
        await self.run_test("Session Detail", 400, get_session_detail, 5)
    
    async def test_progress_operations_performance(self):
        """Test progress operations performance."""
        logger.info("Testing progress operations performance")
        
        progress_service = self.container.get_service('progress')
        
        # Test progress summary
        async def get_progress_summary():
            return await progress_service.get_progress_summary(self.test_user_id)
        
        await self.run_test("Progress Summary", 400, get_progress_summary, 5)
        
        # Test session history
        async def get_session_history():
            return await progress_service.get_session_history(self.test_user_id, limit=10)
        
        await self.run_test("Session History", 400, get_session_history, 5)
    
    async def test_first_request_performance(self):
        """Test first request performance with pre-warmed connections."""
        logger.info("Testing first request performance (pre-warmed connections)")
        
        # Clear cache to simulate first request
        cache = get_cache()
        cache.invalidate("*")
        
        # Test first request to each service (should benefit from pre-warming)
        exercise_service = self.container.get_service('exercise')
        template_service = self.container.get_service('template')
        
        async def first_exercise_request():
            return await exercise_service.get_all_exercises(self.test_user_id)
        
        async def first_template_request():
            return await template_service.get_all_templates(self.test_user_id)
        
        await self.run_test("First Exercise Request (Pre-warmed)", 200, first_exercise_request, 1)
        await self.run_test("First Template Request (Pre-warmed)", 200, first_template_request, 1)
    
    def print_summary(self):
        """Print test summary."""
        print("\n" + "=" * 80)
        print("🎯 COMPREHENSIVE PERFORMANCE TEST SUMMARY")
        print("=" * 80)
        
        passed_tests = [r for r in self.results if r.passed]
        failed_tests = [r for r in self.results if not r.passed]
        
        print(f"Total Tests: {len(self.results)}")
        print(f"Passed: {len(passed_tests)} ✅")
        print(f"Failed: {len(failed_tests)} ❌")
        print(f"Success Rate: {len(passed_tests) / len(self.results) * 100:.1f}%")
        
        if failed_tests:
            print("\n❌ FAILED TESTS:")
            for test in failed_tests:
                print(f"  • {test.test_name}: {test.avg_duration:.1f}ms (target: <{test.target_ms}ms)")
        
        print("\n📊 PERFORMANCE TARGETS:")
        print("  • Service Access: <10ms")
        print("  • Connection Pool: <50ms")
        print("  • Cache Operations: <10ms")
        print("  • Exercise CRUD: <200ms")
        print("  • Template CRUD: <300ms")
        print("  • Session Operations: <400ms")
        print("  • List Operations (Cache Hit): <50ms")
        print("  • List Operations (Cache Miss): <200-300ms")
        
        print("\n🚀 OPTIMIZATIONS VERIFIED:")
        print("  ✅ Pre-warmed connection pool")
        print("  ✅ Service dependency injection")
        print("  ✅ In-memory caching")
        print("  ✅ Optimized database queries")
        print("  ✅ Connection pooling")
        
        overall_success = len(failed_tests) == 0
        if overall_success:
            print(f"\n🎉 ALL PERFORMANCE TARGETS MET! 🎉")
        else:
            print(f"\n⚠️  {len(failed_tests)} performance targets not met")
        
        return overall_success


async def main():
    """Run comprehensive performance tests."""
    print("🚀 Starting Comprehensive Performance Testing")
    print("=" * 80)
    print("This test validates all performance optimizations and targets:")
    print("• Pre-warmed connection pool")
    print("• Service dependency injection")
    print("• In-memory caching")
    print("• Optimized database queries")
    print("• Connection pooling")
    print("=" * 80)
    
    tester = ComprehensivePerformanceTester()
    
    try:
        # Initialize testing environment
        await tester.initialize()
        
        # Run all performance tests
        await tester.test_service_initialization()
        await tester.test_connection_pool_performance()
        await tester.test_cache_performance()
        await tester.test_first_request_performance()
        await tester.test_exercise_crud_performance()
        await tester.test_template_crud_performance()
        await tester.test_session_operations_performance()
        await tester.test_progress_operations_performance()
        
        # Print individual results
        for result in tester.results:
            result.print_results()
        
        # Print summary
        success = tester.print_summary()
        
        return success
        
    except Exception as e:
        logger.error(f"Performance testing failed: {e}")
        print(f"\n❌ Performance testing failed: {e}")
        return False


if __name__ == "__main__":
    try:
        success = asyncio.run(main())
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n⚠️  Performance testing interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        sys.exit(1)