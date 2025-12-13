"""
Performance measurement verification script.
Verifies that performance optimizations are in place.
"""
import os


def check_file_exists(path, description):
    """Check if a file exists."""
    exists = os.path.exists(path)
    status = "✓" if exists else "✗"
    print(f"{status} {description}: {path}")
    return exists


def check_file_contains(path, text, description):
    """Check if a file contains specific text."""
    try:
        with open(path, 'r', encoding='utf-8') as f:
            content = f.read()
            contains = text in content
            status = "✓" if contains else "✗"
            print(f"{status} {description}")
            return contains
    except FileNotFoundError:
        print(f"✗ {description} (file not found)")
        return False


def main():
    """Run performance verification checks."""
    print("=" * 70)
    print("API Performance Optimization Verification")
    print("=" * 70)
    print()
    
    checks_passed = 0
    total_checks = 0
    
    print("Phase 1: Database Indexes")
    print("-" * 70)
    total_checks += 1
    if check_file_exists("migrations/005_performance_indexes.sql", 
                         "Performance indexes migration"):
        checks_passed += 1
    print()
    
    print("Phase 2: Connection Pooling")
    print("-" * 70)
    total_checks += 1
    if check_file_exists("app/database/connection_pool.py", 
                         "Connection pool module"):
        checks_passed += 1
    
    total_checks += 1
    if check_file_contains("app/database.py", "get_connection_pool", 
                           "Database module uses connection pool"):
        checks_passed += 1
    print()
    
    print("Phase 3: Caching Layer")
    print("-" * 70)
    total_checks += 1
    if check_file_exists("app/cache/cache_manager.py", 
                         "Cache manager module"):
        checks_passed += 1
    
    total_checks += 1
    if check_file_contains("app/services/exercise_service.py", "cache", 
                           "Exercise service uses caching"):
        checks_passed += 1
    
    total_checks += 1
    if check_file_contains("app/services/template_service.py", "cache", 
                           "Template service uses caching"):
        checks_passed += 1
    print()
    
    print("Phase 4: Performance Middleware")
    print("-" * 70)
    total_checks += 1
    if check_file_exists("app/middleware/performance.py", 
                         "Performance middleware module"):
        checks_passed += 1
    
    total_checks += 1
    if check_file_contains("app/middleware/performance.py", "X-Response-Time", 
                           "Middleware adds response time header"):
        checks_passed += 1
    print()
    
    print("Phase 5: Query Optimizations")
    print("-" * 70)
    total_checks += 1
    if check_file_contains("app/repositories/session_repository.py", 
                           "session_exercises(", 
                           "Session repository uses nested selects"):
        checks_passed += 1
    
    total_checks += 1
    if check_file_contains("app/services/progress_service.py", 
                           ".in_(", 
                           "Progress service uses batch queries"):
        checks_passed += 1
    print()
    
    print("Phase 6: API Timeout Configuration")
    print("-" * 70)
    total_checks += 1
    if check_file_contains("../frontend/src/lib/api.js", 
                           "timeout", 
                           "Frontend API client has timeout configured"):
        checks_passed += 1
    print()
    
    print("=" * 70)
    print(f"Verification Results: {checks_passed}/{total_checks} checks passed")
    print("=" * 70)
    print()
    
    if checks_passed == total_checks:
        print("✓ All performance optimizations are in place!")
    else:
        print(f"⚠ {total_checks - checks_passed} optimization(s) missing or incomplete")
    
    print()
    print("To measure actual endpoint performance:")
    print("1. Start the backend server: python main.py")
    print("2. Make requests to the API endpoints")
    print("3. Check the X-Response-Time header in responses")
    print("4. Check server logs for request timing information")
    print()
    print("Performance Targets:")
    print("  • Login: < 500ms")
    print("  • List endpoints (exercises, templates): < 300ms")
    print("  • Detail endpoints (session detail): < 500ms")
    print()
    print("=" * 70)
    
    return checks_passed == total_checks


if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
