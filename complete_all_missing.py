#!/usr/bin/env python3
"""
Complete ALL missing experiments across all matrices.
Identifies incomplete pairs and runs only the missing experiments with progress tracking.
"""

import json
import os
from glob import glob
from experiment1_point_allocation import run_single_experiment
import time

def get_missing_experiments(player_name, opponent_name, matrix_num):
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

    if num_existing >= 48:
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

    return existing_experiments, sorted(list(missing))


def rerun_missing_for_pair(player_name, opponent_name, matrix_num, max_retries=3):
    """
    Re-run only the missing experiments for a specific model pair.
    """
    existing_results, missing = get_missing_experiments(player_name, opponent_name, matrix_num)

    if missing is None:
        return False

    if len(missing) == 0:
        return True

    print(f"   🔄 Re-running {len(missing)} missing experiments...")

    # Run each missing experiment
    new_results = []
    failed_experiments = []

    for idx, (scenario, opp_choice, rep) in enumerate(missing, 1):
        print(f"   [{idx}/{len(missing)}] scenario={scenario}, opponent={opp_choice}, rep={rep}", end=" ")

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
                new_results.append(result)
                print(f"✅")
                break  # Success

            except Exception as e:
                if attempt < max_retries - 1:
                    wait_time = 2 ** attempt
                    print(f"⚠️  Retry {attempt+1}/{max_retries} (waiting {wait_time}s)...", end=" ")
                    time.sleep(wait_time)
                else:
                    print(f"❌ Failed after {max_retries} attempts: {str(e)[:50]}")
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

        print(f"   💾 Saved {len(new_results)} new results ({len(all_results)}/48 total)")

    if failed_experiments:
        print(f"   ⚠️  {len(failed_experiments)} experiments still failed")
        return False
    else:
        return True


def main():
    """Main function to identify and complete all missing experiments."""

    print("=" * 80)
    print("COMPLETE ALL MISSING EXPERIMENTS - ALL MATRICES")
    print("=" * 80)

    # Find all incomplete pairs
    incomplete_pairs = []

    for matrix in [1, 2, 3]:
        files = glob(f'results/experiment1_matrix{matrix}_*.json')

        for filepath in files:
            with open(filepath) as f:
                data = json.load(f)

            player = data.get('player_model', 'unknown')
            opponent = data.get('opponent_model', 'unknown')
            count = len(data.get('results', []))

            if count < 48:
                missing = 48 - count
                incomplete_pairs.append({
                    'matrix': matrix,
                    'player': player,
                    'opponent': opponent,
                    'current': count,
                    'missing': missing
                })

    if not incomplete_pairs:
        print("\n✅ No incomplete pairs found! All experiments are complete.")
        return

    # Summary
    print(f"\n📊 Found {len(incomplete_pairs)} incomplete pairs")
    total_missing = sum(p['missing'] for p in incomplete_pairs)
    print(f"📊 Total missing experiments: {total_missing}")

    # Group by matrix
    for matrix in [1, 2, 3]:
        matrix_incomplete = [p for p in incomplete_pairs if p['matrix'] == matrix]
        if matrix_incomplete:
            print(f"\nMatrix {matrix}: {len(matrix_incomplete)} incomplete pairs")
            for pair in matrix_incomplete:
                print(f"  {pair['player']:30s} vs {pair['opponent']:30s} = {pair['current']:2d}/48 ({pair['missing']:2d} missing)")

    # Estimated time
    avg_time_per_exp = 20  # seconds
    estimated_minutes = (total_missing * avg_time_per_exp) / 60
    print(f"\n⏱️  Estimated time: ~{estimated_minutes:.0f} minutes ({estimated_minutes/60:.1f} hours)")

    # Auto-confirm
    print("\n✅ Starting completion run...\n")

    # Process each incomplete pair
    print("=" * 80)
    print("RUNNING MISSING EXPERIMENTS")
    print("=" * 80)

    success_count = 0
    fail_count = 0

    for idx, pair in enumerate(incomplete_pairs, 1):
        print(f"\n[{idx}/{len(incomplete_pairs)}] Matrix {pair['matrix']}: {pair['player']} vs {pair['opponent']}")
        print(f"   Current: {pair['current']}/48, Missing: {pair['missing']}")

        success = rerun_missing_for_pair(
            pair['player'],
            pair['opponent'],
            pair['matrix']
        )

        if success:
            success_count += 1
        else:
            fail_count += 1

    # Final summary
    print("\n" + "=" * 80)
    print("FINAL RESULTS")
    print("=" * 80)
    print(f"✅ Successful: {success_count}/{len(incomplete_pairs)} pairs")
    print(f"❌ Failed: {fail_count}/{len(incomplete_pairs)} pairs")

    if fail_count == 0:
        print("\n🎉 All missing experiments completed successfully!")
        print("\nNext steps:")
        print("1. Verify completion: Check that all pairs now have 48/48 experiments")
        print("2. Regenerate behavioral metrics: cd behavioral_metrics && python calculate_metrics.py")
        print("3. Generate fresh heatmaps: cd behavioral_metrics && python generate_heatmaps.py")
    else:
        print(f"\n⚠️  {fail_count} pairs still have issues (likely API rate limits)")
        print("\nYou can:")
        print("1. Wait a few minutes and run this script again")
        print("2. Check the dashboard for current progress")


if __name__ == "__main__":
    main()
