#!/usr/bin/env python3
"""
Quick Start Guide - Deadlock Detection Engine

Run this file to get started quickly with the system
"""

import sys
from pathlib import Path

print("""
╔════════════════════════════════════════════════════════════════╗
║         Deadlock Detection Engine - QUICK START GUIDE          ║
╚════════════════════════════════════════════════════════════════╝

This guide will help you get started with the system in minutes.

STEP 1: Installation
─────────────────────────────────────────────────────────────────
Requirements:
  • Python 3.7+ (tested with 3.14.3)
  • matplotlib, networkx, numpy

Installation:
  pip install -r requirements.txt

STEP 2: Running Examples
─────────────────────────────────────────────────────────────────
Run the main demonstrations:

  python demo.py                  # Core functionality
  python advanced_examples.py     # Advanced scenarios
  python tests.py                 # Unit tests

STEP 3: Quick Examples
─────────────────────────────────────────────────────────────────

Example 1: Detect a Simple Deadlock
""")

print("""
from graph import ResourceAllocationGraph, CycleDetector

# Create a resource allocation graph
rag = ResourceAllocationGraph()

# Add processes and resources
p1 = rag.add_process('P1')
p2 = rag.add_process('P2')
r1 = rag.add_resource('R1')
r2 = rag.add_resource('R2')

# Create deadlock: P1 holds R1, wants R2
#                 P2 holds R2, wants R1
rag.add_allocation('R1', 'P1')
rag.add_request('P1', 'R2')
rag.add_allocation('R2', 'P2')
rag.add_request('P2', 'R1')

# Detect the cycle
detector = CycleDetector()
cycles = detector.find_all_cycles(rag)

if cycles:
    print(f"Deadlock detected: {cycles[0]}")
else:
    print("No deadlock")
""")

print("""
Example 2: Use Banker's Algorithm
─────────────────────────────────────────────────────────────────
from bankers_algorithm import BankersAlgorithm

# Create system with resources
banker = BankersAlgorithm({'CPU': 10, 'Memory': 512, 'Disk': 1000})

# Add process with maximum demand
banker.add_process('P1', {'CPU': 5, 'Memory': 256, 'Disk': 500})

# Request resources (safely checked)
success, msg = banker.request_resources('P1', {'CPU': 3, 'Memory': 128, 'Disk': 200})

if success:
    print("Resources allocated safely")
    state = banker.get_system_state()
    print(f"System still safe: {state['safe']}")
""")

print("""
Example 3: Auto-Detect and Recover
─────────────────────────────────────────────────────────────────
from detector_recovery import DeadlockDetector, DeadlockRecoveryEngine, RecoveryStrategy

detector = DeadlockDetector()
recovery = DeadlockRecoveryEngine(detector)

# ... setup processes and resources ...

# Automatically detect and recover
deadlock_found, cycle = detector.detect_deadlock()

if deadlock_found:
    success, victims = recovery.recover(RecoveryStrategy.ABORT_ONE)
    if success:
        print(f"Recovery successful! Terminated: {victims}")
""")

print("""
STEP 4: Available Modules
─────────────────────────────────────────────────────────────────

graph.py
  • ResourceAllocationGraph: Model resource allocation
  • WaitForGraph: Track process dependencies
  • CycleDetector: Find circular dependencies

bankers_algorithm.py
  • BankersAlgorithm: Deadlock prevention
  • Safety checking and resource allocation

detector_recovery.py
  • DeadlockDetector: Real-time detection
  • DeadlockRecoveryEngine: Automated recovery
  • Multiple recovery strategies

simulator.py
  • MultithreadedSimulator: Simulate concurrent systems
  • ResourcePool: Thread-safe resource management
  • Event tracking and statistics

visualization.py
  • GraphVisualizer: Display RAG and WFG
  • SystemStateVisualizer: Resource allocation charts
  • TimeSeriesVisualizer: Metrics over time

STEP 5: Configuration
─────────────────────────────────────────────────────────────────

Customize system behavior in config.py:

from config import get_config, set_config

# Get a configuration value
interval = get_config('detection.check_interval')

# Set a configuration value
set_config('recovery.default_strategy', 'abort_one')

STEP 6: More Information
─────────────────────────────────────────────────────────────────

Full Documentation:     See README.md
API Reference:          See README.md API section
Advanced Examples:      Run advanced_examples.py
Architecture:           See README.md Architecture section
Performance Analysis:   See README.md Performance section

STEP 7: Common Tasks
─────────────────────────────────────────────────────────────────

Task: Detect if deadlock exists
Solution: Use detector.detect_deadlock()

Task: Prevent deadlock preemptively
Solution: Use Banker's Algorithm

Task: Simulate real multithreaded system
Solution: Use MultithreadedSimulator

Task: Visualize system state
Solution: Use GraphVisualizer or SystemStateVisualizer

Task: Track system metrics
Solution: Use simulator.get_statistics()

STEP 8: Recovery Strategies
─────────────────────────────────────────────────────────────────

ABORT_ONE:   Terminate 1 process (minimum disruption)
ABORT_ALL:   Terminate all involved processes
PREEMPT:     Forcibly reclaim resources
RESTART:     Restart deadlocked processes

Choose based on:
  • Application requirements
  • Cost of process termination
  • Tolerance for system disruption
  • Recovery time constraints

STEP 9: Testing Your Implementation
─────────────────────────────────────────────────────────────────

Run unit tests:
  python tests.py

Test categories:
  • Graph structures
  • Cycle detection
  • Banker's Algorithm
  • Deadlock detection
  • Recovery mechanisms
  • Simulator functionality
  • Integration tests

STEP 10: Performance Tips
─────────────────────────────────────────────────────────────────

Optimize for large systems:
  • Use WFG instead of RAG for faster detection
  • Increase detection interval for less overhead
  • Implement caching for repeated queries
  • Monitor memory usage with large numbers of processes

Optimize for accuracy:
  • Decrease detection interval
  • Use comprehensive RAG analysis
  • Enable all detection methods

TROUBLESHOOTING
─────────────────────────────────────────────────────────────────

Issue: "No module named 'graph'"
Solution: Ensure you're in the deadlock directory
          python -m demo

Issue: Slow detection
Solution: • Increase check_interval in config
          • Use WFG instead of RAG when possible
          • Scale back number of resources/processes

Issue: High memory usage
Solution: • Reduce number of processes
          • Clear event history periodically
          • Decrease max_history size

Issue: Matplotlib visualization not showing
Solution: • Run in interactive environment with GUI
          • Add plt.show() after visualization calls
          • Use notebook environment

NEXT STEPS
─────────────────────────────────────────────────────────────────

1. Run demo.py to see it in action
2. Study the code in graph.py to understand data structures
3. Examine detector_recovery.py for detection logic
4. Review tests.py for usage examples
5. Create custom scenarios for your use case
6. Extend modules for specialized needs

QUICK REFERENCE
─────────────────────────────────────────────────────────────────

Import main components:
  from deadlock import (
      ResourceAllocationGraph,
      WaitForGraph,
      CycleDetector,
      BankersAlgorithm,
      DeadlockDetector,
      DeadlockRecoveryEngine,
      MultithreadedSimulator
  )

Create detector:
  detector = DeadlockDetector()

Add processes and resources:
  detector.rag.add_process('P1')
  detector.rag.add_resource('R1')

Detect deadlock:
  deadlock_found, cycle = detector.detect_deadlock()

Get statistics:
  status = detector.get_deadlock_status()

CREATE YOUR FIRST SCENARIO
─────────────────────────────────────────────────────────────────

""")

# Run a simple example automatically
if __name__ == '__main__':
    print("Running simple example automatically...")
    print()
    
    try:
        from graph import ResourceAllocationGraph, CycleDetector
        
        # Create graph
        rag = ResourceAllocationGraph()
        
        # Simple 2-process deadlock
        rag.add_process('P1')
        rag.add_process('P2')
        rag.add_resource('R1')
        rag.add_resource('R2')
        
        rag.add_allocation('R1', 'P1')
        rag.add_request('P1', 'R2')
        rag.add_allocation('R2', 'P2')
        rag.add_request('P2', 'R1')
        
        # Detect
        detector = CycleDetector()
        cycles = detector.find_all_cycles(rag)
        
        if cycles:
            print("✓ SUCCESS: Deadlock detected!")
            print(f"  Cycle: {' -> '.join(cycles[0])}")
        else:
            print("✗ FAILED: No deadlock detected")
            
    except ImportError as e:
        print(f"✗ Import error: {e}")
        print("  Make sure you're in the deadlock directory")
    except Exception as e:
        print(f"✗ Error: {e}")
    
    print()
    print("For more information, run: python demo.py")
