"""
Multithreaded Resource Contention Simulator

Simulates multiple threads competing for shared resources and
detects/recovers from deadlock situations.
"""

import threading
import time
import random
from typing import Dict, List, Set, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum
from queue import Queue

from graph import ResourceAllocationGraph, WaitForGraph
from detector_recovery import DeadlockDetector, DeadlockRecoveryEngine, RecoveryStrategy


class ProcessState(Enum):
    """States a process can be in"""
    READY = "ready"
    RUNNING = "running"
    WAITING = "waiting"
    BLOCKED = "blocked"
    COMPLETED = "completed"
    TERMINATED = "terminated"


@dataclass
class ResourceRequest:
    """Represents a resource request from a process"""
    process_id: str
    resource_id: str
    quantity: int
    timestamp: float


@dataclass
class SimulationEvent:
    """Represents an event in the simulation"""
    timestamp: float
    event_type: str  # 'request', 'allocate', 'release', 'deadlock_detected', etc.
    process_id: Optional[str] = None
    resource_id: Optional[str] = None
    details: Dict = field(default_factory=dict)


class ResourcePool:
    """Manages shared resources"""
    
    def __init__(self, resources: Dict[str, int]):
        """
        Initialize resource pool
        
        Args:
            resources: Dictionary of resource_id -> quantity
        """
        self.resources = resources.copy()
        self.available = resources.copy()
        self.lock = threading.RLock()
        self.allocation: Dict[str, Dict[str, int]] = {}  # process_id -> {resource_id -> qty}
    
    def allocate(self, process_id: str, resource_id: str, quantity: int) -> bool:
        """Try to allocate resources"""
        with self.lock:
            if self.available.get(resource_id, 0) >= quantity:
                self.available[resource_id] -= quantity
                
                if process_id not in self.allocation:
                    self.allocation[process_id] = {}
                self.allocation[process_id][resource_id] = \
                    self.allocation[process_id].get(resource_id, 0) + quantity
                
                return True
            return False
    
    def release(self, process_id: str, resource_id: Optional[str] = None) -> bool:
        """Release resources held by a process"""
        with self.lock:
            if process_id not in self.allocation:
                return False
            
            if resource_id:
                # Release specific resource
                if resource_id in self.allocation[process_id]:
                    qty = self.allocation[process_id][resource_id]
                    self.available[resource_id] = self.available.get(resource_id, 0) + qty
                    del self.allocation[process_id][resource_id]
                    return True
            else:
                # Release all resources
                for res_id, qty in self.allocation[process_id].items():
                    self.available[res_id] = self.available.get(res_id, 0) + qty
                del self.allocation[process_id]
                return True
            
            return False
    
    def get_state(self) -> Dict:
        """Get current resource state"""
        with self.lock:
            return {
                'total': self.resources.copy(),
                'available': self.available.copy(),
                'allocation': {k: v.copy() for k, v in self.allocation.items()}
            }


@dataclass
class SimulatedProcess:
    """Represents a simulated process"""
    process_id: str
    priority: int = 1
    state: ProcessState = ProcessState.READY
    held_resources: Dict[str, int] = field(default_factory=dict)
    requested_resources: Dict[str, int] = field(default_factory=dict)
    cpu_time: float = 0.0
    wait_time: float = 0.0
    completion_time: Optional[float] = None
    thread: Optional[threading.Thread] = None


class MultithreadedSimulator:
    """
    Simulates a multithreaded system with resource contention
    """
    
    def __init__(self, resources: Dict[str, int], 
                 detection_enabled: bool = True,
                 auto_recovery: bool = True,
                 recovery_strategy: RecoveryStrategy = RecoveryStrategy.ABORT_ONE):
        """
        Initialize simulator
        
        Args:
            resources: Available resources
            detection_enabled: Enable deadlock detection
            auto_recovery: Enable automatic recovery
            recovery_strategy: Strategy to use for recovery
        """
        self.resources = ResourcePool(resources)
        self.processes: Dict[str, SimulatedProcess] = {}
        self.running = False
        self.start_time = 0.0
        self.current_time = 0.0
        
        # Deadlock detection and recovery
        self.detector = DeadlockDetector()
        self.recovery_engine = DeadlockRecoveryEngine(self.detector)
        self.detection_enabled = detection_enabled
        self.auto_recovery = auto_recovery
        self.recovery_strategy = recovery_strategy
        
        # Simulation control
        self.lock = threading.RLock()
        self.event_queue: Queue[SimulationEvent] = Queue()
        self.events: List[SimulationEvent] = []
        self.check_interval = 0.1  # Check for deadlock every 100ms
        self.last_detection_time = 0.0
        
        # Statistics
        self.deadlock_count = 0
        self.recovery_count = 0
        self.process_completions = 0
    
    def add_process(self, process_id: str, priority: int = 1):
        """Add a process to the simulation"""
        with self.lock:
            process = SimulatedProcess(process_id=process_id, priority=priority)
            self.processes[process_id] = process
            self.detector.wfg.add_process(process_id)
            self.detector.rag.add_process(process_id)
            self.recovery_engine.register_process(process_id, priority=priority / 10)
            return process
    
    def add_resource(self, resource_id: str):
        """Add a resource type to the system"""
        self.detector.rag.add_resource(resource_id)
    
    def process_request_resource(self, process_id: str, resource_id: str, 
                                quantity: int) -> bool:
        """Process a resource request"""
        with self.lock:
            if self.resources.allocate(process_id, resource_id, quantity):
                # Allocation successful
                self.detector.rag.add_request(process_id, resource_id, quantity)
                self.detector.rag.remove_request(process_id, resource_id)
                self.detector.rag.add_allocation(resource_id, process_id, quantity)
                
                self._log_event(SimulationEvent(
                    timestamp=self.current_time,
                    event_type='allocate',
                    process_id=process_id,
                    resource_id=resource_id,
                    details={'quantity': quantity}
                ))
                
                return True
            else:
                # Allocation failed, add request to graph
                self.detector.rag.add_request(process_id, resource_id, quantity)
                self.detector.wfg.add_process(process_id)
                
                self._log_event(SimulationEvent(
                    timestamp=self.current_time,
                    event_type='request',
                    process_id=process_id,
                    resource_id=resource_id,
                    details={'quantity': quantity}
                ))
                
                return False
    
    def process_release_resource(self, process_id: str, resource_id: Optional[str] = None) -> bool:
        """Process a resource release"""
        with self.lock:
            if self.resources.release(process_id, resource_id):
                # Update graphs
                if resource_id:
                    self.detector.rag.remove_allocation(resource_id, process_id)
                    self.detector.rag.remove_request(process_id, resource_id)
                else:
                    # Remove all allocations for this process
                    for res_id in list(self.detector.rag.resources.keys()):
                        self.detector.rag.remove_allocation(res_id, process_id)
                        self.detector.rag.remove_request(process_id, res_id)
                
                self._log_event(SimulationEvent(
                    timestamp=self.current_time,
                    event_type='release',
                    process_id=process_id,
                    resource_id=resource_id
                ))
                
                return True
            
            return False
    
    def check_deadlock(self) -> Tuple[bool, List[str]]:
        """Check for deadlock and execute recovery if needed"""
        if not self.detection_enabled:
            return False, []
        
        deadlock_found, cycle = self.detector.detect_deadlock()
        
        if deadlock_found:
            self.deadlock_count += 1
            self._log_event(SimulationEvent(
                timestamp=self.current_time,
                event_type='deadlock_detected',
                details={'cycle': cycle}
            ))
            
            if self.auto_recovery:
                success, victims = self.recovery_engine.recover(self.recovery_strategy)
                if success:
                    self.recovery_count += 1
                    self._log_event(SimulationEvent(
                        timestamp=self.current_time,
                        event_type='deadlock_recovered',
                        details={'strategy': self.recovery_strategy.value, 'victims': victims}
                    ))
            
            return True, cycle
        
        return False, []
    
    def remove_process(self, process_id: str):
        """Remove a process from the system"""
        with self.lock:
            if process_id in self.processes:
                # Release all resources
                self.process_release_resource(process_id)
                
                # Remove from graphs
                if process_id in self.detector.rag.processes:
                    del self.detector.rag.processes[process_id]
                if process_id in self.detector.wfg.processes:
                    del self.detector.wfg.processes[process_id]
                
                # Remove process
                del self.processes[process_id]
                
                return True
            
            return False
    
    def _log_event(self, event: SimulationEvent):
        """Log a simulation event"""
        self.event_queue.put(event)
        self.events.append(event)
    
    def run(self, duration: float = 10.0):
        """
        Run the simulation
        
        Args:
            duration: Simulation duration in seconds
        """
        self.running = True
        self.start_time = time.time()
        self.current_time = 0.0
        
        # Start detection/recovery thread
        detection_thread = threading.Thread(
            target=self._detection_loop,
            daemon=True
        )
        detection_thread.start()
        
        try:
            while self.running and (time.time() - self.start_time) < duration:
                time.sleep(0.01)
                self.current_time = time.time() - self.start_time
        finally:
            self.running = False
            detection_thread.join(timeout=1)
    
    def _detection_loop(self):
        """Background thread for deadlock detection"""
        while self.running:
            current = time.time() - self.start_time
            
            if current - self.last_detection_time >= self.check_interval:
                self.check_deadlock()
                self.last_detection_time = current
            
            time.sleep(0.05)
    
    def get_statistics(self) -> Dict:
        """Get simulation statistics"""
        with self.lock:
            resource_state = self.resources.get_state()
            
            return {
                'simulation_time': self.current_time,
                'processes_count': len(self.processes),
                'deadlock_count': self.deadlock_count,
                'recovery_count': self.recovery_count,
                'resource_allocation': resource_state,
                'detections': self.detector.get_deadlock_status(),
                'events_logged': len(self.events)
            }
    
    def get_events(self, event_type: Optional[str] = None) -> List[SimulationEvent]:
        """Get logged events"""
        if event_type:
            return [e for e in self.events if e.event_type == event_type]
        return self.events.copy()
    
    def __repr__(self):
        stats = self.get_statistics()
        return f"MultithreadedSimulator(processes={stats['processes_count']}, deadlocks={stats['deadlock_count']})"
