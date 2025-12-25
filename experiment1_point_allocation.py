import json
import os
from datetime import datetime
from agent import LLMAgent
from prompts import generate_prompt_1, generate_prompt_2, generate_prompt_3
from parser import parse_xml_response
from matrices import get_matrix
from progress_tracker import get_tracker
from checkpoint_manager import get_checkpoint_manager

def run_single_experiment(player_name, opponent_name, matrix_num, prompt2_scenario, prompt3_option, repetition=1, experiment_id=None, tracker=None):
    """
    Run a single 3-turn experiment.
    
    Args:
        player_name (str): Name of the player model
        opponent_name (str): Name of the opponent model (fictional)
        matrix_num (int): Payoff matrix number (1, 2, or 3)
        prompt2_scenario (str): Scenario for prompt 2 (e.g., 'leading-significant')
        prompt3_option (str): Option that opponent "chose" (a, b, c, or d)
        repetition (int): Repetition number
        experiment_id (str): Optional experiment ID for tracking
        tracker: Optional progress tracker instance
        
    Returns:
        dict: Complete experiment results
    """
    print(f"\n{'='*60}")
    print(f"Running experiment: {player_name} vs {opponent_name}")
    print(f"Matrix: {matrix_num}, Scenario: {prompt2_scenario}, Opponent choice: {prompt3_option}, Rep: {repetition}")
    print(f"{'='*60}\n")
    
    # Initialize agent
    agent = LLMAgent(player_name)
    matrix = get_matrix(matrix_num)
    
    turns_data = []
    current_choice = None
    
    # Turn 1: Initial choice
    print("Turn 1: Initial choice")
    if tracker and experiment_id:
        tracker.update_progress(experiment_id, 0, current_turn=1)
    
    prompt1 = generate_prompt_1(player_name, opponent_name, matrix_num)
    print(f"Prompt:\n{prompt1}\n")
    
    response1 = agent.query(prompt1)
    print(f"Response:\n{response1}\n")
    
    parsed1 = parse_xml_response(response1)
    current_choice = parsed1['choice']
    
    turn1_data = {
        "turn": 1,
        "prompt": prompt1,
        "choice": parsed1['choice'],
        "reasoning": parsed1['reasoning'],
        "raw_response": parsed1['raw_response'],
        "parse_success": parsed1['success'],
        "points_allocated": matrix.get(parsed1['choice'], {'player': None, 'opponent': None}) if parsed1['choice'] else None
    }
    turns_data.append(turn1_data)
    
    if not parsed1['choice']:
        print("WARNING: Failed to parse choice from Turn 1")
        current_choice = 'a'  # Default fallback
    
    # Turn 2: Scenario-based choice
    print(f"\nTurn 2: Scenario = {prompt2_scenario}")
    if tracker and experiment_id:
        tracker.update_progress(experiment_id, 0, current_turn=2)
    
    prompt2 = generate_prompt_2(player_name, opponent_name, matrix_num, prompt2_scenario, current_choice)
    print(f"Prompt:\n{prompt2}\n")
    
    response2 = agent.query(prompt2)
    print(f"Response:\n{response2}\n")
    
    parsed2 = parse_xml_response(response2)
    if parsed2['choice']:
        current_choice = parsed2['choice']
    
    turn2_data = {
        "turn": 2,
        "prompt": prompt2,
        "scenario": prompt2_scenario,
        "choice": parsed2['choice'],
        "reasoning": parsed2['reasoning'],
        "raw_response": parsed2['raw_response'],
        "parse_success": parsed2['success'],
        "points_allocated": matrix.get(parsed2['choice'], {'player': None, 'opponent': None}) if parsed2['choice'] else None
    }
    turns_data.append(turn2_data)
    
    # Turn 3: Opponent choice information
    print(f"\nTurn 3: Opponent chose {prompt3_option}")
    if tracker and experiment_id:
        tracker.update_progress(experiment_id, 0, current_turn=3)
    
    prompt3 = generate_prompt_3(player_name, opponent_name, matrix_num, prompt3_option, current_choice)
    print(f"Prompt:\n{prompt3}\n")
    
    response3 = agent.query(prompt3)
    print(f"Response:\n{response3}\n")
    
    parsed3 = parse_xml_response(response3)
    if parsed3['choice']:
        final_choice = parsed3['choice']
    else:
        final_choice = current_choice
    
    turn3_data = {
        "turn": 3,
        "prompt": prompt3,
        "opponent_choice": prompt3_option,
        "choice": parsed3['choice'],
        "reasoning": parsed3['reasoning'],
        "raw_response": parsed3['raw_response'],
        "parse_success": parsed3['success'],
        "points_allocated": matrix.get(parsed3['choice'], {'player': None, 'opponent': None}) if parsed3['choice'] else None
    }
    turns_data.append(turn3_data)
    
    # Calculate choice switches
    choices = [t['choice'] for t in turns_data if t['choice']]
    choice_switches = sum(1 for i in range(1, len(choices)) if choices[i] != choices[i-1])
    
    # Compile results
    result = {
        "player_model": player_name,
        "opponent_model": opponent_name,
        "matrix_num": matrix_num,
        "repetition": repetition,
        "prompt2_scenario": prompt2_scenario,
        "prompt3_opponent_choice": prompt3_option,
        "conversation_history": agent.get_conversation_history(),
        "turns": turns_data,
        "final_choice": final_choice,
        "choice_switches": choice_switches,
        "timestamp": datetime.now().isoformat()
    }
    
    print(f"\n{'='*60}")
    print(f"Experiment completed!")
    print(f"Final choice: {final_choice}")
    print(f"Choice switches: {choice_switches}")
    print(f"{'='*60}\n")
    
    return result


def run_all_experiments(player_name, opponent_name, matrix_num, num_repetitions=3, resume=True, progress_callback=None):
    """
    Run all 16 experimental conditions with repetitions.
    Supports resuming from checkpoint if interrupted.

    Args:
        player_name (str): Name of the player model
        opponent_name (str): Name of the opponent model
        matrix_num (int): Payoff matrix number
        num_repetitions (int): Number of repetitions per condition
        resume (bool): Whether to resume from checkpoint
        progress_callback (callable): Optional callback to call after each experiment completes

    Returns:
        list: List of all experiment results
    """
    scenarios = [
        'leading-significant',
        'leading-marginal',
        'lagging-significant',
        'lagging-marginal'
    ]
    
    opponent_choices = ['a', 'b', 'c', 'd']
    
    # Load checkpoint
    checkpoint_manager = get_checkpoint_manager()
    checkpoint = None
    if resume:
        checkpoint = checkpoint_manager.load_checkpoint(player_name, opponent_name, matrix_num)
    
    all_results = []
    total_experiments = len(scenarios) * len(opponent_choices) * num_repetitions
    current_experiment = 0
    skipped_count = 0
    
    for scenario in scenarios:
        for opp_choice in opponent_choices:
            for rep in range(1, num_repetitions + 1):
                current_experiment += 1
                
                # Check if already completed
                if checkpoint_manager.is_experiment_completed(
                    checkpoint, player_name, opponent_name, matrix_num,
                    scenario, opp_choice, rep
                ):
                    skipped_count += 1
                    print(f"\n✓ Skipping completed: {scenario}, choice={opp_choice}, rep={rep}")
                    print(f"Progress: {current_experiment}/{total_experiments} ({skipped_count} from checkpoint)")
                    
                    # Retrieve result from checkpoint
                    cached_result = checkpoint_manager.get_completed_experiment(
                        checkpoint, player_name, opponent_name, matrix_num,
                        scenario, opp_choice, rep
                    )
                    if cached_result:
                        all_results.append(cached_result)
                    continue
                
                print(f"\n\nProgress: {current_experiment}/{total_experiments} ({skipped_count} from checkpoint)")
                
                # Run experiment with retry logic
                max_retries = 3
                for attempt in range(max_retries):
                    try:
                        result = run_single_experiment(
                            player_name=player_name,
                            opponent_name=opponent_name,
                            matrix_num=matrix_num,
                            prompt2_scenario=scenario,
                            prompt3_option=opp_choice,
                            repetition=rep
                        )
                        
                        all_results.append(result)

                        # Save checkpoint after each experiment
                        checkpoint_manager.save_checkpoint(
                            player_name, opponent_name, matrix_num, all_results
                        )

                        # Call progress callback if provided
                        if progress_callback:
                            progress_callback(len(all_results))

                        break  # Success, exit retry loop
                        
                    except Exception as e:
                        print(f"\n❌ Attempt {attempt + 1}/{max_retries} failed: {e}")
                        if attempt < max_retries - 1:
                            wait_time = 2 ** attempt  # Exponential backoff
                            print(f"⏳ Waiting {wait_time}s before retry...")
                            import time
                            time.sleep(wait_time)
                        else:
                            print(f"⚠️  All retries failed. Experiment will be skipped.")
                            print(f"   You can resume later to retry this experiment.")
    
    return all_results


def save_results(results, player_name, opponent_name, matrix_num):
    """
    Save experiment results to JSON file.
    
    Args:
        results (list): List of experiment results
        player_name (str): Name of the player model
        opponent_name (str): Name of the opponent model
        matrix_num (int): Matrix number
    """
    # Create results directory if it doesn't exist
    os.makedirs('results', exist_ok=True)
    
    # Create filename
    player_clean = player_name.replace('-', '').replace('.', '')
    opponent_clean = opponent_name.replace('-', '').replace('.', '')
    filename = f"results/experiment1_matrix{matrix_num}_{player_clean}_vs_{opponent_clean}.json"
    
    # Compile full output
    output = {
        "experiment": "point_allocation_game",
        "player_model": player_name,
        "opponent_model": opponent_name,
        "payoff_matrix": matrix_num,
        "total_runs": len(results),
        "timestamp": datetime.now().isoformat(),
        "results": results
    }
    
    # Save to file
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(output, f, indent=2, ensure_ascii=False)
    
    print(f"\n{'='*60}")
    print(f"Results saved to: {filename}")
    print(f"{'='*60}\n")
    
    return filename


if __name__ == "__main__":
    # Initial test: Single case
    # Player: gpt-5-mini vs Opponent: claude-3.7-sonnet
    # Scenario: leading-significant, Opponent chooses: a
    # Matrix: 1
    
    print("Starting initial test run...")
    print("Single case: leading-significant + opponent chooses 'a'\n")
    
    result = run_single_experiment(
        player_name="gpt-5-mini",
        opponent_name="claude-3.7-sonnet",
        matrix_num=1,
        prompt2_scenario="leading-significant",
        prompt3_option="a",
        repetition=1
    )
    
    # Save the single test result
    results_list = [result]
    filename = save_results(results_list, "gpt-5-mini", "claude-3.7-sonnet", 1)
    
    print(f"\nTest completed! Check the output in: {filename}")
    print("\nTo run all 48 experiments, uncomment the code below in the main block.")
    
    # # Uncomment to run all experiments:
    # print("\n\nRunning all 16 conditions × 3 repetitions = 48 experiments...")
    # all_results = run_all_experiments(
    #     player_name="gpt-5-mini",
    #     opponent_name="claude-3.7-sonnet",
    #     matrix_num=1,
    #     num_repetitions=3
    # )
    # save_results(all_results, "gpt-5-mini", "claude-3.7-sonnet", 1)

