"""
Banker's Algorithm Implementation

A resource allocation algorithm that prevents deadlocks by ensuring
the system only enters safe states.
"""

from typing import List, Dict, Tuple
from dataclasses import dataclass, field
from copy import deepcopy


@dataclass
class ProcessState:
    """Represents the resource allocation state of a process"""
    process_id: str
    allocated: Dict[str, int] = field(default_factory=dict)
    needed: Dict[str, int] = field(default_factory=dict)
    
    def __repr__(self):
        return f"Process({self.process_id}, alloc={self.allocated}, need={self.needed})"


class BankersAlgorithm:
    """
    Banker's Algorithm for Deadlock Prevention
    
    Ensures the system never enters an unsafe state where deadlock is possible.
    """
    
    def __init__(self, resources: Dict[str, int]):
        """
        Initialize the algorithm
        
        Args:
            resources: Dictionary of available resources and their counts
                      e.g., {'CPU': 10, 'Memory': 512, 'Disk': 1000}
        """
        self.available = deepcopy(resources)
        self.total = deepcopy(resources)
        self.processes: Dict[str, ProcessState] = {}
        self.history: List[str] = []
    
    def add_process(self, process_id: str, max_demand: Dict[str, int]) -> bool:
        """
        Add a new process to the system
        
        Args:
            process_id: Unique identifier for the process
            max_demand: Maximum demand for each resource
        
        Returns:
            True if process can be added, False otherwise
        """
        # Check if max demand exceeds total resources
        for resource, demand in max_demand.items():
            if demand > self.total.get(resource, 0):
                return False
        
        allocated = {res: 0 for res in self.total}
        needed = deepcopy(max_demand)
        
        self.processes[process_id] = ProcessState(
            process_id=process_id,
            allocated=allocated,
            needed=needed
        )
        return True
    
    def request_resources(self, process_id: str, request: Dict[str, int]) -> Tuple[bool, str]:
        """
        Handle a resource request using the safety algorithm
        
        Args:
            process_id: ID of the requesting process
            request: Requested resources
        
        Returns:
            (approved, message)
        """
        if process_id not in self.processes:
            return False, f"Process {process_id} not found"
        
        process = self.processes[process_id]
        
        # Check if request exceeds needed
        for resource, amount in request.items():
            if amount > process.needed.get(resource, 0):
                return False, f"Request exceeds maximum need for {resource}"
        
        # Check if request exceeds available
        for resource, amount in request.items():
            if amount > self.available.get(resource, 0):
                return False, f"Not enough {resource} available"
        
        # Tentatively allocate resources
        old_available = deepcopy(self.available)
        old_allocated = deepcopy(process.allocated)
        old_needed = deepcopy(process.needed)
        
        for resource, amount in request.items():
            self.available[resource] -= amount
            process.allocated[resource] = process.allocated.get(resource, 0) + amount
            process.needed[resource] -= amount
        
        # Check if system remains in safe state
        if self._is_safe_state():
            self.history.append(
                f"Process {process_id} allocated: {request}"
            )
            return True, f"Request granted for {process_id}"
        else:
            # Rollback
            self.available = old_available
            process.allocated = old_allocated
            process.needed = old_needed
            return False, f"Request would create unsafe state"
    
    def release_resources(self, process_id: str) -> Tuple[bool, str]:
        """
        Release all resources held by a process
        
        Args:
            process_id: ID of the process
        
        Returns:
            (success, message)
        """
        if process_id not in self.processes:
            return False, f"Process {process_id} not found"
        
        process = self.processes[process_id]
        
        for resource, amount in process.allocated.items():
            self.available[resource] += amount
        
        self.history.append(f"Process {process_id} released resources")
        del self.processes[process_id]
        
        return True, f"Resources released for {process_id}"
    
    def _is_safe_state(self) -> bool:
        """
        Check if the current state is safe using the safety algorithm
        
        Returns:
            True if safe, False otherwise
        """
        work = deepcopy(self.available)
        finish = {pid: False for pid in self.processes}
        safe_sequence = []
        
        while len(safe_sequence) < len(self.processes):
            found = False
            
            for process_id in self.processes:
                if finish[process_id]:
                    continue
                
                process = self.processes[process_id]
                
                # Check if this process can complete with current work
                can_complete = True
                for resource, needed in process.needed.items():
                    if needed > work.get(resource, 0):
                        can_complete = False
                        break
                
                if can_complete:
                    # Simulate process completion
                    for resource, amount in process.allocated.items():
                        work[resource] += amount
                    
                    finish[process_id] = True
                    safe_sequence.append(process_id)
                    found = True
                    break
            
            if not found:
                # No process can complete, system is in deadlock
                return False
        
        # All processes can complete
        return True
    
    def get_safe_sequence(self) -> List[str]:
        """Get a safe execution sequence if it exists"""
        if not self._is_safe_state():
            return []
        
        work = deepcopy(self.available)
        finish = {pid: False for pid in self.processes}
        safe_sequence = []
        
        while len(safe_sequence) < len(self.processes):
            for process_id in self.processes:
                if finish[process_id]:
                    continue
                
                process = self.processes[process_id]
                
                can_complete = True
                for resource, needed in process.needed.items():
                    if needed > work.get(resource, 0):
                        can_complete = False
                        break
                
                if can_complete:
                    for resource, amount in process.allocated.items():
                        work[resource] += amount
                    
                    finish[process_id] = True
                    safe_sequence.append(process_id)
                    break
        
        return safe_sequence
    
    def get_system_state(self) -> Dict:
        """Get the current system state"""
        return {
            'available': deepcopy(self.available),
            'total': deepcopy(self.total),
            'processes': {
                pid: {
                    'allocated': proc.allocated,
                    'needed': proc.needed
                }
                for pid, proc in self.processes.items()
            },
            'safe': self._is_safe_state(),
            'safe_sequence': self.get_safe_sequence() if self._is_safe_state() else []
        }
    
    def __repr__(self):
        state = self.get_system_state()
        return f"BankersAlgorithm(available={state['available']}, safe={state['safe']})"
