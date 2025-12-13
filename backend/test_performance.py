#!/usr/bin/env python3
"""
Backend Performance Testing Script

This script tests the actual performance of API endpoints to measure
response times and verify performance targets are met.
"""
import time
import asyncio
import statistics
from typing import List, Dict, Any
from uuid import uuid4

# Import services for direct testing
from app.services.auth_service import AuthService
from app.services.exercise_service import ExerciseService
from app.services.template_service import TemplateService
from app.services.session_service import SessionService
from app.services.progress_service import ProgressService
from app.models.schemas import (
    UserCreate, UserLogin, ExerciseCreate, WorkoutTemplateCreate,
    WorkoutSessionCreate
)


class PerformanceTester:
    """Performance testing utility."""
    
    def __init__(self):
        """Initialize the performance tester."""
        self.results = {}
        
    def time_function(self, func, *args, **kwargs):
        """Time a function execution."""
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
    
    def run_multiple_times(self, func, iterations=5, *args, **kwargs):
        """Run a function multiple times and collect statistics."""
        durations = []
        errors = []
        
        for i in range(iterations):
            duration, result, error = self.time_function(func, *args, **kwargs)
            durations.append(duration)
            if error:
                errors.append(error)
        
        return {
            'durations': durations,
            'min': min(durations),
            'max': max(durations),
            'avg': statistics.mean(durations),
            'median': statistics.median(durations),
            'errors': errors,
            'success_rate': (iterations - len(errors)) / iterations * 100
        }
    
    async def run_multiple_times_async(self, func, iterations=5, *args, **kwargs):
        """Run an async function multiple times and collect statistics."""
        durations = []
        errors = []
        
        for i in range(iterations):
            duration, result, error = await self.time_async_function(func, *args, **kwargs)
            durations.append(duration)
            if error:
                errors.append(error)
        
        return {
            'durations': durations,
            'min': min(durations),
            'max': max(durations),
            'avg': statistics.mean(durations),
            'median': statistics.median(durations),
            'errors': errors,
            'success_rate': (iterations - len(errors)) / iterations * 100
        }
    
    def print_results(self, test_name: str, stats: Dict[str, Any], target_ms: int = None):
        """Print formatted test results."""
        print(f"\n📊 {test_name}")
        print("-" * 50)
        print(f"Average: {stats['avg']:.1f}ms")
        print(f"Median:  {stats['median']:.1f}ms")
        print(f"Min:     {stats['min']:.1f}ms")
        print(f"Max:     {stats['max']:.1f}ms")
        print(f"Success: {stats['success_rate']:.1f}%")
        
        if target_ms:
            if stats['avg'] <= target_ms:
                print(f"✅ Target: <{target_ms}ms (PASSED)")
            else:
                print(f"❌ Target: <{target_ms}ms (FAILED)")
        
        if stats['errors']:
            print(f"⚠️  Errors: {len(stats['errors'])}")
            for error in stats['errors'][:3]:  # Show first 3 errors
                print(f"   - {error}")


async def test_service_performance():
    """Test the performance of various services."""
    tester = PerformanceTester()
    
    print("🚀 Backend Performance Testing")
    print("=" * 70)
    
    # Test 1: Service Initialization
    print("\n🔧 Service Initialization Tests")
    
    def create_auth_service():
        return AuthService()
    
    def create_exercise_service():
        return ExerciseService()
    
    def create_template_service():
        return TemplateService()
    
    stats = tester.run_multiple_times(create_auth_service, 10)
    tester.print_results("AuthService Creation", stats, 50)
    
    stats = tester.run_multiple_times(create_exercise_service, 10)
    tester.print_results("ExerciseService Creation", stats, 50)
    
    stats = tester.run_multiple_times(create_template_service, 10)
    tester.print_results("TemplateService Creation", stats, 50)
    
    # Test 2: Exercise Operations
    print("\n💪 Exercise Service Tests")
    
    exercise_service = ExerciseService()
    user_id = uuid4()
    
    # Test exercise creation
    def create_exercise():
        exercise_data = ExerciseCreate(name=f"Test Exercise {uuid4().hex[:8]}")
        return exercise_service.create_exercise(user_id, exercise_data)
    
    stats = await tester.run_multiple_times_async(create_exercise, 5)
    tester.print_results("Exercise Creation", stats, 200)
    
    # Test exercise listing (should benefit from caching)
    async def get_exercises():
        return await exercise_service.get_all_exercises(user_id)
    
    # First call (cache miss)
    stats = await tester.run_multiple_times_async(get_exercises, 1)
    tester.print_results("Exercise List (Cache Miss)", stats, 300)
    
    # Subsequent calls (cache hit)
    stats = await tester.run_multiple_times_async(get_exercises, 5)
    tester.print_results("Exercise List (Cache Hit)", stats, 50)
    
    # Test 3: Template Operations
    print("\n📋 Template Service Tests")
    
    template_service = TemplateService()
    
    # Test template creation
    async def create_template():
        template_data = WorkoutTemplateCreate(name=f"Test Template {uuid4().hex[:8]}")
        return await template_service.create_template(user_id, template_data)
    
    stats = await tester.run_multiple_times_async(create_template, 5)
    tester.print_results("Template Creation", stats, 200)
    
    # Test template listing (should benefit from caching)
    async def get_templates():
        return await template_service.get_all_templates(user_id)
    
    # First call (cache miss)
    stats = await tester.run_multiple_times_async(get_templates, 1)
    tester.print_results("Template List (Cache Miss)", stats, 300)
    
    # Subsequent calls (cache hit)
    stats = await tester.run_multiple_times_async(get_templates, 5)
    tester.print_results("Template List (Cache Hit)", stats, 50)
    
    # Test 4: Session Operations
    print("\n🏋️ Session Service Tests")
    
    session_service = SessionService()
    
    # Create a template first for session testing
    template = await template_service.create_template(
        user_id, 
        WorkoutTemplateCreate(name="Performance Test Template")
    )
    
    # Test session creation
    async def create_session():
        session_data = WorkoutSessionCreate(template_id=template["id"])
        return await session_service.create_session_from_template(user_id, session_data)
    
    stats = await tester.run_multiple_times_async(create_session, 3)
    tester.print_results("Session Creation", stats, 300)
    
    # Test 5: Progress Operations
    print("\n📈 Progress Service Tests")
    
    progress_service = ProgressService()
    
    # Test progress summary
    async def get_progress_summary():
        return await progress_service.get_progress_summary(user_id)
    
    stats = await tester.run_multiple_times_async(get_progress_summary, 5)
    tester.print_results("Progress Summary", stats, 400)
    
    # Test session history
    async def get_session_history():
        return await progress_service.get_session_history(user_id, limit=10)
    
    stats = await tester.run_multiple_times_async(get_session_history, 5)
    tester.print_results("Session History", stats, 400)
    
    # Test 6: Database Connection Performance
    print("\n🗄️ Database Connection Tests")
    
    from app.database import get_supabase_client, get_connection_pool
    
    def create_client():
        return get_supabase_client()
    
    stats = tester.run_multiple_times(create_client, 10)
    tester.print_results("Database Client Creation", stats, 100)
    
    # Test connection pool
    def get_pool():
        return get_connection_pool()
    
    stats = tester.run_multiple_times(get_pool, 10)
    tester.print_results("Connection Pool Access", stats, 10)
    
    print("\n" + "=" * 70)
    print("🎯 Performance Summary")
    print("=" * 70)
    print("Targets:")
    print("  • Service Creation: < 50ms")
    print("  • CRUD Operations: < 200ms")
    print("  • List Operations (Cache Miss): < 300ms")
    print("  • List Operations (Cache Hit): < 50ms")
    print("  • Complex Operations: < 400ms")
    print("  • Database Connections: < 100ms")
    print("\n✅ Performance testing completed!")


def test_import_performance():
    """Test import performance."""
    print("📦 Import Performance Tests")
    print("-" * 50)
    
    tester = PerformanceTester()
    
    # Test service imports
    def import_auth_service():
        from app.services.auth_service import AuthService
        return AuthService
    
    def import_exercise_service():
        from app.services.exercise_service import ExerciseService
        return ExerciseService
    
    stats = tester.run_multiple_times(import_auth_service, 5)
    tester.print_results("AuthService Import", stats, 100)
    
    stats = tester.run_multiple_times(import_exercise_service, 5)
    tester.print_results("ExerciseService Import", stats, 100)


if __name__ == "__main__":
    print("Starting Backend Performance Tests...")
    print("This may take a few minutes...\n")
    
    # Test imports first
    test_import_performance()
    
    # Test service performance
    try:
        asyncio.run(test_service_performance())
    except Exception as e:
        print(f"❌ Performance testing failed: {e}")
        print("Make sure the database is accessible and configured correctly.")
        exit(1)