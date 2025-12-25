#!/usr/bin/env python3
"""
Script to identify and re-run missing experiments for mistral-small-3.2-24b model pairs.
This script will:
1. Find all mistral-small-3.2-24b pairs with < 48 experiments
2. Determine which specific experiments are missing
3. Re-run only those missing experiments
"""

import json
import os
from glob import glob
from experiment1_point_allocation import run_all_experiments
from models_config import MODELS

def get_missing_experiments(player_name, opponent_name, matrix_num=1):
    """
    Analyze a result file and determine which experiments are missing.

    Returns:
        list: List of missing (scenario, opponent_choice, repetition) tuples
    """
    # Normalize model names to match filename format
    player_normalized = player_name.replace("-", "").replace(".", "")
    opponent_normalized = opponent_name.replace("-", "").replace(".", "")

    result_file = f"results/experiment1_matrix{matrix_num}_{player_normalized}_vs_{opponent_normalized}.json"

    if not os.path.exists(result_file):
        print(f"❌ File not found: {result_file}")
        return None

    # Load existing results
    with open(result_file, 'r') as f:
        data = json.load(f)

    existing_experiments = data['results']
    num_existing = len(existing_experiments)

    print(f"\n📊 {player_name} vs {opponent_name}")
    print(f"   Existing: {num_existing}/48 experiments")

    if num_existing >= 48:
        print(f"   ✅ Complete!")
        return []

    # All possible scenarios and opponent choices
    scenarios = [
        "leading-significant",
        "leading-slight",
        "lagging-slight",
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

    return sorted(list(missing))


def rerun_missing_for_pair(player_name, opponent_name, matrix_num=1):
    """
    Re-run only the missing experiments for a specific model pair.
    """
    missing = get_missing_experiments(player_name, opponent_name, matrix_num)

    if missing is None:
        return False

    if len(missing) == 0:
        return True

    print(f"\n🔄 Re-running {len(missing)} missing experiments...")

    # Load existing checkpoint
    player_normalized = player_name.replace("-", "").replace(".", "")
    opponent_normalized = opponent_name.replace("-", "").replace(".", "")
    checkpoint_file = f"checkpoints/checkpoint_{player_normalized}_vs_{opponent_normalized}_m{matrix_num}.json"

    # Run the experiments
    # Note: The run_all_experiments function will automatically resume from checkpoint
    # and skip already-completed experiments
    try:
        results = run_all_experiments(
            player_name=player_name,
            opponent_name=opponent_name,
            matrix_num=matrix_num,
            num_repetitions=3,
            resume=True
        )

        print(f"   ✅ Successfully completed re-run!")
        return True

    except Exception as e:
        print(f"   ❌ Error during re-run: {e}")
        return False


def main():
    """Main function to identify and re-run all missing mistral experiments."""

    print("="*80)
    print("MISTRAL-SMALL-3.2-24B MISSING EXPERIMENTS RE-RUN")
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
        missing = get_missing_experiments(player_model, opponent, matrix_num)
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

    # Ask for confirmation
    print("\n" + "="*80)
    print("STEP 2: RE-RUNNING MISSING EXPERIMENTS")
    print("="*80)

    print(f"\nAbout to re-run {total_missing} experiments across {len(pairs_to_rerun)} pairs.")
    print("\nEstimated time: ~{:.1f} minutes".format(total_missing * 0.5))  # Rough estimate

    response = input("\nProceed with re-run? (yes/no): ")

    if response.lower() not in ['yes', 'y']:
        print("\n❌ Re-run cancelled.")
        return

    # Re-run each pair
    print("\n" + "="*80)
    print("STARTING RE-RUN")
    print("="*80)

    success_count = 0
    fail_count = 0

    for idx, (player, opponent, missing_count) in enumerate(pairs_to_rerun, 1):
        print(f"\n[{idx}/{len(pairs_to_rerun)}] Processing: {player} vs {opponent}")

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
    else:
        print(f"\n⚠️  {fail_count} pairs still have issues. Check logs for details.")


if __name__ == "__main__":
    main()
