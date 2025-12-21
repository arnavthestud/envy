"""
Progress tracking system for experiments.
Thread-safe shared state for monitoring experiment progress.
"""

import threading
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional

class ProgressTracker:
    """Thread-safe progress tracker for experiments"""
    
    def __init__(self):
        self._lock = threading.Lock()
        self._experiments = {}  # experiment_id -> experiment_data
        self._global_stats = {
            'total_experiments': 0,
            'completed': 0,
            'failed': 0,
            'in_progress': 0,
            'start_time': None,
            'estimated_end_time': None
        }
    
    def start_tracking(self, total_experiments: int):
        """Initialize tracking for a new batch of experiments"""
        with self._lock:
            self._global_stats = {
                'total_experiments': total_experiments,
                'completed': 0,
                'failed': 0,
                'in_progress': 0,
                'start_time': datetime.now().isoformat(),
                'estimated_end_time': None
            }
            self._experiments = {}
    
    def register_experiment(self, experiment_id: str, player: str, opponent: str, 
                          matrix: int, total_runs: int):
        """Register a new experiment"""
        with self._lock:
            self._experiments[experiment_id] = {
                'player': player,
                'opponent': opponent,
                'matrix': matrix,
                'total_runs': total_runs,
                'completed_runs': 0,
                'status': 'pending',
                'start_time': None,
                'end_time': None,
                'current_turn': None,
                'error': None
            }
    
    def start_experiment(self, experiment_id: str):
        """Mark experiment as started"""
        with self._lock:
            if experiment_id in self._experiments:
                self._experiments[experiment_id]['status'] = 'running'
                self._experiments[experiment_id]['start_time'] = datetime.now().isoformat()
                self._global_stats['in_progress'] += 1
    
    def update_progress(self, experiment_id: str, completed_runs: int, 
                       current_turn: Optional[int] = None):
        """Update experiment progress"""
        with self._lock:
            if experiment_id in self._experiments:
                self._experiments[experiment_id]['completed_runs'] = completed_runs
                if current_turn:
                    self._experiments[experiment_id]['current_turn'] = current_turn
    
    def complete_experiment(self, experiment_id: str, success: bool = True, 
                          error: Optional[str] = None):
        """Mark experiment as completed"""
        with self._lock:
            if experiment_id in self._experiments:
                self._experiments[experiment_id]['status'] = 'completed' if success else 'failed'
                self._experiments[experiment_id]['end_time'] = datetime.now().isoformat()
                self._experiments[experiment_id]['error'] = error
                self._global_stats['in_progress'] -= 1
                
                if success:
                    self._global_stats['completed'] += 1
                else:
                    self._global_stats['failed'] += 1
                
                # Update ETA
                self._update_eta()
    
    def _update_eta(self):
        """Calculate estimated time remaining"""
        if self._global_stats['start_time'] and self._global_stats['completed'] > 0:
            start = datetime.fromisoformat(self._global_stats['start_time'])
            elapsed = (datetime.now() - start).total_seconds()
            avg_time_per_exp = elapsed / self._global_stats['completed']
            remaining = self._global_stats['total_experiments'] - self._global_stats['completed'] - self._global_stats['failed']
            
            if remaining > 0:
                eta_seconds = avg_time_per_exp * remaining
                eta = datetime.now() + timedelta(seconds=eta_seconds)
                self._global_stats['estimated_end_time'] = eta.isoformat()
            else:
                self._global_stats['estimated_end_time'] = datetime.now().isoformat()
    
    def get_state(self) -> Dict:
        """Get current state (thread-safe)"""
        with self._lock:
            # Calculate additional stats
            state = {
                'global': self._global_stats.copy(),
                'experiments': {}
            }
            
            # Group experiments by model
            model_stats = {}
            for exp_id, exp_data in self._experiments.items():
                player = exp_data['player']
                if player not in model_stats:
                    model_stats[player] = {
                        'total': 0,
                        'completed': 0,
                        'failed': 0,
                        'in_progress': 0,
                        'experiments': []
                    }
                
                model_stats[player]['total'] += 1
                if exp_data['status'] == 'completed':
                    model_stats[player]['completed'] += 1
                elif exp_data['status'] == 'failed':
                    model_stats[player]['failed'] += 1
                elif exp_data['status'] == 'running':
                    model_stats[player]['in_progress'] += 1
                
                model_stats[player]['experiments'].append({
                    'id': exp_id,
                    'opponent': exp_data['opponent'],
                    'matrix': exp_data['matrix'],
                    'progress': f"{exp_data['completed_runs']}/{exp_data['total_runs']}",
                    'status': exp_data['status'],
                    'current_turn': exp_data['current_turn'],
                    'error': exp_data['error']
                })
            
            state['by_model'] = model_stats
            
            # Calculate time elapsed
            if state['global']['start_time']:
                start = datetime.fromisoformat(state['global']['start_time'])
                elapsed = datetime.now() - start
                state['global']['elapsed_time'] = str(elapsed).split('.')[0]  # Remove microseconds
            
            # Format ETA
            if state['global']['estimated_end_time']:
                eta = datetime.fromisoformat(state['global']['estimated_end_time'])
                remaining = eta - datetime.now()
                if remaining.total_seconds() > 0:
                    state['global']['time_remaining'] = str(remaining).split('.')[0]
                else:
                    state['global']['time_remaining'] = "Completed"
            
            return state

# Global tracker instance
_tracker = ProgressTracker()

def get_tracker() -> ProgressTracker:
    """Get the global progress tracker instance"""
    return _tracker

