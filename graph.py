"""
Graph Data Structures for Deadlock Detection

Implements:
- Resource Allocation Graph (RAG)
- Wait-for Graph (WFG)
- Graph cycle detection
"""

from typing import Dict, Set, List, Tuple
from dataclasses import dataclass, field
from enum import Enum


class NodeType(Enum):
    """Types of nodes in the resource allocation graph"""
    PROCESS = "process"
    RESOURCE = "resource"


@dataclass
class Node:
    """Represents a node in the graph"""
    id: str
    node_type: NodeType
    
    def __hash__(self):
        return hash(self.id)
    
    def __eq__(self, other):
        if isinstance(other, Node):
            return self.id == other.id and self.node_type == other.node_type
        return False


@dataclass
class Edge:
    """Represents an edge in the graph"""
    from_node: Node
    to_node: Node
    weight: int = 1  # Number of resources
    
    def __repr__(self):
        return f"Edge({self.from_node.id} -> {self.to_node.id})"


class ResourceAllocationGraph:
    """
    Resource Allocation Graph (RAG)
    
    Represents the resource allocation and request relationships in a system.
    Used to detect deadlocks by finding cycles.
    """
    
    def __init__(self):
        self.processes: Dict[str, Node] = {}
        self.resources: Dict[str, Node] = {}
        self.allocation_edges: List[Edge] = []  # Resource -> Process (allocated)
        self.request_edges: List[Edge] = []     # Process -> Resource (requested)
    
    def add_process(self, process_id: str) -> Node:
        """Add a process node to the graph"""
        node = Node(process_id, NodeType.PROCESS)
        self.processes[process_id] = node
        return node
    
    def add_resource(self, resource_id: str) -> Node:
        """Add a resource node to the graph"""
        node = Node(resource_id, NodeType.RESOURCE)
        self.resources[resource_id] = node
        return node
    
    def add_allocation(self, resource_id: str, process_id: str, count: int = 1) -> Edge:
        """Add an allocation edge: Resource -> Process"""
        resource = self.resources.get(resource_id)
        process = self.processes.get(process_id)
        
        if not resource or not process:
            raise ValueError(f"Resource or Process not found")
        
        edge = Edge(resource, process, count)
        self.allocation_edges.append(edge)
        return edge
    
    def add_request(self, process_id: str, resource_id: str, count: int = 1) -> Edge:
        """Add a request edge: Process -> Resource"""
        process = self.processes.get(process_id)
        resource = self.resources.get(resource_id)
        
        if not process or not resource:
            raise ValueError(f"Process or Resource not found")
        
        edge = Edge(process, resource, count)
        self.request_edges.append(edge)
        return edge
    
    def remove_request(self, process_id: str, resource_id: str) -> bool:
        """Remove a request edge"""
        process = self.processes.get(process_id)
        resource = self.resources.get(resource_id)
        
        if not process or not resource:
            return False
        
        initial_length = len(self.request_edges)
        self.request_edges = [
            e for e in self.request_edges 
            if not (e.from_node == process and e.to_node == resource)
        ]
        return len(self.request_edges) < initial_length
    
    def remove_allocation(self, resource_id: str, process_id: str) -> bool:
        """Remove an allocation edge"""
        resource = self.resources.get(resource_id)
        process = self.processes.get(process_id)
        
        if not resource or not process:
            return False
        
        initial_length = len(self.allocation_edges)
        self.allocation_edges = [
            e for e in self.allocation_edges 
            if not (e.from_node == resource and e.to_node == process)
        ]
        return len(self.allocation_edges) < initial_length
    
    def get_adjacent_nodes(self, node: Node) -> Set[Node]:
        """Get nodes directly connected to the given node"""
        adjacent = set()
        
        # Out-edges
        for edge in self.allocation_edges + self.request_edges:
            if edge.from_node == node:
                adjacent.add(edge.to_node)
        
        # In-edges
        for edge in self.allocation_edges + self.request_edges:
            if edge.to_node == node:
                adjacent.add(edge.from_node)
        
        return adjacent
    
    def to_dict(self) -> dict:
        """Convert graph to dictionary representation"""
        return {
            'processes': list(self.processes.keys()),
            'resources': list(self.resources.keys()),
            'allocations': [(e.from_node.id, e.to_node.id, e.weight) for e in self.allocation_edges],
            'requests': [(e.from_node.id, e.to_node.id, e.weight) for e in self.request_edges]
        }


class WaitForGraph:
    """
    Wait-for Graph (WFG)
    
    A simplified version of RAG that only contains process nodes.
    Shows which processes are waiting for which other processes.
    """
    
    def __init__(self):
        self.processes: Dict[str, Node] = {}
        self.edges: List[Edge] = []
    
    def add_process(self, process_id: str) -> Node:
        """Add a process node"""
        node = Node(process_id, NodeType.PROCESS)
        self.processes[process_id] = node
        return node
    
    def add_wait_edge(self, waiting_pid: str, holding_pid: str) -> Edge:
        """Add an edge: waiting_process -> holding_process"""
        waiting = self.processes.get(waiting_pid)
        holding = self.processes.get(holding_pid)
        
        if not waiting or not holding:
            raise ValueError(f"Process not found")
        
        # Avoid duplicate edges
        for edge in self.edges:
            if edge.from_node == waiting and edge.to_node == holding:
                return edge
        
        edge = Edge(waiting, holding)
        self.edges.append(edge)
        return edge
    
    def remove_wait_edge(self, waiting_pid: str, holding_pid: str) -> bool:
        """Remove a wait edge"""
        waiting = self.processes.get(waiting_pid)
        holding = self.processes.get(holding_pid)
        
        if not waiting or not holding:
            return False
        
        initial_length = len(self.edges)
        self.edges = [
            e for e in self.edges 
            if not (e.from_node == waiting and e.to_node == holding)
        ]
        return len(self.edges) < initial_length
    
    def get_outgoing_edges(self, process_id: str) -> List[Edge]:
        """Get all outgoing edges from a process"""
        process = self.processes.get(process_id)
        if not process:
            return []
        return [e for e in self.edges if e.from_node == process]
    
    def get_incoming_edges(self, process_id: str) -> List[Edge]:
        """Get all incoming edges to a process"""
        process = self.processes.get(process_id)
        if not process:
            return []
        return [e for e in self.edges if e.to_node == process]
    
    def to_dict(self) -> dict:
        """Convert graph to dictionary representation"""
        return {
            'processes': list(self.processes.keys()),
            'edges': [(e.from_node.id, e.to_node.id) for e in self.edges]
        }


class CycleDetector:
    """
    Detects cycles in directed graphs using DFS
    """
    
    @staticmethod
    def find_all_cycles(graph: 'ResourceAllocationGraph') -> List[List[str]]:
        """Find all cycles in the resource allocation graph"""
        cycles = []
        visited = set()
        rec_stack = set()
        parent = {}
        path = []
        
        all_nodes = list(graph.processes.values()) + list(graph.resources.values())
        
        def dfs(node, current_path):
            visited.add(node)
            rec_stack.add(node)
            current_path.append(node)
            
            for edge in graph.allocation_edges + graph.request_edges:
                if edge.from_node == node:
                    neighbor = edge.to_node
                    
                    if neighbor not in visited:
                        dfs(neighbor, current_path[:])
                    elif neighbor in rec_stack:
                        # Found a cycle
                        cycle_start_idx = current_path.index(neighbor)
                        cycle = [n.id for n in current_path[cycle_start_idx:]] + [neighbor.id]
                        if cycle not in cycles:
                            cycles.append(cycle)
            
            rec_stack.discard(node)
        
        for node in all_nodes:
            if node not in visited:
                dfs(node, [])
        
        return cycles
    
    @staticmethod
    def find_cycle_in_wfg(wfg: WaitForGraph) -> List[str]:
        """Find a cycle in the wait-for graph"""
        visited = set()
        rec_stack = set()
        
        def dfs(process_id, path):
            process = wfg.processes[process_id]
            visited.add(process)
            rec_stack.add(process)
            path.append(process_id)
            
            for edge in wfg.edges:
                if edge.from_node == process:
                    neighbor = edge.to_node
                    
                    if neighbor not in visited:
                        result = dfs(neighbor.id, path[:])
                        if result:
                            return result
                    elif neighbor in rec_stack:
                        # Found a cycle
                        cycle_start_idx = path.index(neighbor.id)
                        return path[cycle_start_idx:] + [neighbor.id]
            
            rec_stack.discard(process)
            return None
        
        for process_id in wfg.processes:
            if wfg.processes[process_id] not in visited:
                cycle = dfs(process_id, [])
                if cycle:
                    return cycle
        
        return []
    
    @staticmethod
    def has_cycle_via_dfs(graph: 'ResourceAllocationGraph') -> bool:
        """Check if graph contains any cycle (faster than finding all cycles)"""
        visited = set()
        rec_stack = set()
        
        all_nodes = list(graph.processes.values()) + list(graph.resources.values())
        
        def dfs(node):
            visited.add(node)
            rec_stack.add(node)
            
            for edge in graph.allocation_edges + graph.request_edges:
                if edge.from_node == node:
                    neighbor = edge.to_node
                    
                    if neighbor not in visited:
                        if dfs(neighbor):
                            return True
                    elif neighbor in rec_stack:
                        return True
            
            rec_stack.discard(node)
            return False
        
        for node in all_nodes:
            if node not in visited:
                if dfs(node):
                    return True
        
        return False
