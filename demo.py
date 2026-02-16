"""
Main Demo Application - Deadlock Detection Engine

Demonstrates various deadlock scenarios and recovery mechanisms
"""

import time
import threading
from typing import List, Dict
import random

from graph import ResourceAllocationGraph, WaitForGraph, CycleDetector
from bankers_algorithm import BankersAlgorithm
from detector_recovery import DeadlockDetector, DeadlockRecoveryEngine, RecoveryStrategy
from simulator import MultithreadedSimulator, SimulatedProcess, ProcessState
from visualization import GraphVisualizer, SystemStateVisualizer, TimeSeriesVisualizer


def demo_basic_deadlock_detection():
    """
    Demonstrate basic deadlock detection using RAG and WFG
    """
    print("=" * 70)
    print("DEMO 1: Basic Deadlock Detection")
    print("=" * 70)
    
    # Create Resource Allocation Graph
    rag = ResourceAllocationGraph()
    
    # Add processes
    p1 = rag.add_process("P1")
    p2 = rag.add_process("P2")
    
    # Add resources
    r1 = rag.add_resource("R1")
    r2 = rag.add_resource("R2")
    
    # Create a deadlock scenario:
    # P1 holds R1 and requests R2
    # P2 holds R2 and requests R1
    print("\nScenario: Creating circular deadlock")
    print("  - P1 holds R1, requests R2")
    print("  - P2 holds R2, requests R1")
    
    rag.add_allocation("R1", "P1")  # R1 -> P1
    rag.add_request("P1", "R2")      # P1 -> R2
    
    rag.add_allocation("R2", "P2")  # R2 -> P2
    rag.add_request("P2", "R1")      # P2 -> R1
    
    # Detect cycle
    detector = CycleDetector()
    cycles = detector.find_all_cycles(rag)
    
    print(f"\nCycles found: {len(cycles)}")
    for cycle in cycles:
        print(f"  Cycle: {' -> '.join(cycle)}")
    
    # Visualize
    print("\nGenerating graph visualization...")
    fig = GraphVisualizer.visualize_rag(rag, 
                                       title="Resource Allocation Graph - Deadlock Detected",
                                       highlight_cycle=cycles[0] if cycles else None)
    print("✓ RAG visualization complete")
    
    return cycles


def demo_bankers_algorithm():
    """
    Demonstrate Banker's Algorithm for deadlock prevention
    """
    print("\n" + "=" * 70)
    print("DEMO 2: Banker's Algorithm - Deadlock Prevention")
    print("=" * 70)
    
    # Initialize system with resources
    resources = {'CPU': 10, 'Memory': 512, 'Disk': 1000}
    print(f"\nSystem Resources: {resources}")
    
    banker = BankersAlgorithm(resources)
    
    # Add processes with their maximum demands
    print("\nAdding processes with maximum demands:")
    
    processes = {
        'P1': {'CPU': 5, 'Memory': 256, 'Disk': 500},
        'P2': {'CPU': 3, 'Memory': 128, 'Disk': 300},
        'P3': {'CPU': 4, 'Memory': 256, 'Disk': 400}
    }
    
    for pid, demand in processes.items():
        success = banker.add_process(pid, demand)
        status = "✓" if success else "✗"
        print(f"  {status} {pid}: {demand}")
    
    # Make requests
    print("\nMaking resource requests:")
    
    # P1 requests some resources
    success1, msg1 = banker.request_resources('P1', {'CPU': 3, 'Memory': 128, 'Disk': 200})
    print(f"  {'✓' if success1 else '✗'} P1 request: {msg1}")
    
    # P2 requests resources
    success2, msg2 = banker.request_resources('P2', {'CPU': 2, 'Memory': 64, 'Disk': 100})
    print(f"  {'✓' if success2 else '✗'} P2 request: {msg2}")
    
    # P3 requests resources
    success3, msg3 = banker.request_resources('P3', {'CPU': 2, 'Memory': 128, 'Disk': 200})
    print(f"  {'✓' if success3 else '✗'} P3 request: {msg3}")
    
    # Check system state
    state = banker.get_system_state()
    print(f"\nSystem State:")
    print(f"  Available: {state['available']}")
    print(f"  Safe: {state['safe']}")
    if state['safe_sequence']:
        print(f"  Safe Sequence: {' -> '.join(state['safe_sequence'])}")
    
    # Attempt unsafe request
    print(f"\nAttempting unsafe request (should be denied):")
    success4, msg4 = banker.request_resources('P1', {'CPU': 5, 'Memory': 256, 'Disk': 300})
    print(f"  {'✓' if success4 else '✗'} P1 request: {msg4}")
    
    return banker


def demo_wait_for_graph():
    """
    Demonstrate Wait-for Graph cycle detection
    """
    print("\n" + "=" * 70)
    print("DEMO 3: Wait-for Graph - Process Level Deadlock")
    print("=" * 70)
    
    wfg = WaitForGraph()
    
    # Add processes
    for p in ['P1', 'P2', 'P3', 'P4']:
        wfg.add_process(p)
    
    print("\nCreating wait-for relationships:")
    print("  - P1 waits for P2")
    print("  - P2 waits for P3")
    print("  - P3 waits for P1  (creates cycle)")
    print("  - P4 is independent")
    
    # Create circular wait
    wfg.add_wait_edge('P1', 'P2')
    wfg.add_wait_edge('P2', 'P3')
    wfg.add_wait_edge('P3', 'P1')
    
    # Detect cycle
    detector = CycleDetector()
    cycle = detector.find_cycle_in_wfg(wfg)
    
    print(f"\nDeadlock cycle found: {' -> '.join(cycle) if cycle else 'None'}")
    
    # Visualize
    print("\nGenerating WFG visualization...")
    fig = GraphVisualizer.visualize_wfg(wfg, 
                                       title="Wait-for Graph - Deadlock Detected",
                                       highlight_cycle=cycle)
    print("✓ WFG visualization complete")
    
    return wfg, cycle


def demo_deadlock_recovery():
    """
    Demonstrate deadlock detection and recovery
    """
    print("\n" + "=" * 70)
    print("DEMO 4: Deadlock Detection and Recovery")
    print("=" * 70)
    
    # Create detector and recovery engine
    detector = DeadlockDetector()
    recovery = DeadlockRecoveryEngine(detector)
    
    # Setup system
    print("\nSetting up processes and resources:")
    
    for p in ['P1', 'P2', 'P3']:
        detector.rag.add_process(p)
        detector.wfg.add_process(p)
        recovery.register_process(p, priority=float(ord(p[-1])))
    
    for r in ['R1', 'R2', 'R3']:
        detector.rag.add_resource(r)
    
    print("  Processes: P1, P2, P3")
    print("  Resources: R1, R2, R3")
    
    # Create deadlock scenario
    print("\nCreating deadlock scenario...")
    
    detector.rag.add_allocation('R1', 'P1')
    detector.rag.add_request('P1', 'R2')
    
    detector.rag.add_allocation('R2', 'P2')
    detector.rag.add_request('P2', 'R3')
    
    detector.rag.add_allocation('R3', 'P3')
    detector.rag.add_request('P3', 'R1')
    
    print("  P1 holds R1, requests R2")
    print("  P2 holds R2, requests R3")
    print("  P3 holds R3, requests R1")
    
    # Detect deadlock
    deadlock_found, cycle = detector.detect_deadlock()
    print(f"\n✓ Deadlock Detected: {deadlock_found}")
    print(f"  Cycle: {' -> '.join(cycle) if cycle else 'None'}")
    
    # Execute recovery
    print("\nExecuting recovery (ABORT_ONE strategy)...")
    success, victims = recovery.recover(RecoveryStrategy.ABORT_ONE)
    
    if success and victims:
        print(f"✓ Recovery successful!")
        print(f"  Victim process(es): {victims}")
    
    # Verify deadlock resolved
    deadlock_found, cycle = detector.detect_deadlock()
    print(f"\n✓ Deadlock after recovery: {deadlock_found}")
    
    return detector, recovery


def demo_multithreaded_simulation():
    """
    Demonstrate multithreaded simulation with deadlock scenarios
    """
    print("\n" + "=" * 70)
    print("DEMO 5: Multithreaded Simulation with Real-time Detection")
    print("=" * 70)
    
    # Create simulator
    resources = {'CPU': 10, 'Memory': 512, 'Disk': 1000}
    print(f"\nAvailable Resources: {resources}")
    
    sim = MultithreadedSimulator(
        resources=resources,
        detection_enabled=True,
        auto_recovery=True,
        recovery_strategy=RecoveryStrategy.ABORT_ONE
    )
    
    # Add resource types
    for resource in resources:
        sim.add_resource(resource)
    
    # Add processes
    print("\nAdding processes:")
    processes = ['P1', 'P2', 'P3', 'P4']
    for pid in processes:
        sim.add_process(pid, priority=random.randint(1, 5))
        print(f"  ✓ {pid}")
    
    # Simulate resource requests
    print("\nSimulating resource contention...")
    
    def process_thread(sim, pid, resources_needed):
        """Simulate a process requesting resources"""
        for req in resources_needed:
            resource, quantity = req
            if not sim.process_request_resource(pid, resource, quantity):
                # Request failed, might lead to wait
                time.sleep(0.1)
            time.sleep(random.uniform(0.05, 0.2))
    
    # Create threads with different resource request patterns
    threads = []
    
    # P1: CPU -> Memory -> Disk
    t1 = threading.Thread(target=process_thread, args=(
        sim, 'P1', [('CPU', 3), ('Memory', 128), ('Disk', 200)]
    ), daemon=True)
    threads.append(t1)
    
    # P2: Memory -> Disk -> CPU
    t2 = threading.Thread(target=process_thread, args=(
        sim, 'P2', [('Memory', 256), ('Disk', 300), ('CPU', 2)]
    ), daemon=True)
    threads.append(t2)
    
    # P3: Disk -> CPU -> Memory
    t3 = threading.Thread(target=process_thread, args=(
        sim, 'P3', [('Disk', 400), ('CPU', 4), ('Memory', 256)]
    ), daemon=True)
    threads.append(t3)
    
    # P4: Random requests
    t4 = threading.Thread(target=process_thread, args=(
        sim, 'P4', [
            (random.choice(['CPU', 'Memory', 'Disk']), random.randint(1, 5))
            for _ in range(5)
        ]
    ), daemon=True)
    threads.append(t4)
    
    # Start threads
    for t in threads:
        t.start()
    
    # Run simulation
    print("\nRunning simulation for 5 seconds...")
    sim.run(duration=5.0)
    
    # Wait for threads
    for t in threads:
        t.join(timeout=1)
    
    # Get statistics
    stats = sim.get_statistics()
    
    print(f"\nSimulation Statistics:")
    print(f"  Total time: {stats['simulation_time']:.2f}s")
    print(f"  Active processes: {stats['processes_count']}")
    print(f"  Deadlocks detected: {stats['deadlock_count']}")
    print(f"  Deadlocks recovered: {stats['recovery_count']}")
    print(f"  Total events logged: {stats['events_logged']}")
    
    # Show resource allocation
    allocation = stats['resource_allocation']['allocation']
    print(f"\nFinal Resource Allocation:")
    for pid, resources_held in allocation.items():
        print(f"  {pid}: {resources_held}")
    
    # Show events
    deadlock_events = sim.get_events('deadlock_detected')
    recovery_events = sim.get_events('deadlock_recovered')
    
    print(f"\nDeadlock Events:")
    print(f"  Detected: {len(deadlock_events)}")
    print(f"  Recovered: {len(recovery_events)}")
    
    return sim, stats


def demo_comparison_strategies():
    """
    Compare different recovery strategies
    """
    print("\n" + "=" * 70)
    print("DEMO 6: Comparison of Recovery Strategies")
    print("=" * 70)
    
    strategies = [
        RecoveryStrategy.ABORT_ONE,
        RecoveryStrategy.ABORT_ALL,
        RecoveryStrategy.PREEMPT,
        RecoveryStrategy.RESTART
    ]
    
    results = {}
    
    for strategy in strategies:
        print(f"\nTesting {strategy.value.upper()} strategy...")
        
        # Run simulation with specific strategy
        sim = MultithreadedSimulator(
            resources={'CPU': 10, 'Memory': 512, 'Disk': 1000},
            detection_enabled=True,
            auto_recovery=True,
            recovery_strategy=strategy
        )
        
        # Setup
        for resource in ['CPU', 'Memory', 'Disk']:
            sim.add_resource(resource)
        
        for pid in ['P1', 'P2', 'P3']:
            sim.add_process(pid)
        
        # Create a potential deadlock
        sim.process_request_resource('P1', 'CPU', 5)
        sim.process_request_resource('P2', 'Memory', 256)
        sim.process_request_resource('P1', 'Memory', 256)
        sim.process_request_resource('P2', 'CPU', 5)
        
        # Check for deadlock
        deadlock_found, cycle = sim.detector.detect_deadlock()
        
        if deadlock_found:
            success, victims = sim.recovery_engine.recover(strategy)
            deadlock_after = sim.detector.detect_deadlock()[0]
            
            results[strategy] = {
                'deadlock_detected': True,
                'recovery_success': success,
                'victims': len(victims),
                'recovered': not deadlock_after
            }
            
            print(f"  ✓ Deadlock detected and recovered")
            print(f"    Victims: {len(victims)}")
            print(f"    Successful: {success}")
        else:
            results[strategy] = {
                'deadlock_detected': False
            }
            print(f"  - No deadlock scenario created")
    
    # Print summary
    print(f"\n{'Strategy':<20} {'Detected':<15} {'Recovered':<15} {'Victims':<10}")
    print("-" * 60)
    for strategy, result in results.items():
        detected = "✓" if result.get('deadlock_detected') else "✗"
        recovered = "✓" if result.get('recovered') else "✗"
        victims = result.get('victims', '-')
        print(f"{strategy.value:<20} {detected:<15} {recovered:<15} {victims:<10}")
    
    return results


def main():
    """
    Run all demonstrations
    """
    print("\n")
    print("╔" + "=" * 68 + "╗")
    print("║" + " " * 15 + "DEADLOCK DETECTION ENGINE DEMONSTRATION" + " " * 14 + "║")
    print("║" + " " * 20 + "Multithreaded Systems Analysis" + " " * 18 + "║")
    print("╚" + "=" * 68 + "╝")
    
    # Run demonstrations
    demo_basic_deadlock_detection()
    demo_bankers_algorithm()
    demo_wait_for_graph()
    demo_deadlock_recovery()
    demo_multithreaded_simulation()
    demo_comparison_strategies()
    
    print("\n" + "=" * 70)
    print("ALL DEMONSTRATIONS COMPLETED")
    print("=" * 70)
    print("\nKey Features Demonstrated:")
    print("  ✓ Resource Allocation Graph (RAG) cycle detection")
    print("  ✓ Wait-for Graph (WFG) analysis")
    print("  ✓ Banker's Algorithm for deadlock prevention")
    print("  ✓ Real-time deadlock detection")
    print("  ✓ Automated deadlock recovery")
    print("  ✓ Multiple recovery strategies")
    print("  ✓ Multithreaded simulation with contention")
    print("\n")


if __name__ == '__main__':
    # Note: Interactive visualizations require matplotlib GUI backend
    # To see visualizations, uncomment: plt.show()
    
    main()
