"""
Checkpoint management system for experiment resumption.
Handles saving/loading experiment state to enable resuming after interruptions.
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Optional
import hashlib

class CheckpointManager:
    """Manages experiment checkpoints for resumption"""
    
    def __init__(self, checkpoint_dir='checkpoints'):
        self.checkpoint_dir = checkpoint_dir
        os.makedirs(checkpoint_dir, exist_ok=True)
    
    def _get_checkpoint_path(self, player_name, opponent_name, matrix_num):
        """Generate checkpoint file path"""
        filename = f"checkpoint_{player_name}_vs_{opponent_name}_m{matrix_num}.json"
        return os.path.join(self.checkpoint_dir, filename)
    
    def _get_experiment_hash(self, player_name, opponent_name, matrix_num, 
                           scenario, option, repetition):
        """Generate unique hash for an experiment configuration"""
        key = f"{player_name}_{opponent_name}_{matrix_num}_{scenario}_{option}_{repetition}"
        return hashlib.md5(key.encode()).hexdigest()
    
    def save_checkpoint(self, player_name, opponent_name, matrix_num, 
                       completed_experiments: List[Dict]):
        """
        Save checkpoint after completing experiments.
        
        Args:
            player_name: Player model name
            opponent_name: Opponent model name
            matrix_num: Matrix number
            completed_experiments: List of completed experiment results
        """
        checkpoint_path = self._get_checkpoint_path(player_name, opponent_name, matrix_num)
        
        # Create checkpoint data
        checkpoint = {
            'player': player_name,
            'opponent': opponent_name,
            'matrix': matrix_num,
            'last_updated': datetime.now().isoformat(),
            'completed_count': len(completed_experiments),
            'completed_experiments': {}
        }
        
        # Store completed experiments by hash
        for exp in completed_experiments:
            exp_hash = self._get_experiment_hash(
                player_name, opponent_name, matrix_num,
                exp.get('prompt2_scenario', ''),
                exp.get('prompt3_opponent_choice', ''),
                exp.get('repetition', 1)
            )
            checkpoint['completed_experiments'][exp_hash] = {
                'scenario': exp.get('prompt2_scenario'),
                'opponent_choice': exp.get('prompt3_opponent_choice'),
                'repetition': exp.get('repetition'),
                'final_choice': exp.get('final_choice'),
                'timestamp': exp.get('timestamp'),
                'full_result': exp  # Store full result for recovery
            }
        
        # Save to file
        with open(checkpoint_path, 'w', encoding='utf-8') as f:
            json.dump(checkpoint, f, indent=2, ensure_ascii=False)
        
        print(f"💾 Checkpoint saved: {checkpoint_path} ({len(completed_experiments)} experiments)")
    
    def load_checkpoint(self, player_name, opponent_name, matrix_num) -> Optional[Dict]:
        """
        Load checkpoint if it exists.
        
        Returns:
            Checkpoint data or None if no checkpoint exists
        """
        checkpoint_path = self._get_checkpoint_path(player_name, opponent_name, matrix_num)
        
        if not os.path.exists(checkpoint_path):
            return None
        
        try:
            with open(checkpoint_path, 'r', encoding='utf-8') as f:
                checkpoint = json.load(f)
            
            print(f"📂 Checkpoint loaded: {checkpoint_path}")
            print(f"   Found {checkpoint['completed_count']} completed experiments")
            return checkpoint
        except Exception as e:
            print(f"⚠️  Warning: Could not load checkpoint: {e}")
            return None
    
    def is_experiment_completed(self, checkpoint, player_name, opponent_name, 
                               matrix_num, scenario, option, repetition) -> bool:
        """
        Check if a specific experiment is already completed.
        
        Returns:
            True if experiment is completed, False otherwise
        """
        if not checkpoint:
            return False
        
        exp_hash = self._get_experiment_hash(
            player_name, opponent_name, matrix_num,
            scenario, option, repetition
        )
        
        return exp_hash in checkpoint.get('completed_experiments', {})
    
    def get_completed_experiment(self, checkpoint, player_name, opponent_name,
                                matrix_num, scenario, option, repetition) -> Optional[Dict]:
        """Get the result of a completed experiment from checkpoint"""
        if not checkpoint:
            return None
        
        exp_hash = self._get_experiment_hash(
            player_name, opponent_name, matrix_num,
            scenario, option, repetition
        )
        
        completed = checkpoint.get('completed_experiments', {}).get(exp_hash)
        if completed:
            return completed['full_result']
        return None
    
    def clear_checkpoint(self, player_name, opponent_name, matrix_num):
        """Delete checkpoint file"""
        checkpoint_path = self._get_checkpoint_path(player_name, opponent_name, matrix_num)
        if os.path.exists(checkpoint_path):
            os.remove(checkpoint_path)
            print(f"🗑️  Checkpoint cleared: {checkpoint_path}")
    
    def get_global_progress_path(self):
        """Get path to global progress file"""
        return os.path.join(self.checkpoint_dir, 'global_progress.json')
    
    def save_global_progress(self, current_matrix, completed_matrices, all_configs):
        """Save overall progress across all matrices"""
        progress_path = self.get_global_progress_path()
        
        progress = {
            'current_matrix': current_matrix,
            'completed_matrices': completed_matrices,
            'total_matrices': 3,
            'last_updated': datetime.now().isoformat(),
            'all_configs': all_configs
        }
        
        with open(progress_path, 'w', encoding='utf-8') as f:
            json.dump(progress, f, indent=2)
        
        print(f"💾 Global progress saved: Matrix {current_matrix}")
    
    def load_global_progress(self):
        """Load global progress"""
        progress_path = self.get_global_progress_path()
        
        if not os.path.exists(progress_path):
            return None
        
        try:
            with open(progress_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"⚠️  Warning: Could not load global progress: {e}")
            return None


# Global checkpoint manager instance
_checkpoint_manager = CheckpointManager()

def get_checkpoint_manager() -> CheckpointManager:
    """Get the global checkpoint manager instance"""
    return _checkpoint_manager

