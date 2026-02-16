"""
Real-time Visualization for Deadlock Detection System

Provides visualization of:
- Resource allocation graphs
- Wait-for graphs
- System state and metrics
- Deadlock detection events
"""

import matplotlib.pyplot as plt
import matplotlib.animation as animation
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from matplotlib.collections import PatchCollection
import networkx as nx
from typing import Dict, List, Optional
from collections import deque
import numpy as np

from graph import ResourceAllocationGraph, WaitForGraph


class GraphVisualizer:
    """Visualizes resource allocation and wait-for graphs"""
    
    @staticmethod
    def visualize_rag(rag: ResourceAllocationGraph, title: str = "Resource Allocation Graph",
                     highlight_cycle: Optional[List[str]] = None):
        """
        Visualize the Resource Allocation Graph
        
        Args:
            rag: ResourceAllocationGraph to visualize
            title: Title for the visualization
            highlight_cycle: Nodes to highlight (e.g., in a deadlock cycle)
        """
        # Create directed graph
        G = nx.DiGraph()
        
        # Add nodes
        for proc_id in rag.processes:
            G.add_node(proc_id, node_type='process')
        for res_id in rag.resources:
            G.add_node(res_id, node_type='resource')
        
        # Add edges
        for edge in rag.allocation_edges:
            G.add_edge(edge.from_node.id, edge.to_node.id, edge_type='allocation')
        for edge in rag.request_edges:
            G.add_edge(edge.from_node.id, edge.to_node.id, edge_type='request')
        
        # Create layout
        pos = nx.spring_layout(G, k=2, iterations=50, seed=42)
        
        # Create figure
        plt.figure(figsize=(12, 8))
        
        # Draw process nodes
        process_nodes = [node for node in G.nodes() if G.nodes[node]['node_type'] == 'process']
        process_colors = ['red' if node in (highlight_cycle or []) else 'lightblue' 
                         for node in process_nodes]
        nx.draw_networkx_nodes(G, pos, nodelist=process_nodes, node_color=process_colors,
                             node_shape='o', node_size=1500, label='Processes')
        
        # Draw resource nodes
        resource_nodes = [node for node in G.nodes() if G.nodes[node]['node_type'] == 'resource']
        resource_colors = ['orange' if node in (highlight_cycle or []) else 'lightgreen'
                          for node in resource_nodes]
        nx.draw_networkx_nodes(G, pos, nodelist=resource_nodes, node_color=resource_colors,
                             node_shape='s', node_size=1500, label='Resources')
        
        # Draw allocation edges
        allocation_edges = [(u, v) for u, v, d in G.edges(data=True) 
                           if d.get('edge_type') == 'allocation']
        nx.draw_networkx_edges(G, pos, edgelist=allocation_edges, edge_color='green',
                             arrows=True, arrowsize=20, width=2, label='Allocation',
                             connectionstyle='arc3,rad=0.1')
        
        # Draw request edges
        request_edges = [(u, v) for u, v, d in G.edges(data=True) 
                        if d.get('edge_type') == 'request']
        nx.draw_networkx_edges(G, pos, edgelist=request_edges, edge_color='red',
                             arrows=True, arrowsize=20, width=2, style='dashed',
                             label='Request', connectionstyle='arc3,rad=0.1')
        
        # Draw labels
        nx.draw_networkx_labels(G, pos, font_size=8, font_weight='bold')
        
        plt.title(title, fontsize=14, fontweight='bold')
        plt.legend(scatterpoints=1, loc='upper left')
        plt.axis('off')
        plt.tight_layout()
        
        return plt.gcf()
    
    @staticmethod
    def visualize_wfg(wfg: WaitForGraph, title: str = "Wait-for Graph",
                     highlight_cycle: Optional[List[str]] = None):
        """
        Visualize the Wait-for Graph
        
        Args:
            wfg: WaitForGraph to visualize
            title: Title for the visualization
            highlight_cycle: Nodes to highlight (in deadlock cycle)
        """
        # Create directed graph
        G = nx.DiGraph()
        
        # Add process nodes
        for proc_id in wfg.processes:
            G.add_node(proc_id)
        
        # Add wait-for edges
        for edge in wfg.edges:
            G.add_edge(edge.from_node.id, edge.to_node.id)
        
        # Create layout
        pos = nx.circular_layout(G)
        
        # Create figure
        plt.figure(figsize=(10, 8))
        
        # Color nodes based on deadlock cycle
        node_colors = ['red' if node in (highlight_cycle or []) else 'lightblue' 
                      for node in G.nodes()]
        
        # Draw nodes
        nx.draw_networkx_nodes(G, pos, node_color=node_colors, node_size=2000,
                             label='Processes')
        
        # Draw edges
        nx.draw_networkx_edges(G, pos, edge_color='black', arrows=True,
                             arrowsize=20, width=2, connectionstyle='arc3,rad=0.1')
        
        # Draw labels
        nx.draw_networkx_labels(G, pos, font_size=10, font_weight='bold')
        
        plt.title(title, fontsize=14, fontweight='bold')
        plt.axis('off')
        plt.tight_layout()
        
        return plt.gcf()


class SystemStateVisualizer:
    """Visualizes system state and metrics"""
    
    @staticmethod
    def visualize_resource_allocation(allocation_dict: Dict[str, Dict[str, int]],
                                     available: Dict[str, int],
                                     title: str = "Resource Allocation State"):
        """
        Visualize current resource allocation
        
        Args:
            allocation_dict: {process_id: {resource_id: quantity}}
            available: {resource_id: available_quantity}
            title: Title for the visualization
        """
        fig, axes = plt.subplots(1, len(available), figsize=(12, 4))
        
        if len(available) == 1:
            axes = [axes]
        
        for idx, (resource_id, total_available) in enumerate(available.items()):
            ax = axes[idx]
            
            # Collect allocations for this resource
            allocations = []
            labels = []
            
            for process_id, resources in allocation_dict.items():
                if resource_id in resources:
                    allocations.append(resources[resource_id])
                    labels.append(process_id)
            
            allocations.append(total_available)
            labels.append('Available')
            
            # Create bar chart
            colors = plt.cm.Set3(np.linspace(0, 1, len(labels)))
            bars = ax.bar(range(len(labels)), allocations, color=colors)
            
            ax.set_ylabel('Quantity')
            ax.set_title(f'{resource_id}', fontweight='bold')
            ax.set_xticks(range(len(labels)))
            ax.set_xticklabels(labels, rotation=45, ha='right')
            
            # Add value labels on bars
            for bar in bars:
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height,
                       f'{int(height)}', ha='center', va='bottom')
        
        plt.suptitle(title, fontsize=14, fontweight='bold')
        plt.tight_layout()
        
        return fig
    
    @staticmethod
    def visualize_process_states(process_info: Dict[str, Dict], 
                                title: str = "Process States"):
        """
        Visualize process states and information
        
        Args:
            process_info: {process_id: {state, priority, cpu_time, ...}}
            title: Title for visualization
        """
        fig, ax = plt.subplots(figsize=(10, 6))
        
        process_ids = list(process_info.keys())
        states = [info.get('state', 'UNKNOWN') for info in process_info.values()]
        priorities = [info.get('priority', 0) for info in process_info.values()]
        cpu_times = [info.get('cpu_time', 0) for info in process_info.values()]
        
        # Create data for visualization
        y_pos = np.arange(len(process_ids))
        
        # Color code by state
        state_colors = {
            'READY': 'green',
            'RUNNING': 'blue',
            'WAITING': 'orange',
            'BLOCKED': 'red',
            'COMPLETED': 'gray',
            'TERMINATED': 'black'
        }
        
        colors = [state_colors.get(state, 'gray') for state in states]
        
        # Create bar chart with priorities
        bars = ax.barh(y_pos, priorities, color=colors, alpha=0.8)
        
        ax.set_yticks(y_pos)
        ax.set_yticklabels(process_ids)
        ax.set_xlabel('Priority')
        ax.set_title(title, fontsize=14, fontweight='bold')
        
        # Add legend
        from matplotlib.patches import Patch
        legend_elements = [Patch(facecolor=color, label=state) 
                          for state, color in state_colors.items()]
        ax.legend(handles=legend_elements, loc='upper right')
        
        # Add value labels
        for idx, (bar, state) in enumerate(zip(bars, states)):
            width = bar.get_width()
            ax.text(width, bar.get_y() + bar.get_height()/2.,
                   f'{state} ({cpu_times[idx]:.1f}s)',
                   ha='left', va='center', fontsize=9)
        
        plt.tight_layout()
        
        return fig


class TimeSeriesVisualizer:
    """Visualizes system metrics over time"""
    
    def __init__(self, max_history: int = 100):
        """Initialize time series visualizer"""
        self.max_history = max_history
        self.timestamps = deque(maxlen=max_history)
        self.deadlock_counts = deque(maxlen=max_history)
        self.resource_utilization = deque(maxlen=max_history)
        self.blocked_processes = deque(maxlen=max_history)
    
    def add_data_point(self, timestamp: float, deadlock_count: int,
                      utilization: float, blocked_count: int):
        """Add a data point to the time series"""
        self.timestamps.append(timestamp)
        self.deadlock_counts.append(deadlock_count)
        self.resource_utilization.append(utilization)
        self.blocked_processes.append(blocked_count)
    
    def visualize(self):
        """Visualize time series data"""
        if not self.timestamps:
            return None
        
        fig, axes = plt.subplots(3, 1, figsize=(12, 8))
        
        timestamps = list(self.timestamps)
        
        # Deadlock count over time
        axes[0].plot(timestamps, list(self.deadlock_counts), marker='o', color='red', linewidth=2)
        axes[0].set_ylabel('Deadlock Count', fontweight='bold')
        axes[0].set_title('Deadlocks Over Time')
        axes[0].grid(True, alpha=0.3)
        
        # Resource utilization over time
        axes[1].plot(timestamps, list(self.resource_utilization), marker='s', color='blue', linewidth=2)
        axes[1].set_ylabel('Utilization %', fontweight='bold')
        axes[1].set_title('Resource Utilization Over Time')
        axes[1].grid(True, alpha=0.3)
        
        # Blocked processes over time
        axes[2].plot(timestamps, list(self.blocked_processes), marker='^', color='orange', linewidth=2)
        axes[2].set_ylabel('Blocked Processes', fontweight='bold')
        axes[2].set_xlabel('Time (s)', fontweight='bold')
        axes[2].set_title('Blocked Processes Over Time')
        axes[2].grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        return fig


def show_all_visualizations(rag: ResourceAllocationGraph,
                           wfg: WaitForGraph,
                           highlight_cycle: Optional[List[str]] = None):
    """Show all visualization types"""
    
    # Visualize RAG
    fig1 = GraphVisualizer.visualize_rag(rag, highlight_cycle=highlight_cycle)
    
    # Visualize WFG
    fig2 = GraphVisualizer.visualize_wfg(wfg, highlight_cycle=highlight_cycle)
    
    plt.show()
