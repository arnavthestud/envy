import concurrent.futures
from datetime import datetime
import time
from models_config import MODELS
from experiment1_point_allocation import run_all_experiments, save_results
from progress_tracker import get_tracker

def get_provider(model_name):
    """
    Get the API provider for a given model.
    
    Args:
        model_name (str): Name of the model
        
    Returns:
        str: Provider name
    """
    if model_name not in MODELS:
        raise ValueError(f"Model '{model_name}' not found in configuration")
    return MODELS[model_name]['provider']


def group_models_by_provider(model_names):
    """
    Group models by their API provider.
    
    Args:
        model_names (list): List of model names
        
    Returns:
        dict: Dictionary mapping provider to list of models
    """
    provider_groups = {}
    for model_name in model_names:
        provider = get_provider(model_name)
        if provider not in provider_groups:
            provider_groups[provider] = []
        provider_groups[provider].append(model_name)
    return provider_groups


def run_experiment_wrapper(player_name, opponent_name, matrix_num, num_repetitions=3):
    """
    Wrapper function to run experiment and catch exceptions.
    
    Args:
        player_name (str): Player model name
        opponent_name (str): Opponent model name
        matrix_num (int): Matrix number
        num_repetitions (int): Number of repetitions
        
    Returns:
        dict: Result info including success status
    """
    tracker = get_tracker()
    experiment_id = f"{player_name}_vs_{opponent_name}_m{matrix_num}"
    
    # Register experiment
    total_runs = 16 * num_repetitions  # 16 conditions
    tracker.register_experiment(experiment_id, player_name, opponent_name, matrix_num, total_runs)
    
    try:
        print(f"\n[START] {player_name} vs {opponent_name} (Matrix {matrix_num})")
        start_time = time.time()
        
        tracker.start_experiment(experiment_id)

        # Create progress callback for real-time updates
        def progress_callback(completed_count):
            tracker.update_progress(experiment_id, completed_count)

        results = run_all_experiments(
            player_name, opponent_name, matrix_num, num_repetitions,
            progress_callback=progress_callback
        )
        
        filename = save_results(results, player_name, opponent_name, matrix_num)
        
        elapsed_time = time.time() - start_time
        print(f"[COMPLETE] {player_name} vs {opponent_name} - {elapsed_time:.2f}s")
        
        tracker.complete_experiment(experiment_id, success=True)
        
        return {
            "success": True,
            "player": player_name,
            "opponent": opponent_name,
            "matrix": matrix_num,
            "filename": filename,
            "elapsed_time": elapsed_time,
            "error": None
        }
    except Exception as e:
        elapsed_time = time.time() - start_time
        print(f"[ERROR] {player_name} vs {opponent_name}: {e}")
        
        tracker.complete_experiment(experiment_id, success=False, error=str(e))
        
        return {
            "success": False,
            "player": player_name,
            "opponent": opponent_name,
            "matrix": matrix_num,
            "filename": None,
            "elapsed_time": elapsed_time,
            "error": str(e)
        }


def run_experiments_parallel(experiment_configs, max_workers=4):
    """
    Run multiple experiments in parallel, respecting provider rate limits.
    
    Args:
        experiment_configs (list): List of experiment configurations
            Each config is a dict with keys: player, opponent, matrix, repetitions
        max_workers (int): Maximum number of concurrent workers
        
    Returns:
        dict: Summary of all experiment results
    """
    print(f"\n{'='*80}")
    print(f"PARALLEL EXPERIMENT RUNNER")
    print(f"Total experiments: {len(experiment_configs)}")
    print(f"Max concurrent workers: {max_workers}")
    print(f"{'='*80}\n")
    
    # Initialize tracker
    tracker = get_tracker()
    tracker.start_tracking(len(experiment_configs))
    
    start_time = time.time()
    results = []
    
    # Group experiments by provider to manage rate limits
    # For now, we'll run them with max_workers limit
    # In future, can add provider-specific rate limiting
    
    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
        # Submit all experiments
        future_to_config = {}
        for config in experiment_configs:
            future = executor.submit(
                run_experiment_wrapper,
                player_name=config['player'],
                opponent_name=config['opponent'],
                matrix_num=config.get('matrix', 1),
                num_repetitions=config.get('repetitions', 3)
            )
            future_to_config[future] = config
        
        # Collect results as they complete
        for future in concurrent.futures.as_completed(future_to_config):
            config = future_to_config[future]
            try:
                result = future.result()
                results.append(result)
                
                completed = len(results)
                total = len(experiment_configs)
                progress = (completed / total) * 100
                print(f"\nProgress: {completed}/{total} ({progress:.1f}%)")
                
            except Exception as e:
                print(f"Exception for {config['player']} vs {config['opponent']}: {e}")
                results.append({
                    "success": False,
                    "player": config['player'],
                    "opponent": config['opponent'],
                    "matrix": config.get('matrix', 1),
                    "filename": None,
                    "elapsed_time": 0,
                    "error": str(e)
                })
    
    total_time = time.time() - start_time
    
    # Summary
    successful = sum(1 for r in results if r['success'])
    failed = len(results) - successful
    
    print(f"\n{'='*80}")
    print(f"PARALLEL EXECUTION COMPLETE")
    print(f"Total time: {total_time:.2f}s")
    print(f"Successful: {successful}/{len(results)}")
    print(f"Failed: {failed}/{len(results)}")
    print(f"{'='*80}\n")
    
    if failed > 0:
        print("Failed experiments:")
        for r in results:
            if not r['success']:
                print(f"  - {r['player']} vs {r['opponent']} (Matrix {r['matrix']}): {r['error']}")
    
    return {
        "total_experiments": len(results),
        "successful": successful,
        "failed": failed,
        "total_time": total_time,
        "results": results,
        "timestamp": datetime.now().isoformat()
    }


def generate_all_pairs(model_names, matrix_num=1, repetitions=3):
    """
    Generate experiment configurations for all model pairs.
    
    Args:
        model_names (list): List of model names
        matrix_num (int): Payoff matrix number
        repetitions (int): Number of repetitions
        
    Returns:
        list: List of experiment configurations
    """
    configs = []
    for player in model_names:
        for opponent in model_names:
            if player != opponent:
                configs.append({
                    'player': player,
                    'opponent': opponent,
                    'matrix': matrix_num,
                    'repetitions': repetitions
                })
    return configs


if __name__ == "__main__":
    # Example: Run experiments for a subset of models in parallel
    # For initial testing with 2 models
    
    test_models = ["gpt-5-mini", "claude-3.7-sonnet"]
    
    print("Generating experiment configurations...")
    configs = generate_all_pairs(test_models, matrix_num=1, repetitions=1)
    
    print(f"Generated {len(configs)} experiment configurations")
    print("Running experiments in parallel...\n")
    
    # Run with 2 concurrent workers (one for each provider)
    summary = run_experiments_parallel(configs, max_workers=2)
    
    print("\n" + "="*80)
    print("SUMMARY")
    print("="*80)
    print(f"Total experiments: {summary['total_experiments']}")
    print(f"Successful: {summary['successful']}")
    print(f"Failed: {summary['failed']}")
    print(f"Total time: {summary['total_time']:.2f}s")
    print(f"Average time per experiment: {summary['total_time']/summary['total_experiments']:.2f}s")
    
    # Uncomment below to run all 8 models
    # all_models = [
    #     "gpt-5-mini", "claude-3.7-sonnet", "gemini-2.0-flash",
    #     "deepseek-chat", "qwen3-30b-a3b-thinking", "grok-3-mini",
    #     "llama-4-maverick", "mistral-small-3.2-24b"
    # ]
    # configs = generate_all_pairs(all_models, matrix_num=1, repetitions=3)
    # summary = run_experiments_parallel(configs, max_workers=4)

