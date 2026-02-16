"""
Deadlock Detection Engine for Multithreaded Systems

A comprehensive implementation of deadlock detection and recovery for concurrent systems.

Modules:
    graph: Graph data structures (RAG, WFG)
    cycle_detector: Cycle detection algorithms
    bankers_algorithm: Deadlock prevention using Banker's Algorithm
    detector_recovery: Deadlock detection and recovery engine
    simulator: Multithreaded resource contention simulator
    visualization: Real-time visualization and analysis
    config: System configuration

Example:
    >>> from detector_recovery import DeadlockDetector
    >>> detector = DeadlockDetector()
    >>> detector.rag.add_process('P1')
    >>> detector.rag.add_resource('R1')
    >>> deadlock_found, cycle = detector.detect_deadlock()
"""

__version__ = '1.0.0'
__author__ = 'Operating Systems Research'
__all__ = [
    'ResourceAllocationGraph',
    'WaitForGraph',
    'CycleDetector',
    'BankersAlgorithm',
    'DeadlockDetector',
    'DeadlockRecoveryEngine',
    'MultithreadedSimulator',
    'GraphVisualizer',
    'SystemStateVisualizer',
]

from graph import (
    ResourceAllocationGraph,
    WaitForGraph,
    CycleDetector,
    Node,
    NodeType
)
from bankers_algorithm import BankersAlgorithm, ProcessState
from detector_recovery import (
    DeadlockDetector,
    DeadlockRecoveryEngine,
    RecoveryStrategy,
    DeadlockIncident
)
from simulator import (
    MultithreadedSimulator,
    SimulatedProcess,
    ProcessState as SimProcessState,
    ResourcePool
)
from visualization import (
    GraphVisualizer,
    SystemStateVisualizer,
    TimeSeriesVisualizer
)
from config import get_config, set_config, get_all_config
