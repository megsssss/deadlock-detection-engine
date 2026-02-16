"""
Deadlock Detection and Recovery Engine

Detects deadlocks in multithreaded systems and implements recovery strategies.
"""

from typing import List, Dict, Set, Tuple, Optional
from enum import Enum
from dataclasses import dataclass, field
from datetime import datetime
from graph import ResourceAllocationGraph, WaitForGraph, CycleDetector


class RecoveryStrategy(Enum):
    """Deadlock recovery strategies"""
    ABORT_ALL = "abort_all"           # Abort all processes in deadlock
    ABORT_ONE = "abort_one"           # Abort minimum processes
    PREEMPT = "preempt"               # Preempt resources
    RESTART = "restart"               # Restart deadlocked processes


@dataclass
class DeadlockVictim:
    """Information about a process selected for termination"""
    process_id: str
    priority: float  # Higher priority = more likely to be killed
    reason: str
    resources_held: Dict[str, int] = field(default_factory=dict)


@dataclass
class DeadlockIncident:
    """Record of a detected deadlock"""
    timestamp: datetime
    cycle: List[str]
    involved_processes: Set[str]
    involved_resources: Set[str]
    recovery_strategy: RecoveryStrategy
    victims: List[str]
    resolved: bool = False


class DeadlockDetector:
    """
    Detects deadlocks in the system using multiple strategies:
    1. Wait-for graph cycle detection
    2. Resource allocation graph cycle detection
    3. Timeout-based detection (optional)
    """
    
    def __init__(self, timeout_threshold: float = 5.0):
        """
        Initialize the detector
        
        Args:
            timeout_threshold: Time in seconds before a process is considered stuck
        """
        self.rag = ResourceAllocationGraph()
        self.wfg = WaitForGraph()
        self.cycle_detector = CycleDetector()
        self.timeout_threshold = timeout_threshold
        self.incidents: List[DeadlockIncident] = []
        self.detection_enabled = True
    
    def detect_deadlock(self) -> Tuple[bool, Optional[List[str]]]:
        """
        Detect if a deadlock exists in the system
        
        Returns:
            (deadlock_exists, cycle_path)
        """
        if not self.detection_enabled:
            return False, None
        
        # Try to find cycle in wait-for graph first (faster)
        cycle = self.cycle_detector.find_cycle_in_wfg(self.wfg)
        if cycle:
            return True, cycle
        
        # Fall back to resource allocation graph
        cycles = self.cycle_detector.find_all_cycles(self.rag)
        if cycles:
            return True, cycles[0]
        
        return False, None
    
    def detect_all_deadlocks(self) -> List[List[str]]:
        """
        Detect all deadlock cycles in the system
        
        Returns:
            List of cycles
        """
        if not self.detection_enabled:
            return []
        
        # WFG gives us the most direct deadlocks
        cycles_wfg = []
        for process_id in self.wfg.processes:
            cycle = CycleDetector.find_cycle_in_wfg(self.wfg)
            if cycle and cycle not in cycles_wfg:
                cycles_wfg.append(cycle)
        
        if cycles_wfg:
            return cycles_wfg
        
        # Fall back to RAG
        return self.cycle_detector.find_all_cycles(self.rag)
    
    def record_incident(self, cycle: List[str], strategy: RecoveryStrategy, 
                       victims: List[str]) -> DeadlockIncident:
        """Record a deadlock incident"""
        # Extract processes and resources from cycle
        processes = set()
        resources = set()
        
        for node_id in cycle:
            if node_id in self.rag.processes:
                processes.add(node_id)
            elif node_id in self.rag.resources:
                resources.add(node_id)
        
        incident = DeadlockIncident(
            timestamp=datetime.now(),
            cycle=cycle,
            involved_processes=processes,
            involved_resources=resources,
            recovery_strategy=strategy,
            victims=victims
        )
        
        self.incidents.append(incident)
        return incident
    
    def get_deadlock_status(self) -> Dict:
        """Get current deadlock status"""
        deadlock_exists, cycle = self.detect_deadlock()
        
        return {
            'deadlock_detected': deadlock_exists,
            'cycle': cycle,
            'all_cycles': self.detect_all_deadlocks(),
            'total_incidents': len(self.incidents),
            'recent_incidents': [
                {
                    'timestamp': inc.timestamp.isoformat(),
                    'cycle': inc.cycle,
                    'victims': inc.victims,
                    'strategy': inc.recovery_strategy.value
                }
                for inc in self.incidents[-5:]
            ]
        }


class DeadlockRecoveryEngine:
    """
    Implements various deadlock recovery strategies
    """
    
    def __init__(self, detector: DeadlockDetector):
        """Initialize recovery engine"""
        self.detector = detector
        self.process_states: Dict[str, Dict] = {}  # Store process info for recovery
    
    def register_process(self, process_id: str, priority: float = 1.0, 
                        cpu_time: float = 0.0):
        """Register a process for recovery tracking"""
        self.process_states[process_id] = {
            'priority': priority,
            'cpu_time': cpu_time,
            'resources': {}
        }
    
    def select_victim_abort_one(self, cycle: List[str]) -> Optional[DeadlockVictim]:
        """
        Select minimum number of processes to abort
        
        Heuristics:
        - Lowest priority first
        - Least resources held
        - Least CPU time used
        """
        victims_candidates = []
        
        for process_id in cycle:
            if process_id not in self.detector.rag.processes:
                continue
            
            state = self.process_states.get(process_id, {})
            priority = state.get('priority', 1.0)
            cpu_time = state.get('cpu_time', 0.0)
            resources = state.get('resources', {})
            
            # Calculate victim priority (lower = better candidate)
            victim_priority = (
                -priority +  # Lower actual priority = higher victim priority
                len(resources) +  # Fewer resources held = higher victim priority
                cpu_time / 1000  # Less CPU time = higher victim priority
            )
            
            resource_ids = list(resources.keys())
            victims_candidates.append((process_id, victim_priority, resource_ids))
        
        if not victims_candidates:
            return None
        
        # Sort by victim priority
        victims_candidates.sort(key=lambda x: x[1])
        process_id, _, resources = victims_candidates[0]
        
        return DeadlockVictim(
            process_id=process_id,
            priority=self.process_states.get(process_id, {}).get('priority', 1.0),
            reason="Lowest priority, minimum resources",
            resources_held={r: 1 for r in resources}
        )
    
    def select_victim_abort_all(self, cycle: List[str]) -> List[DeadlockVictim]:
        """Select all processes in the cycle for abortion"""
        victims = []
        
        for process_id in cycle:
            if process_id not in self.detector.rag.processes:
                continue
            
            state = self.process_states.get(process_id, {})
            victim = DeadlockVictim(
                process_id=process_id,
                priority=state.get('priority', 1.0),
                reason="Part of deadlock cycle",
                resources_held=state.get('resources', {})
            )
            victims.append(victim)
        
        return victims
    
    def recover_abort_victims(self, victims: List[DeadlockVictim]) -> bool:
        """
        Abort selected processes and release their resources
        
        Args:
            victims: List of processes to terminate
        
        Returns:
            True if recovery successful
        """
        success = True
        
        for victim in victims:
            # Remove process from graphs
            if victim.process_id in self.detector.rag.processes:
                del self.detector.rag.processes[victim.process_id]
            
            if victim.process_id in self.detector.wfg.processes:
                del self.detector.wfg.processes[victim.process_id]
            
            # Remove all edges involving this process
            self.detector.rag.request_edges = [
                e for e in self.detector.rag.request_edges
                if e.from_node.id != victim.process_id and e.to_node.id != victim.process_id
            ]
            self.detector.rag.allocation_edges = [
                e for e in self.detector.rag.allocation_edges
                if e.from_node.id != victim.process_id and e.to_node.id != victim.process_id
            ]
            
            self.detector.wfg.edges = [
                e for e in self.detector.wfg.edges
                if e.from_node.id != victim.process_id and e.to_node.id != victim.process_id
            ]
            
            if victim.process_id in self.process_states:
                del self.process_states[victim.process_id]
        
        return success
    
    def recover_preempt(self, cycle: List[str], preempt_count: int = 1) -> bool:
        """
        Preempt resources from processes in the cycle
        
        Args:
            cycle: Deadlock cycle
            preempt_count: Number of resources to preempt
        
        Returns:
            True if preemption successful
        """
        preempted = 0
        
        for process_id in cycle:
            if preempted >= preempt_count:
                break
            
            state = self.process_states.get(process_id, {})
            resources = state.get('resources', {})
            
            # Preempt one resource from this process
            if resources:
                first_resource = next(iter(resources))
                del resources[first_resource]
                preempted += 1
        
        return preempted > 0
    
    def recover_restart(self, cycle: List[str]) -> bool:
        """
        Restart processes in the cycle
        
        Args:
            cycle: Deadlock cycle
        
        Returns:
            True if restart successful
        """
        for process_id in cycle:
            # Reset process state
            if process_id in self.process_states:
                self.process_states[process_id]['resources'] = {}
                self.process_states[process_id]['cpu_time'] = 0.0
        
        # Clear edges in graphs
        self.detector.rag.request_edges = [
            e for e in self.detector.rag.request_edges
            if e.from_node.id not in cycle and e.to_node.id not in cycle
        ]
        self.detector.rag.allocation_edges = [
            e for e in self.detector.rag.allocation_edges
            if e.from_node.id not in cycle and e.to_node.id not in cycle
        ]
        
        return True
    
    def recover(self, strategy: RecoveryStrategy = RecoveryStrategy.ABORT_ONE) -> Tuple[bool, List[str]]:
        """
        Execute deadlock recovery
        
        Args:
            strategy: Recovery strategy to use
        
        Returns:
            (success, victims)
        """
        deadlock_found, cycle = self.detector.detect_deadlock()
        
        if not deadlock_found or not cycle:
            return False, []
        
        victims = []
        success = False
        
        if strategy == RecoveryStrategy.ABORT_ALL:
            victim_list = self.select_victim_abort_all(cycle)
            victims = [v.process_id for v in victim_list]
            success = self.recover_abort_victims(victim_list)
        
        elif strategy == RecoveryStrategy.ABORT_ONE:
            victim = self.select_victim_abort_one(cycle)
            if victim:
                victims = [victim.process_id]
                success = self.recover_abort_victims([victim])
        
        elif strategy == RecoveryStrategy.PREEMPT:
            success = self.recover_preempt(cycle, preempt_count=len(cycle))
        
        elif strategy == RecoveryStrategy.RESTART:
            success = self.recover_restart(cycle)
        
        if success:
            self.detector.record_incident(cycle, strategy, victims)
        
        return success, victims
