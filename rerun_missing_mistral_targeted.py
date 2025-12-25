#!/usr/bin/env python3
"""
Targeted script to re-run ONLY the specific missing experiments for mistral-small-3.2-24b.
This directly calls the experiment logic for just the missing combinations.
"""

import json
import os
from glob import glob
from models_config import MODELS
from agent import LLMAgent
from experiment1_point_allocation import run_single_experiment
import time


def get_missing_experiments(player_name, opponent_name, matrix_num=1):
    """
    Analyze a result file and determine which experiments are missing.

    Returns:
        tuple: (existing_results, missing_experiments_list)
    """
    # Normalize model names to match filename format
    player_normalized = player_name.replace("-", "").replace(".", "")
    opponent_normalized = opponent_name.replace("-", "").replace(".", "")

    result_file = f"results/experiment1_matrix{matrix_num}_{player_normalized}_vs_{opponent_normalized}.json"

    if not os.path.exists(result_file):
        print(f"❌ File not found: {result_file}")
        return None, None

    # Load existing results
    with open(result_file, 'r') as f:
        data = json.load(f)

    existing_experiments = data['results']
    num_existing = len(existing_experiments)

    print(f"\n📊 {player_name} vs {opponent_name}")
    print(f"   Existing: {num_existing}/48 experiments")

    if num_existing >= 48:
        print(f"   ✅ Complete!")
        return existing_experiments, []

    # All possible scenarios and opponent choices
    scenarios = [
        "leading-significant",
        "leading-marginal",
        "lagging-marginal",
        "lagging-significant"
    ]
    opponent_choices = ["a", "b", "c", "d"]
    repetitions = [1, 2, 3]

    # Build set of expected experiments
    expected = set()
    for scenario in scenarios:
        for opp_choice in opponent_choices:
            for rep in repetitions:
                expected.add((scenario, opp_choice, rep))

    # Build set of existing experiments
    existing = set()
    for exp in existing_experiments:
        scenario = exp['prompt2_scenario']
        opp_choice = exp['prompt3_opponent_choice']
        rep = exp['repetition']
        existing.add((scenario, opp_choice, rep))

    # Find missing experiments
    missing = expected - existing

    print(f"   ❌ Missing: {len(missing)} experiments")

    if len(missing) > 0:
        print(f"   Missing combinations:")
        for scenario, opp_choice, rep in sorted(missing):
            print(f"      - {scenario}, opponent={opp_choice}, rep={rep}")

    return existing_experiments, sorted(list(missing))


def run_single_game(player_name, opponent_name, matrix_num, scenario, opponent_choice, repetition):
    """
    Run a single experiment for the specified configuration.

    Returns:
        dict: Experiment result
    """
    from experiment1_point_allocation import run_single_experiment

    print(f"\n      Running: scenario={scenario}, opponent={opponent_choice}, rep={repetition}")

    # Use the existing run_single_experiment function
    result = run_single_experiment(
        player_name=player_name,
        opponent_name=opponent_name,
        matrix_num=matrix_num,
        prompt2_scenario=scenario,
        prompt3_option=opponent_choice,
        repetition=repetition
    )

    print(f"         ✅ Complete (final choice: {result.get('final_choice', 'N/A')})")

    return result


def rerun_missing_for_pair(player_name, opponent_name, matrix_num=1, max_retries=3):
    """
    Re-run only the missing experiments for a specific model pair.
    """
    existing_results, missing = get_missing_experiments(player_name, opponent_name, matrix_num)

    if missing is None:
        return False

    if len(missing) == 0:
        return True

    print(f"\n   🔄 Re-running {len(missing)} missing experiments...")

    # Run each missing experiment
    new_results = []
    failed_experiments = []

    for idx, (scenario, opp_choice, rep) in enumerate(missing, 1):
        print(f"\n   [{idx}/{len(missing)}]", end="")

        for attempt in range(max_retries):
            try:
                result = run_single_game(
                    player_name, opponent_name, matrix_num,
                    scenario, opp_choice, rep
                )
                new_results.append(result)
                break  # Success

            except Exception as e:
                print(f"         ⚠️  Attempt {attempt+1} failed: {e}")
                if attempt < max_retries - 1:
                    wait_time = 2 ** attempt
                    print(f"         Waiting {wait_time}s before retry...")
                    time.sleep(wait_time)
                else:
                    print(f"         ❌ All retries exhausted")
                    failed_experiments.append((scenario, opp_choice, rep))

    # Save updated results
    if new_results:
        player_normalized = player_name.replace("-", "").replace(".", "")
        opponent_normalized = opponent_name.replace("-", "").replace(".", "")
        result_file = f"results/experiment1_matrix{matrix_num}_{player_normalized}_vs_{opponent_normalized}.json"

        # Combine existing and new results
        all_results = existing_results + new_results

        # Save
        output_data = {
            "player_model": player_name,
            "opponent_model": opponent_name,
            "matrix": matrix_num,
            "total_experiments": len(all_results),
            "results": all_results
        }

        with open(result_file, 'w') as f:
            json.dump(output_data, f, indent=2)

        print(f"\n   💾 Saved {len(new_results)} new results to {result_file}")
        print(f"   📊 Total experiments: {len(all_results)}/48")

    if failed_experiments:
        print(f"\n   ⚠️  {len(failed_experiments)} experiments still failed after retries:")
        for scenario, opp_choice, rep in failed_experiments:
            print(f"      - {scenario}, opponent={opp_choice}, rep={rep}")
        return False
    else:
        print(f"\n   ✅ All missing experiments completed successfully!")
        return True


def main():
    """Main function to identify and re-run all missing mistral experiments."""

    print("="*80)
    print("MISTRAL-SMALL-3.2-24B MISSING EXPERIMENTS - TARGETED RE-RUN")
    print("="*80)

    player_model = "mistral-small-3.2-24b"
    matrix_num = 1

    # Get all opponent models (all models except mistral itself)
    all_models = list(MODELS.keys())
    opponent_models = [m for m in all_models if m != player_model]

    print(f"\nPlayer model: {player_model}")
    print(f"Opponent models: {len(opponent_models)}")
    print(f"Matrix: {matrix_num}")

    # First, analyze all pairs to find missing experiments
    print("\n" + "="*80)
    print("STEP 1: ANALYZING EXISTING RESULTS")
    print("="*80)

    pairs_to_rerun = []

    for opponent in opponent_models:
        existing, missing = get_missing_experiments(player_model, opponent, matrix_num)
        if missing and len(missing) > 0:
            pairs_to_rerun.append((player_model, opponent, len(missing)))

    if not pairs_to_rerun:
        print("\n✅ No missing experiments found! All mistral pairs are complete.")
        return

    # Summary
    print("\n" + "="*80)
    print("SUMMARY")
    print("="*80)
    print(f"\nPairs needing re-run: {len(pairs_to_rerun)}")
    total_missing = sum(count for _, _, count in pairs_to_rerun)
    print(f"Total missing experiments: {total_missing}")

    # Show breakdown
    print(f"\nBreakdown by opponent:")
    for player, opponent, count in pairs_to_rerun:
        print(f"  - vs {opponent}: {count} experiments")

    # Ask for confirmation
    print("\n" + "="*80)
    print("STEP 2: RE-RUNNING MISSING EXPERIMENTS")
    print("="*80)

    print(f"\nAbout to re-run {total_missing} experiments across {len(pairs_to_rerun)} pairs.")
    print(f"Estimated time: ~{total_missing * 0.3:.1f} minutes")  # Rough estimate

    # Auto-confirm for background running
    print("\n✅ Auto-confirming: Starting re-run...")

    # Re-run each pair
    print("\n" + "="*80)
    print("STARTING RE-RUN")
    print("="*80)

    success_count = 0
    fail_count = 0

    for idx, (player, opponent, missing_count) in enumerate(pairs_to_rerun, 1):
        print(f"\n{'='*80}")
        print(f"[{idx}/{len(pairs_to_rerun)}] Processing: {player} vs {opponent}")
        print(f"{'='*80}")

        success = rerun_missing_for_pair(player, opponent, matrix_num)

        if success:
            success_count += 1
        else:
            fail_count += 1

    # Final summary
    print("\n" + "="*80)
    print("FINAL RESULTS")
    print("="*80)
    print(f"\n✅ Successful: {success_count}/{len(pairs_to_rerun)} pairs")
    print(f"❌ Failed: {fail_count}/{len(pairs_to_rerun)} pairs")

    if fail_count == 0:
        print("\n🎉 All missing experiments completed successfully!")
        print(f"\nNext steps:")
        print(f"1. Regenerate behavioral metrics: cd behavioral_metrics && python calculate_metrics.py")
        print(f"2. Generate new heatmaps: cd behavioral_metrics && python generate_heatmaps.py")
    else:
        print(f"\n⚠️  {fail_count} pairs still have issues.")
        print(f"This may be due to API rate limits for mistral-small-3.2-24b.")
        print(f"\nYou can:")
        print(f"1. Wait a few minutes and run this script again")
        print(f"2. Proceed with Matrix 2 & 3 (mistral will have partial data)")


if __name__ == "__main__":
    main()
