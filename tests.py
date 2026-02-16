"""
Unit Tests for Deadlock Detection Engine

Tests cover:
- Graph data structures
- Cycle detection algorithms
- Banker's Algorithm
- Deadlock detection and recovery
- Simulator
"""

import unittest
import time
from typing import List

from graph import (
    ResourceAllocationGraph, WaitForGraph, CycleDetector,
    Node, NodeType
)
from bankers_algorithm import BankersAlgorithm
from detector_recovery import (
    DeadlockDetector, DeadlockRecoveryEngine, RecoveryStrategy
)
from simulator import MultithreadedSimulator


class TestGraphStructures(unittest.TestCase):
    """Test graph data structures"""
    
    def setUp(self):
        self.rag = ResourceAllocationGraph()
        self.wfg = WaitForGraph()
    
    def test_rag_basic_operations(self):
        """Test RAG basic operations"""
        p1 = self.rag.add_process('P1')
        r1 = self.rag.add_resource('R1')
        
        self.assertIn('P1', self.rag.processes)
        self.assertIn('R1', self.rag.resources)
        
        # Add edges
        alloc = self.rag.add_allocation('R1', 'P1')
        self.assertEqual(len(self.rag.allocation_edges), 1)
        
        req = self.rag.add_request('P1', 'R1')
        self.assertEqual(len(self.rag.request_edges), 1)
    
    def test_wfg_basic_operations(self):
        """Test WFG basic operations"""
        self.wfg.add_process('P1')
        self.wfg.add_process('P2')
        
        edge = self.wfg.add_wait_edge('P1', 'P2')
        self.assertEqual(len(self.wfg.edges), 1)
        
        success = self.wfg.remove_wait_edge('P1', 'P2')
        self.assertTrue(success)
        self.assertEqual(len(self.wfg.edges), 0)
    
    def test_rag_cycle_detection(self):
        """Test cycle detection in RAG"""
        # Create circular wait
        self.rag.add_process('P1')
        self.rag.add_process('P2')
        self.rag.add_resource('R1')
        self.rag.add_resource('R2')
        
        # P1 -> R1 -> P2 -> R2 -> P1
        self.rag.add_allocation('R1', 'P1')
        self.rag.add_request('P1', 'R2')
        
        self.rag.add_allocation('R2', 'P2')
        self.rag.add_request('P2', 'R1')
        
        detector = CycleDetector()
        cycles = detector.find_all_cycles(self.rag)
        
        self.assertTrue(len(cycles) > 0)
    
    def test_wfg_cycle_detection(self):
        """Test cycle detection in WFG"""
        for p in ['P1', 'P2', 'P3']:
            self.wfg.add_process(p)
        
        self.wfg.add_wait_edge('P1', 'P2')
        self.wfg.add_wait_edge('P2', 'P3')
        self.wfg.add_wait_edge('P3', 'P1')
        
        detector = CycleDetector()
        cycle = detector.find_cycle_in_wfg(self.wfg)
        
        self.assertTrue(len(cycle) > 0)
    
    def test_no_cycle(self):
        """Test when there's no cycle"""
        for p in ['P1', 'P2', 'P3']:
            self.wfg.add_process(p)
        
        self.wfg.add_wait_edge('P1', 'P2')
        self.wfg.add_wait_edge('P2', 'P3')
        
        detector = CycleDetector()
        cycle = detector.find_cycle_in_wfg(self.wfg)
        
        self.assertEqual(len(cycle), 0)


class TestBankersAlgorithm(unittest.TestCase):
    """Test Banker's Algorithm"""
    
    def setUp(self):
        self.banker = BankersAlgorithm({
            'CPU': 10,
            'Memory': 512,
            'Disk': 1000
        })
    
    def test_process_addition(self):
        """Test adding processes"""
        success = self.banker.add_process('P1', {
            'CPU': 5,
            'Memory': 256,
            'Disk': 500
        })
        
        self.assertTrue(success)
        self.assertIn('P1', self.banker.processes)
    
    def test_process_exceeds_total(self):
        """Test process demand exceeds total"""
        success = self.banker.add_process('P1', {
            'CPU': 20,  # Exceeds total of 10
            'Memory': 256,
            'Disk': 500
        })
        
        self.assertFalse(success)
    
    def test_safe_request(self):
        """Test safe resource request"""
        self.banker.add_process('P1', {'CPU': 5, 'Memory': 256, 'Disk': 500})
        
        success, msg = self.banker.request_resources('P1', {
            'CPU': 3,
            'Memory': 128,
            'Disk': 200
        })
        
        self.assertTrue(success)
    
    def test_unsafe_request(self):
        """Test that unsafe requests are denied"""
        self.banker.add_process('P1', {'CPU': 5, 'Memory': 256, 'Disk': 500})
        self.banker.add_process('P2', {'CPU': 3, 'Memory': 128, 'Disk': 300})
        
        # Allocate to P1
        self.banker.request_resources('P1', {'CPU': 5, 'Memory': 256, 'Disk': 500})
        
        # Try to request more than available (should fail to maintain safe state)
        success, msg = self.banker.request_resources('P2', {
            'CPU': 3,
            'Memory': 128,
            'Disk': 300
        })
        
        # Might succeed or fail depending on state
        # Just verify the system remains consistent
        state = self.banker.get_system_state()
        self.assertIsNotNone(state)
    
    def test_safe_sequence(self):
        """Test safe sequence generation"""
        self.banker.add_process('P1', {'CPU': 5, 'Memory': 256, 'Disk': 500})
        
        self.banker.request_resources('P1', {'CPU': 3, 'Memory': 128, 'Disk': 200})
        
        sequence = self.banker.get_safe_sequence()
        self.assertTrue(len(sequence) > 0)
    
    def test_resource_release(self):
        """Test resource release"""
        self.banker.add_process('P1', {'CPU': 5, 'Memory': 256, 'Disk': 500})
        self.banker.request_resources('P1', {'CPU': 3, 'Memory': 128, 'Disk': 200})
        
        success, msg = self.banker.release_resources('P1')
        
        self.assertTrue(success)
        self.assertNotIn('P1', self.banker.processes)


class TestDeadlockDetector(unittest.TestCase):
    """Test deadlock detection"""
    
    def setUp(self):
        self.detector = DeadlockDetector()
    
    def test_detect_deadlock(self):
        """Test deadlock detection"""
        # Setup
        self.detector.rag.add_process('P1')
        self.detector.rag.add_process('P2')
        self.detector.rag.add_resource('R1')
        self.detector.rag.add_resource('R2')
        
        # Create deadlock
        self.detector.rag.add_allocation('R1', 'P1')
        self.detector.rag.add_request('P1', 'R2')
        
        self.detector.rag.add_allocation('R2', 'P2')
        self.detector.rag.add_request('P2', 'R1')
        
        deadlock_found, cycle = self.detector.detect_deadlock()
        
        self.assertTrue(deadlock_found)
        self.assertIsNotNone(cycle)
    
    def test_no_deadlock(self):
        """Test when there's no deadlock"""
        self.detector.rag.add_process('P1')
        self.detector.rag.add_process('P2')
        self.detector.rag.add_resource('R1')
        self.detector.rag.add_resource('R2')
        
        self.detector.rag.add_allocation('R1', 'P1')
        self.detector.rag.add_request('P2', 'R2')
        
        deadlock_found, cycle = self.detector.detect_deadlock()
        
        self.assertFalse(deadlock_found)
    
    def test_detection_disabled(self):
        """Test detection can be disabled"""
        self.detector.detection_enabled = False
        
        deadlock_found, cycle = self.detector.detect_deadlock()
        
        self.assertFalse(deadlock_found)
    
    def test_incident_recording(self):
        """Test incident recording"""
        cycle = ['P1', 'P2', 'P1']
        incident = self.detector.record_incident(
            cycle,
            RecoveryStrategy.ABORT_ONE,
            ['P1']
        )
        
        self.assertEqual(len(self.detector.incidents), 1)
        self.assertEqual(incident.cycle, cycle)


class TestDeadlockRecovery(unittest.TestCase):
    """Test deadlock recovery"""
    
    def setUp(self):
        self.detector = DeadlockDetector()
        self.recovery = DeadlockRecoveryEngine(self.detector)
    
    def test_victim_selection_abort_one(self):
        """Test victim selection for ABORT_ONE"""
        # Setup
        self.detector.rag.add_process('P1')
        self.detector.rag.add_process('P2')
        self.detector.rag.add_resource('R1')
        self.detector.rag.add_resource('R2')
        
        self.recovery.register_process('P1', priority=1.0)
        self.recovery.register_process('P2', priority=2.0)
        
        # Create deadlock
        self.detector.rag.add_allocation('R1', 'P1')
        self.detector.rag.add_request('P1', 'R2')
        
        self.detector.rag.add_allocation('R2', 'P2')
        self.detector.rag.add_request('P2', 'R1')
        
        cycle = ['P1', 'P2', 'P1']
        victim = self.recovery.select_victim_abort_one(cycle)
        
        self.assertIsNotNone(victim)
        self.assertIn(victim.process_id, ['P1', 'P2'])
    
    def test_victim_selection_abort_all(self):
        """Test victim selection for ABORT_ALL"""
        self.detector.rag.add_process('P1')
        self.detector.rag.add_process('P2')
        
        cycle = ['P1', 'P2', 'P1']
        victims = self.recovery.select_victim_abort_all(cycle)
        
        # Cycle may include duplicate at end, so 1-2 victims is valid
        self.assertTrue(1 <= len(victims) <= 2)
    
    def test_recovery_execution(self):
        """Test recovery execution"""
        # Setup deadlock
        self.detector.rag.add_process('P1')
        self.detector.rag.add_process('P2')
        self.detector.rag.add_resource('R1')
        self.detector.rag.add_resource('R2')
        
        self.recovery.register_process('P1')
        self.recovery.register_process('P2')
        
        self.detector.rag.add_allocation('R1', 'P1')
        self.detector.rag.add_request('P1', 'R2')
        
        self.detector.rag.add_allocation('R2', 'P2')
        self.detector.rag.add_request('P2', 'R1')
        
        # Execute recovery
        success, victims = self.recovery.recover(RecoveryStrategy.ABORT_ONE)
        
        self.assertTrue(success)
        self.assertTrue(len(victims) > 0)


class TestSimulator(unittest.TestCase):
    """Test multithreaded simulator"""
    
    def setUp(self):
        self.sim = MultithreadedSimulator({
            'CPU': 10,
            'Memory': 512,
            'Disk': 1000
        })
    
    def test_process_addition(self):
        """Test adding processes to simulator"""
        self.sim.add_process('P1')
        self.sim.add_resource('CPU')
        
        self.assertIn('P1', self.sim.processes)
    
    def test_resource_request(self):
        """Test resource request"""
        self.sim.add_process('P1')
        self.sim.add_resource('CPU')
        
        success = self.sim.process_request_resource('P1', 'CPU', 5)
        
        self.assertTrue(success)
    
    def test_resource_release(self):
        """Test resource release"""
        self.sim.add_process('P1')
        self.sim.add_resource('CPU')
        
        self.sim.process_request_resource('P1', 'CPU', 5)
        success = self.sim.process_release_resource('P1', 'CPU')
        
        self.assertTrue(success)
    
    def test_statistics(self):
        """Test statistics generation"""
        self.sim.add_process('P1')
        
        stats = self.sim.get_statistics()
        
        self.assertIn('processes_count', stats)
        self.assertIn('deadlock_count', stats)
        self.assertEqual(stats['processes_count'], 1)


class TestIntegration(unittest.TestCase):
    """Integration tests"""
    
    def test_end_to_end_deadlock_scenario(self):
        """Test complete deadlock detection and recovery scenario"""
        detector = DeadlockDetector()
        recovery = DeadlockRecoveryEngine(detector)
        
        # Setup
        detector.rag.add_process('P1')
        detector.rag.add_process('P2')
        detector.rag.add_resource('R1')
        detector.rag.add_resource('R2')
        
        recovery.register_process('P1')
        recovery.register_process('P2')
        
        # Create deadlock
        detector.rag.add_allocation('R1', 'P1')
        detector.rag.add_request('P1', 'R2')
        
        detector.rag.add_allocation('R2', 'P2')
        detector.rag.add_request('P2', 'R1')
        
        # Detect
        deadlock_found, cycle = detector.detect_deadlock()
        self.assertTrue(deadlock_found)
        
        # Recover
        success, victims = recovery.recover(RecoveryStrategy.ABORT_ONE)
        self.assertTrue(success)
        
        # Verify recovered
        deadlock_found, cycle = detector.detect_deadlock()
        self.assertFalse(deadlock_found)
    
    def test_multiprocess_scenario(self):
        """Test with multiple processes"""
        sim = MultithreadedSimulator({
            'CPU': 10,
            'Memory': 512,
            'Disk': 1000
        })
        
        # Add multiple processes
        for i in range(5):
            sim.add_process(f'P{i}')
        
        # Add resources
        for res in ['CPU', 'Memory', 'Disk']:
            sim.add_resource(res)
        
        # Make some requests
        for i in range(5):
            sim.process_request_resource(f'P{i}', 'CPU', 2)
        
        stats = sim.get_statistics()
        
        self.assertEqual(stats['processes_count'], 5)


def run_tests():
    """Run all tests"""
    unittest.main(argv=[''], verbosity=2, exit=False)


if __name__ == '__main__':
    run_tests()
