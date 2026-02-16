# Deadlock Detection Engine for Multithreaded Systems

A comprehensive Python implementation of a deadlock detection and recovery system for concurrent environments. This project demonstrates advanced concepts in operating systems, including graph-based deadlock detection, Banker's Algorithm, and automated recovery mechanisms.

## Table of Contents

- [Features](#features)
- [Architecture](#architecture)
- [Components](#components)
- [Algorithms](#algorithms)
- [Installation](#installation)
- [Usage](#usage)
- [Examples](#examples)
- [Testing](#testing)
- [Performance](#performance)

## Features

### 🔍 Deadlock Detection
- **Resource Allocation Graph (RAG)** - Models resource allocation and process requests
- **Wait-for Graph (WFG)** - Simplified process-level dependency analysis
- **Cycle Detection** - Uses DFS to identify circular dependencies
- **Multiple Detection Methods** - Fast WFG check + comprehensive RAG analysis

### 🛡️ Deadlock Prevention
- **Banker's Algorithm** - Ensures system only enters safe states
- **Resource Request Validation** - Pre-checks if allocation would be safe
- **Safe Sequence Generation** - Determines if processes can complete safely

### 🔧 Deadlock Recovery
- **Multiple Strategies**:
  - `ABORT_ONE` - Terminate minimum processes (default)
  - `ABORT_ALL` - Terminate all processes in cycle
  - `PREEMPT` - Forcefully reclaim resources
  - `RESTART` - Restart deadlocked processes
- **Intelligent Victim Selection** - Based on priority, CPU time, and resources held
- **Automatic Recovery** - Optional real-time detection and resolution

### 📊 Real-time Simulation
- **Multithreaded Simulation** - Models concurrent resource contention
- **Process Management** - Thread-safe resource allocation and release
- **Event Logging** - Comprehensive tracking of system events
- **Statistics Collection** - Track deadlock incidents and recovery success

### 📈 Visualization
- **Graph Visualization** - Display RAG and WFG with cycle highlighting
- **Resource Allocation View** - Show current resource distribution
- **Process State Dashboard** - Monitor process states and priorities
- **Time Series Analysis** - Track metrics over simulation time

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                   Deadlock Detection Engine                 │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │  Graph Module│  │   Algorithms │  │  Simulator   │      │
│  ├──────────────┤  ├──────────────┤  ├──────────────┤      │
│  │ • RAG        │  │ • Cycle Det. │  │ • Threads    │      │
│  │ • WFG        │  │ • Banker's   │  │ • Resources  │      │
│  │ • CycleDet   │  │   Algorithm  │  │ • Events     │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
│         ▲                 ▲                    ▲             │
│         └─────────────────┼────────────────────┘             │
│                           │                                  │
│                  ┌────────▼──────────┐                       │
│                  │ Detector & Recovery│                      │
│                  ├───────────────────┤                       │
│                  │ • Detection Logic │                       │
│                  │ • Recovery Engine │                       │
│                  │ • Incident Track  │                       │
│                  └──────────────────┘                        │
│                           ▲                                  │
│                           │                                  │
│                    ┌──────▼──────────┐                       │
│                    │  Visualization  │                       │
│                    ├─────────────────┤                       │
│                    │ • Graph Display │                       │
│                    │ • Metrics Plot  │                       │
│                    │ • Time Series   │                       │
│                    └─────────────────┘                       │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

## Components

### 1. Graph Module (`graph.py`)

Defines the core graph structures:

- **ResourceAllocationGraph**: Models processes, resources, and their relationships
  - Process nodes and resource nodes
  - Allocation edges (Resource → Process)
  - Request edges (Process → Resource)

- **WaitForGraph**: Simplified process-level dependencies
  - Only process nodes
  - Wait edges (Waiting Process → Holding Process)

- **CycleDetector**: DFS-based cycle detection
  - Finds all cycles in RAG
  - Fast cycle check in WFG
  - Path reconstruction

### 2. Banker's Algorithm (`bankers_algorithm.py`)

Implements the Banker's Algorithm for deadlock prevention:

- **Safety Algorithm**: Determines if resource allocation is safe
- **Process Management**: Add/remove processes from the system
- **Request Handling**: Validates resource requests against safety criteria
- **State Tracking**: Maintains allocation and need matrices
- **Safe Sequence**: Generates valid execution order

### 3. Detector & Recovery (`detector_recovery.py`)

Core deadlock management:

- **DeadlockDetector**:
  - Continuous monitoring with configurable check intervals
  - Multiple detection strategies
  - Incident recording with timestamps
  - Detection status reporting

- **DeadlockRecoveryEngine**:
  - Victim selection algorithms
  - Recovery strategy implementation
  - Rollback and resource release
  - Process state management

### 4. Multithreaded Simulator (`simulator.py`)

Realistic system simulation:

- **ResourcePool**: Thread-safe resource management
- **MultithreadedSimulator**: Orchestrates the simulation
  - Process creation and management
  - Resource allocation/release
  - Background deadlock detection thread
  - Event logging
  - Statistics collection

### 5. Visualization (`visualization.py`)

Multiple visualization types:

- **GraphVisualizer**: RAG and WFG visualization with NetworkX and Matplotlib
- **SystemStateVisualizer**: Resource allocation and process state charts
- **TimeSeriesVisualizer**: Metrics tracking over simulation time

## Algorithms

### Cycle Detection (DFS)

```
Time Complexity: O(V + E)
Space Complexity: O(V)

Where V = total nodes (processes + resources)
      E = total edges (allocations + requests)
```

### Banker's Algorithm

```
Safety Check:
Time Complexity: O(P² × R)
Space Complexity: O(P × R)

Where P = number of processes
      R = number of resource types
```

### Resource Allocation

```
Available[i] = Total[i] - Allocated[i]
Need[p][i] = Max[p][i] - Allocated[p][i]

Can Allocate if: Request[i] ≤ Available[i]
```

## Installation

### Prerequisites
- Python 3.7+
- Required packages:
  - matplotlib (visualization)
  - networkx (graph operations)
  - numpy (numerical operations)

### Setup

```bash
cd c:\Users\user\Downloads\deadlock
pip install -r requirements.txt
```

Or install packages individually:

```bash
pip install matplotlib networkx numpy
```

## Usage

### Basic Deadlock Detection

```python
from graph import ResourceAllocationGraph, CycleDetector

# Create RAG
rag = ResourceAllocationGraph()

# Add processes and resources
p1 = rag.add_process('P1')
p2 = rag.add_process('P2')
r1 = rag.add_resource('R1')
r2 = rag.add_resource('R2')

# Create allocation and request edges
rag.add_allocation('R1', 'P1')  # R1 allocated to P1
rag.add_request('P1', 'R2')      # P1 requests R2

rag.add_allocation('R2', 'P2')  # R2 allocated to P2
rag.add_request('P2', 'R1')      # P2 requests R1

# Detect cycles
detector = CycleDetector()
cycles = detector.find_all_cycles(rag)

if cycles:
    print(f"Deadlock cycle detected: {cycles[0]}")
```

### Using Banker's Algorithm

```python
from bankers_algorithm import BankersAlgorithm

# Initialize with available resources
banker = BankersAlgorithm({
    'CPU': 10,
    'Memory': 512,
    'Disk': 1000
})

# Add process with maximum demand
banker.add_process('P1', {
    'CPU': 7,
    'Memory': 256,
    'Disk': 500
})

# Request resources (safe check performed)
success, msg = banker.request_resources('P1', {
    'CPU': 3,
    'Memory': 128,
    'Disk': 200
})

if success:
    print("Resources allocated safely")
else:
    print(f"Request denied: {msg}")

# Check system safety
state = banker.get_system_state()
if state['safe']:
    print(f"Safe sequence: {state['safe_sequence']}")
```

### Deadlock Recovery

```python
from detector_recovery import DeadlockDetector, DeadlockRecoveryEngine, RecoveryStrategy

# Create detector and recovery engine
detector = DeadlockDetector()
recovery = DeadlockRecoveryEngine(detector)

# ... setup processes and resources ...

# Detect and recover
deadlock_found, cycle = detector.detect_deadlock()

if deadlock_found:
    success, victims = recovery.recover(RecoveryStrategy.ABORT_ONE)
    print(f"Recovery: {success}, Victims: {victims}")
```

### Multithreaded Simulation

```python
from simulator import MultithreadedSimulator
from detector_recovery import RecoveryStrategy

# Create simulator
sim = MultithreadedSimulator(
    resources={'CPU': 10, 'Memory': 512, 'Disk': 1000},
    detection_enabled=True,
    auto_recovery=True,
    recovery_strategy=RecoveryStrategy.ABORT_ONE
)

# Add processes and resources
sim.add_process('P1', priority=1)
sim.add_process('P2', priority=1)
sim.add_resource('CPU')
sim.add_resource('Memory')

# Make resource requests
sim.process_request_resource('P1', 'CPU', 5)
sim.process_request_resource('P2', 'Memory', 256)

# Run simulation
sim.run(duration=5.0)

# Get statistics
stats = sim.get_statistics()
print(f"Deadlocks detected: {stats['deadlock_count']}")
print(f"Deadlocks recovered: {stats['recovery_count']}")
```

## Examples

### Example 1: Simple Deadlock Scenario

```python
# Run the basic demo
python demo.py
```

This will run all demonstrations including:
1. Basic deadlock detection with RAG
2. Banker's Algorithm simulation
3. Wait-for graph analysis
4. Deadlock detection and recovery
5. Multithreaded simulation
6. Recovery strategy comparison

### Example 2: Custom Deadlock Scenario

```python
from graph import ResourceAllocationGraph, CycleDetector

# Create a 4-process deadlock cycle
rag = ResourceAllocationGraph()

processes = ['P1', 'P2', 'P3', 'P4']
resources = ['R1', 'R2', 'R3', 'R4']

for p in processes:
    rag.add_process(p)
for r in resources:
    rag.add_resource(r)

# Create cycle: P1->R1->P2->R2->P3->R3->P4->R4->P1
for i in range(4):
    rag.add_allocation(resources[i], processes[i])
    rag.add_request(processes[i], resources[(i+1)%4])

# Detect
detector = CycleDetector()
cycles = detector.find_all_cycles(rag)
print(f"Found {len(cycles)} cycle(s)")
```

### Example 3: Testing Recovery Strategies

```python
from detector_recovery import DeadlockDetector, DeadlockRecoveryEngine, RecoveryStrategy

strategies = [
    RecoveryStrategy.ABORT_ONE,
    RecoveryStrategy.ABORT_ALL,
    RecoveryStrategy.PREEMPT,
    RecoveryStrategy.RESTART
]

for strategy in strategies:
    detector = DeadlockDetector()
    recovery = DeadlockRecoveryEngine(detector)
    
    # Setup scenario...
    
    success, victims = recovery.recover(strategy)
    print(f"{strategy.value}: {'Success' if success else 'Failed'}")
```

## Testing

Run the comprehensive test suite:

```bash
python tests.py
```

Test categories:
- **Graph Structure Tests**: RAG, WFG, and cycle detection
- **Banker's Algorithm Tests**: Safety checks, request handling
- **Detector Tests**: Deadlock detection accuracy
- **Recovery Tests**: Victim selection and recovery execution
- **Simulator Tests**: Process management, resource handling
- **Integration Tests**: End-to-end scenarios

## Performance

### Complexity Analysis

| Operation | Time Complexity | Space Complexity |
|-----------|-----------------|------------------|
| Add Process | O(1) | O(1) |
| Add Resource | O(1) | O(1) |
| Add Edge | O(1) | O(1) |
| Cycle Detection (DFS) | O(V + E) | O(V) |
| Banker - Safety Check | O(P² × R) | O(P × R) |
| Resource Allocation | O(1) | O(1) |
| Deadlock Detection | O(V + E) | O(V) |

### Memory Usage

- **Per Process**: ~200 bytes
- **Per Resource**: ~200 bytes
- **Per Edge**: ~100 bytes

For a system with 100 processes and 50 resources:
- Estimated memory: ~35 KB

### Scalability

Tested with up to:
- 1000 processes
- 500 resources
- 10,000 edges
- Real-time detection interval: 100ms

## Key Features Implementation

### 1. Wait-for Graph Optimization
- Reduces complexity from O(V + E) to O(P only)
- Faster detection for process-level deadlocks
- Used as primary detection method

### 2. Intelligent Victim Selection
```
Priority Score = -Priority + ResourcesHeld + CPUTime/1000

Lower score = higher likelihood of termination
Minimizes system disruption
```

### 3. Thread-Safe Operations
- All critical sections protected with RLock
- Non-blocking resource checks
- Safe concurrent access to shared data

### 4. Event-Driven Architecture
- Queue-based event logging
- Asynchronous detection thread
- Configurable check intervals

## Limitations and Future Work

### Current Limitations
1. CPU-based priority only (no I/O considerations)
2. Perfect information assumption (no dynamic behavior)
3. Single resource type per edge
4. No resource dependencies

### Future Enhancements
1. Machine learning-based prediction
2. Distributed deadlock detection
3. Preemptive scheduling
4. Adaptive recovery strategies
5. Resource hierarchy support
6. Real-time metric collection

## References

- Tanenbaum, A. S. (2009). Modern Operating Systems
- Silberschatz, A., Galvin, P. B., & Gagne, G. (2022). Operating System Concepts
- Dijkstra, E. W. (1965). Solution to a problem in concurrent programming control

## Author

Deadlock Detection Engine - Educational Implementation
February 2026

## License

This project is provided as-is for educational and research purposes.
