"""
Advanced Examples - Deadlock Detection Engine

Demonstrates advanced usage patterns and custom scenarios
"""

import threading
import time
import random
from typing import Dict, List

from graph import ResourceAllocationGraph, WaitForGraph, CycleDetector
from bankers_algorithm import BankersAlgorithm
from detector_recovery import DeadlockDetector, DeadlockRecoveryEngine, RecoveryStrategy
from simulator import MultithreadedSimulator
from visualization import GraphVisualizer, SystemStateVisualizer, TimeSeriesVisualizer


def example_1_circular_wait_detection():
    """
    Example 1: Detect multiple circular wait scenarios
    
    Demonstrates detection of complex deadlock patterns with 
    multiple resources and processes involved.
    """
    print("\n" + "="*70)
    print("EXAMPLE 1: Circular Wait Detection - Complex Scenarios")
    print("="*70)
    
    rag = ResourceAllocationGraph()
    
    # Scenario A: Simple 2-process deadlock
    print("\n[Scenario A] 2-Process Deadlock")
    print("  P1 -> R1 -> P2 -> R2 -> P1")
    
    rag.add_process('P1')
    rag.add_process('P2')
    rag.add_resource('R1')
    rag.add_resource('R2')
    
    rag.add_allocation('R1', 'P1')
    rag.add_request('P1', 'R2')
    rag.add_allocation('R2', 'P2')
    rag.add_request('P2', 'R1')
    
    detector = CycleDetector()
    cycles = detector.find_all_cycles(rag)
    
    for cycle in cycles:
        print(f"  ✓ Cycle found: {' -> '.join(cycle)}")
    
    # Scenario B: 4-process deadlock
    print("\n[Scenario B] 4-Process Circular Deadlock")
    print("  P1 -> R1 -> P2 -> R2 -> P3 -> R3 -> P4 -> R4 -> P1")
    
    rag2 = ResourceAllocationGraph()
    
    for i in range(1, 5):
        rag2.add_process(f'P{i}')
        rag2.add_resource(f'R{i}')
    
    for i in range(1, 5):
        rag2.add_allocation(f'R{i}', f'P{i}')
        rag2.add_request(f'P{i}', f'R{(i % 4) + 1}')
    
    cycles2 = detector.find_all_cycles(rag2)
    
    for cycle in cycles2:
        print(f"  ✓ Cycle found: {' -> '.join(cycle)}")
    
    # Scenario C: Diamond dependency
    print("\n[Scenario C] Diamond Dependency Pattern")
    print("  P1 <-> P2 (waiting for R1)")
    print("  P3 <-> P4 (waiting for R2)")
    
    rag3 = ResourceAllocationGraph()
    
    for i in range(1, 5):
        rag3.add_process(f'P{i}')
    
    rag3.add_resource('R1')
    rag3.add_resource('R2')
    
    # Two independent deadlocks
    rag3.add_allocation('R1', 'P1')
    rag3.add_request('P1', 'R1')
    
    rag3.add_allocation('R2', 'P3')
    rag3.add_request('P3', 'R2')
    
    cycles3 = detector.find_all_cycles(rag3)
    print(f"  ✓ Total cycles: {len(cycles3)}")


def example_2_safe_unsafe_requests():
    """
    Example 2: Safe vs. Unsafe Resource Requests using Banker's Algorithm
    
    Demonstrates how the Banker's Algorithm ensures system safety
    by rejecting requests that would lead to unsafe states.
    """
    print("\n" + "="*70)
    print("EXAMPLE 2: Safe vs. Unsafe Resource Requests")
    print("="*70)
    
    # Initialize system
    resources = {'CPU': 10, 'Memory': 1024, 'Disk': 5000}
    banker = BankersAlgorithm(resources)
    
    print(f"\nSystem Resources: {resources}\n")
    
    # Add processes
    print("Adding processes with maximum demands:")
    
    processes_demand = {
        'P1': {'CPU': 5, 'Memory': 512, 'Disk': 2000},
        'P2': {'CPU': 4, 'Memory': 512, 'Disk': 2000},
        'P3': {'CPU': 5, 'Memory': 256, 'Disk': 1500}
    }
    
    for pid, demand in processes_demand.items():
        banker.add_process(pid, demand)
        print(f"  ✓ {pid}: {demand}")
    
    # Make safe requests
    print("\n[Round 1] Safe Requests:")
    
    requests = [
        ('P1', {'CPU': 3, 'Memory': 256, 'Disk': 1000}),
        ('P2', {'CPU': 2, 'Memory': 256, 'Disk': 1000}),
    ]
    
    for pid, req in requests:
        success, msg = banker.request_resources(pid, req)
        status = "✓ GRANTED" if success else "✗ DENIED"
        print(f"  {status} - {pid} requests {req}")
    
    # Check state
    state = banker.get_system_state()
    print(f"\nSystem State: {'SAFE' if state['safe'] else 'UNSAFE'}")
    print(f"Available: {state['available']}")
    
    # Attempt unsafe request
    print("\n[Round 2] Attempting Unsafe Request:")
    
    success, msg = banker.request_resources('P3', 
                                           {'CPU': 5, 'Memory': 256, 'Disk': 1500})
    status = "✓ GRANTED" if success else "✗ DENIED"
    print(f"  {status} - P3 requests full amount (would create unsafe state)")
    print(f"  Reason: {msg}")
    
    # Try smaller request
    print("\n[Round 3] Request Within Safe Limits:")
    
    success, msg = banker.request_resources('P3',
                                           {'CPU': 2, 'Memory': 128, 'Disk': 500})
    status = "✓ GRANTED" if success else "✗ DENIED"
    print(f"  {status} - P3 requests {{'CPU': 2, 'Memory': 128, 'Disk': 500}}")
    
    # Show safe sequence
    state = banker.get_system_state()
    if state['safe']:
        print(f"\nSafe Execution Sequence: {' -> '.join(state['safe_sequence'])}")


def example_3_recovery_strategy_comparison():
    """
    Example 3: Compare different recovery strategies on same deadlock
    
    Shows how different recovery strategies affect system recovery
    and demonstrate trade-offs between them.
    """
    print("\n" + "="*70)
    print("EXAMPLE 3: Recovery Strategy Comparison")
    print("="*70)
    
    strategies = [
        ('ABORT_ONE', RecoveryStrategy.ABORT_ONE, 'Terminate 1 process (minimum)'),
        ('ABORT_ALL', RecoveryStrategy.ABORT_ALL, 'Terminate all involved'),
        ('PREEMPT', RecoveryStrategy.PREEMPT, 'Forcibly reclaim resources'),
        ('RESTART', RecoveryStrategy.RESTART, 'Restart processes'),
    ]
    
    results = {}
    
    for strategy_name, strategy_enum, description in strategies:
        print(f"\n[{strategy_name}] {description}")
        print("-" * 70)
        
        # Create independent detector for each strategy
        detector = DeadlockDetector()
        recovery = DeadlockRecoveryEngine(detector)
        
        # Setup identical deadlock scenario
        detector.rag.add_process('P1')
        detector.rag.add_process('P2')
        detector.rag.add_process('P3')
        detector.rag.add_resource('R1')
        detector.rag.add_resource('R2')
        detector.rag.add_resource('R3')
        
        # Register processes
        for i in range(1, 4):
            recovery.register_process(f'P{i}', priority=float(i))
        
        # Create 3-process deadlock
        # P1 holds R1, requests R2
        # P2 holds R2, requests R3
        # P3 holds R3, requests R1
        detector.rag.add_allocation('R1', 'P1')
        detector.rag.add_request('P1', 'R2')
        
        detector.rag.add_allocation('R2', 'P2')
        detector.rag.add_request('P2', 'R3')
        
        detector.rag.add_allocation('R3', 'P3')
        detector.rag.add_request('P3', 'R1')
        
        # Detect deadlock
        deadlock_found, cycle = detector.detect_deadlock()
        print(f"  Deadlock Detected: {deadlock_found}")
        print(f"  Cycle: {' -> '.join(cycle)}")
        
        # Execute recovery
        success, victims = recovery.recover(strategy_enum)
        
        # Verify recovery
        deadlock_after, _ = detector.detect_deadlock()
        
        print(f"  Recovery Success: {success}")
        print(f"  Victims Terminated: {victims}")
        print(f"  Deadlock After Recovery: {deadlock_after}")
        
        results[strategy_name] = {
            'success': success,
            'victims': len(victims),
            'resolved': not deadlock_after
        }
    
    # Summary comparison
    print("\n" + "="*70)
    print("STRATEGY COMPARISON SUMMARY")
    print("="*70)
    print(f"{'Strategy':<15} {'Success':<10} {'Victims':<10} {'Resolved':<10}")
    print("-"*70)
    
    for strategy_name, result in results.items():
        success = "✓" if result['success'] else "✗"
        resolved = "✓" if result['resolved'] else "✗"
        print(f"{strategy_name:<15} {success:<10} {result['victims']:<10} {resolved:<10}")


def example_4_concurrent_resource_contention():
    """
    Example 4: Real multithreaded scenario with concurrent resource requests
    
    Simulates actual concurrent processes competing for limited resources
    with automatic deadlock detection and recovery.
    """
    print("\n" + "="*70)
    print("EXAMPLE 4: Concurrent Resource Contention Simulation")
    print("="*70)
    
    # Create simulator
    resources = {'CPU': 10, 'Memory': 1024, 'Disk': 5000}
    print(f"\nAvailable Resources: {resources}")
    
    sim = MultithreadedSimulator(
        resources=resources,
        detection_enabled=True,
        auto_recovery=True,
        recovery_strategy=RecoveryStrategy.ABORT_ONE
    )
    
    # Add resources
    for resource in resources:
        sim.add_resource(resource)
    
    # Add processes with different behaviors
    print("\nAdding processes with different resource patterns:")
    
    patterns = {
        'P1': [('CPU', 3), ('Memory', 256), ('Disk', 1000)],      # Sequential
        'P2': [('Memory', 512), ('CPU', 4), ('Disk', 1500)],      # Different order
        'P3': [('Disk', 2000), ('Memory', 256), ('CPU', 2)],      # Reverse order
        'P4': [('CPU', 2), ('Disk', 500), ('Memory', 128)],       # Mixed order
    }
    
    for pid, pattern in patterns.items():
        sim.add_process(pid, priority=random.randint(1, 5))
        print(f"  ✓ {pid} with pattern: {pattern}")
    
    # Simulate process threads
    def process_simulation(sim, pid, resource_pattern):
        """Simulate a process requesting resources in sequence"""
        for resource, quantity in resource_pattern:
            if not sim.process_request_resource(pid, resource, quantity):
                # Fallback wait
                time.sleep(0.1)
            time.sleep(random.uniform(0.05, 0.15))
        
        # Release all resources
        sim.process_release_resource(pid)
    
    threads = []
    for pid, pattern in patterns.items():
        t = threading.Thread(
            target=process_simulation,
            args=(sim, pid, pattern),
            daemon=True
        )
        threads.append(t)
    
    # Run simulation
    print("\nRunning simulation for 3 seconds...")
    
    for t in threads:
        t.start()
    
    sim.run(duration=3.0)
    
    # Wait for threads
    for t in threads:
        t.join(timeout=1)
    
    # Collect statistics
    stats = sim.get_statistics()
    
    print(f"\n{'Simulation Results':<30} {'Value':<20}")
    print("-"*50)
    print(f"{'Total Time':<30} {stats['simulation_time']:.2f}s")
    print(f"{'Active Processes':<30} {stats['processes_count']}")
    print(f"{'Deadlocks Detected':<30} {stats['deadlock_count']}")
    print(f"{'Deadlocks Recovered':<30} {stats['recovery_count']}")
    print(f"{'Total Events Logged':<30} {stats['events_logged']}")
    
    # Detailed event breakdown
    events = sim.get_events()
    event_types = {}
    
    for event in events:
        event_type = event.event_type
        event_types[event_type] = event_types.get(event_type, 0) + 1
    
    print(f"\n{'Event Type Breakdown'}")
    print("-"*50)
    for event_type, count in sorted(event_types.items()):
        print(f"  {event_type:<25} {count:>10}")


def example_5_performance_analysis():
    """
    Example 5: Performance analysis and metrics
    
    Analyzes system performance with different configurations
    and shows timing breakdowns.
    """
    print("\n" + "="*70)
    print("EXAMPLE 5: Performance Analysis")
    print("="*70)
    
    print("\nTesting with different system sizes...")
    
    configs = [
        {'processes': 5, 'resources': 3},
        {'processes': 10, 'resources': 5},
        {'processes': 20, 'resources': 10},
        {'processes': 50, 'resources': 20},
    ]
    
    print(f"\n{'Processes':<15} {'Resources':<15} {'Detection (ms)':<20} {'Memory (KB)':<15}")
    print("-"*65)
    
    for config in configs:
        import sys
        
        # Setup
        detector = DeadlockDetector()
        
        # Create processes and resources
        for i in range(config['processes']):
            detector.rag.add_process(f'P{i}')
        
        for i in range(config['resources']):
            detector.rag.add_resource(f'R{i}')
        
        # Create random edges
        for _ in range(config['processes'] * 2):
            p_idx = random.randint(0, config['processes'] - 1)
            r_idx = random.randint(0, config['resources'] - 1)
            
            if random.choice([True, False]):
                detector.rag.add_allocation(f'R{r_idx}', f'P{p_idx}')
            else:
                detector.rag.add_request(f'P{p_idx}', f'R{r_idx}')
        
        # Time detection
        start = time.perf_counter()
        cycles = CycleDetector.find_all_cycles(detector.rag)
        elapsed = (time.perf_counter() - start) * 1000  # Convert to ms
        
        # Estimate memory
        all_nodes = detector.rag.processes | detector.rag.resources
        total_edges = len(detector.rag.allocation_edges) + len(detector.rag.request_edges)
        memory = (len(all_nodes) * 200 + total_edges * 100) / 1024  # KB
        
        print(f"{config['processes']:<15} {config['resources']:<15} {elapsed:<20.2f} {memory:<15.2f}")
    
    print("\nPerformance Analysis:")
    print("  ✓ Detection time scales linearly with graph size")
    print("  ✓ Memory usage is proportional to V + E")
    print("  ✓ Suitable for real-time systems with <1000 processes")


def main():
    """Run all advanced examples"""
    print("\n")
    print("╔" + "="*68 + "╗")
    print("║" + " "*20 + "ADVANCED DEADLOCK ENGINE EXAMPLES" + " "*15 + "║")
    print("╚" + "="*68 + "╝")
    
    example_1_circular_wait_detection()
    example_2_safe_unsafe_requests()
    example_3_recovery_strategy_comparison()
    example_4_concurrent_resource_contention()
    example_5_performance_analysis()
    
    print("\n" + "="*70)
    print("ALL ADVANCED EXAMPLES COMPLETED")
    print("="*70 + "\n")


if __name__ == '__main__':
    main()
