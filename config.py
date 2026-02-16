"""
Configuration for Deadlock Detection Engine
"""

# System Configuration
SYSTEM_CONFIG = {
    # Deadlock Detection
    'detection': {
        'enabled': True,
        'check_interval': 0.1,  # seconds
        'timeout_threshold': 5.0,  # seconds
    },
    
    # Recovery
    'recovery': {
        'enabled': True,
        'auto_recovery': True,
        'default_strategy': 'abort_one',  # abort_one, abort_all, preempt, restart
        'retry_count': 3,
    },
    
    # Simulator
    'simulator': {
        'max_processes': 1000,
        'max_resources': 500,
        'event_queue_size': 10000,
        'statistics_interval': 1.0,  # seconds
    },
    
    # Visualization
    'visualization': {
        'enabled': True,
        'show_realtime': True,
        'update_interval': 0.5,  # seconds
        'max_history': 100,  # data points
    },
    
    # Logging
    'logging': {
        'level': 'INFO',  # DEBUG, INFO, WARNING, ERROR, CRITICAL
        'file': 'deadlock_engine.log',
        'console_enabled': True,
        'max_file_size': 10485760,  # 10 MB
        'backup_count': 5,
    },
    
    # Performance
    'performance': {
        'thread_pool_size': 4,
        'memory_limit': 536870912,  # 512 MB
        'enable_profiling': False,
    },
    
    # Algorithm Parameters
    'algorithms': {
        'cycle_detection_method': 'dfs',  # dfs
        'victim_selection_method': 'priority_based',  # priority_based, random, cost_based
        'safety_check_interval': 0.05,  # seconds
    }
}

# Resource Types
RESOURCE_TYPES = {
    'CPU': {'alias': 'processor', 'unit': 'cores'},
    'Memory': {'alias': 'RAM', 'unit': 'MB'},
    'Disk': {'alias': 'storage', 'unit': 'MB'},
    'Network': {'alias': 'bandwidth', 'unit': 'Mbps'},
    'GPU': {'alias': 'graphics', 'unit': 'units'},
}

# Process States
PROCESS_STATES = {
    'READY': 'ready',
    'RUNNING': 'running',
    'WAITING': 'waiting',
    'BLOCKED': 'blocked',
    'COMPLETED': 'completed',
    'TERMINATED': 'terminated',
}

# Recovery Strategies
RECOVERY_STRATEGIES = {
    'ABORT_ONE': 'Abort one process (minimum disruption)',
    'ABORT_ALL': 'Abort all involved processes',
    'PREEMPT': 'Preempt resources from processes',
    'RESTART': 'Restart deadlocked processes',
}

# Detection Methods
DETECTION_METHODS = {
    'WFG': 'Wait-for Graph (fast, process-level)',
    'RAG': 'Resource Allocation Graph (comprehensive)',
    'TIMEOUT': 'Timeout-based (fallback)',
}

# Thresholds
THRESHOLDS = {
    'high_load': 0.8,  # Resource utilization threshold
    'deadlock_probability': 0.5,
    'max_wait_time': 10.0,  # seconds
    'recovery_timeout': 5.0,  # seconds
}

# Default System Resources
DEFAULT_RESOURCES = {
    'CPU': 10,
    'Memory': 512,  # MB
    'Disk': 1000,   # MB
}

# Debugging
DEBUG_CONFIG = {
    'verbose': False,
    'trace_allocations': False,
    'trace_requests': False,
    'trace_releases': False,
    'print_graphs': False,
    'profile_performance': False,
}


def get_config(key: str, default=None):
    """Get configuration value"""
    keys = key.split('.')
    value = SYSTEM_CONFIG
    
    for k in keys:
        if isinstance(value, dict) and k in value:
            value = value[k]
        else:
            return default
    
    return value


def set_config(key: str, value):
    """Set configuration value"""
    keys = key.split('.')
    config = SYSTEM_CONFIG
    
    for k in keys[:-1]:
        if k not in config:
            config[k] = {}
        config = config[k]
    
    config[keys[-1]] = value


def get_all_config():
    """Get full configuration"""
    return SYSTEM_CONFIG.copy()
