#!/usr/bin/env python3
"""
Test connection performance: pooled vs non-pooled clients
"""
import asyncio
import time
import statistics
from app.database import get_supabase_client, get_supabase_client_async, return_supabase_client


def time_sync_client_creation(iterations=10):
    """Test synchronous client creation (current approach)."""
    durations = []
    
    for i in range(iterations):
        start_time = time.time()
        client = get_supabase_client()
        end_time = time.time()
        duration = (end_time - start_time) * 1000  # Convert to ms
        durations.append(duration)
    
    return {
        'avg': statistics.mean(durations),
        'min': min(durations),
        'max': max(durations),
        'median': statistics.median(durations)
    }


async def time_async_client_creation(iterations=10):
    """Test async pooled client creation (optimized approach)."""
    durations = []
    clients = []
    
    for i in range(iterations):
        start_time = time.time()
        client = await get_supabase_client_async()
        end_time = time.time()
        duration = (end_time - start_time) * 1000  # Convert to ms
        durations.append(duration)
        clients.append(client)
    
    # Return clients to pool
    for client in clients:
        await return_supabase_client(client)
    
    return {
        'avg': statistics.mean(durations),
        'min': min(durations),
        'max': max(durations),
        'median': statistics.median(durations)
    }


async def test_pool_reuse():
    """Test that pool actually reuses connections."""
    print("🔄 Testing Connection Pool Reuse")
    print("-" * 50)
    
    # First request (should create new connection)
    start_time = time.time()
    client1 = await get_supabase_client_async()
    first_duration = (time.time() - start_time) * 1000
    
    # Return to pool
    await return_supabase_client(client1)
    
    # Second request (should reuse from pool)
    start_time = time.time()
    client2 = await get_supabase_client_async()
    second_duration = (time.time() - start_time) * 1000
    
    # Return to pool
    await return_supabase_client(client2)
    
    print(f"First request (new connection): {first_duration:.1f}ms")
    print(f"Second request (from pool): {second_duration:.1f}ms")
    print(f"Improvement: {((first_duration - second_duration) / first_duration * 100):.1f}%")
    
    return first_duration, second_duration


async def main():
    """Run connection performance tests."""
    print("🚀 Connection Performance Testing")
    print("=" * 70)
    
    # Test 1: Synchronous client creation (current)
    print("\n📊 Synchronous Client Creation (Current)")
    sync_stats = time_sync_client_creation(5)
    print(f"Average: {sync_stats['avg']:.1f}ms")
    print(f"Min: {sync_stats['min']:.1f}ms")
    print(f"Max: {sync_stats['max']:.1f}ms")
    
    # Test 2: Async pooled client creation (optimized)
    print("\n📊 Async Pooled Client Creation (Optimized)")
    async_stats = await time_async_client_creation(5)
    print(f"Average: {async_stats['avg']:.1f}ms")
    print(f"Min: {async_stats['min']:.1f}ms")
    print(f"Max: {async_stats['max']:.1f}ms")
    
    # Test 3: Pool reuse verification
    await test_pool_reuse()
    
    # Summary
    print("\n" + "=" * 70)
    print("🎯 Performance Comparison")
    print("=" * 70)
    improvement = ((sync_stats['avg'] - async_stats['avg']) / sync_stats['avg']) * 100
    print(f"Synchronous (current): {sync_stats['avg']:.1f}ms average")
    print(f"Async pooled (optimized): {async_stats['avg']:.1f}ms average")
    print(f"Performance improvement: {improvement:.1f}%")
    
    if async_stats['avg'] < 100:
        print("✅ Async pooled connections meet <100ms target")
    else:
        print("❌ Async pooled connections still too slow")
    
    if sync_stats['avg'] > 500:
        print("❌ Synchronous connections exceed 500ms (major bottleneck)")
    else:
        print("✅ Synchronous connections under 500ms")


if __name__ == "__main__":
    asyncio.run(main())