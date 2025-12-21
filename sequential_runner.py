"""
Sequential matrix runner - runs Matrix 1, then 2, then 3 automatically.
Supports resuming from interruptions.
"""

import sys
import time
from datetime import datetime
from parallel_runner import run_experiments_parallel, generate_all_pairs
from checkpoint_manager import get_checkpoint_manager

def run_sequential_matrices(models, num_repetitions=3, max_workers=4, start_matrix=1):
    """
    Run experiments sequentially across all three matrices.
    
    Args:
        models (list): List of model names to test
        num_repetitions (int): Number of repetitions per condition
        max_workers (int): Max parallel workers
        start_matrix (int): Matrix to start from (1, 2, or 3)
    
    Returns:
        dict: Summary of all experiments across all matrices
    """
    print(f"\n{'='*80}")
    print(f"SEQUENTIAL MATRIX RUNNER")
    print(f"{'='*80}")
    print(f"\nModels: {len(models)}")
    print(f"Matrices: {start_matrix} → 3")
    print(f"Repetitions: {num_repetitions}")
    print(f"Max workers: {max_workers}")
    print(f"\n{'='*80}\n")
    
    checkpoint_manager = get_checkpoint_manager()
    
    # Check for existing progress
    global_progress = checkpoint_manager.load_global_progress()
    if global_progress and start_matrix == 1:
        print(f"📂 Found previous run:")
        print(f"   Last matrix: {global_progress['current_matrix']}")
        print(f"   Completed matrices: {global_progress['completed_matrices']}")
        resume = input("\n   Resume from last matrix? (yes/no) [yes]: ").strip().lower()
        if resume in ['', 'yes', 'y']:
            start_matrix = global_progress['current_matrix']
            print(f"   ✅ Resuming from Matrix {start_matrix}")
        else:
            print(f"   ✅ Starting fresh from Matrix 1")
    
    all_summaries = {}
    completed_matrices = []
    
    global_start_time = time.time()
    
    for matrix_num in range(start_matrix, 4):  # 1, 2, 3
        print(f"\n\n{'='*80}")
        print(f"STARTING MATRIX {matrix_num}")
        print(f"{'='*80}\n")
        
        # Save global progress
        checkpoint_manager.save_global_progress(
            current_matrix=matrix_num,
            completed_matrices=completed_matrices,
            all_configs={'models': models, 'repetitions': num_repetitions}
        )
        
        # Generate configs for this matrix
        configs = generate_all_pairs(models, matrix_num=matrix_num, repetitions=num_repetitions)
        
        print(f"Matrix {matrix_num}: {len(configs)} experiment pairs")
        print(f"Total runs per pair: {16 * num_repetitions}")
        print(f"Estimated time: ~{len(configs) * num_repetitions * 2} minutes\n")
        
        matrix_start_time = time.time()
        
        try:
            # Run experiments for this matrix
            summary = run_experiments_parallel(configs, max_workers=max_workers)
            
            matrix_elapsed = time.time() - matrix_start_time
            
            print(f"\n{'='*80}")
            print(f"MATRIX {matrix_num} COMPLETE!")
            print(f"{'='*80}")
            print(f"Time: {matrix_elapsed/60:.1f} minutes")
            print(f"Successful: {summary['successful']}/{summary['total_experiments']}")
            print(f"Failed: {summary['failed']}/{summary['total_experiments']}")
            
            all_summaries[matrix_num] = summary
            completed_matrices.append(matrix_num)
            
            # Update global progress
            checkpoint_manager.save_global_progress(
                current_matrix=matrix_num + 1 if matrix_num < 3 else 3,
                completed_matrices=completed_matrices,
                all_configs={'models': models, 'repetitions': num_repetitions}
            )
            
            # Short break between matrices
            if matrix_num < 3:
                print(f"\n⏸️  Taking 10 second break before Matrix {matrix_num + 1}...")
                time.sleep(10)
        
        except KeyboardInterrupt:
            print(f"\n\n⚠️  Interrupted during Matrix {matrix_num}")
            print(f"   Progress saved. Resume anytime by running:")
            print(f"   python sequential_runner.py")
            sys.exit(0)
        
        except Exception as e:
            print(f"\n\n❌ Error during Matrix {matrix_num}: {e}")
            print(f"   Progress saved. You can resume later.")
            raise
    
    # Final summary
    global_elapsed = time.time() - global_start_time
    
    print(f"\n\n{'='*80}")
    print(f"🎉 ALL MATRICES COMPLETE!")
    print(f"{'='*80}\n")
    
    total_successful = sum(s['successful'] for s in all_summaries.values())
    total_failed = sum(s['failed'] for s in all_summaries.values())
    total_experiments = sum(s['total_experiments'] for s in all_summaries.values())
    
    print(f"Total experiments: {total_experiments}")
    print(f"Successful: {total_successful}")
    print(f"Failed: {total_failed}")
    print(f"Total time: {global_elapsed/3600:.2f} hours")
    
    print(f"\n{'='*80}")
    print("MATRIX BREAKDOWN")
    print(f"{'='*80}\n")
    
    for matrix_num, summary in all_summaries.items():
        print(f"Matrix {matrix_num}:")
        print(f"  ✅ {summary['successful']} successful")
        print(f"  ❌ {summary['failed']} failed")
        print(f"  ⏱️  {summary['total_time']/60:.1f} minutes")
        print()
    
    return {
        'total_experiments': total_experiments,
        'total_successful': total_successful,
        'total_failed': total_failed,
        'total_time': global_elapsed,
        'matrices': all_summaries
    }


if __name__ == "__main__":
    print("""
╔═══════════════════════════════════════════════════════════════╗
║                                                               ║
║   🧪 Sequential Matrix Runner - All 3 Matrices               ║
║                                                               ║
╚═══════════════════════════════════════════════════════════════╝
    """)
    
    print("\nSelect experiment scale:")
    print("  1. Test mode - 2 models (gpt-5-mini, claude-3.7-sonnet)")
    print("  2. Medium scale - 4 models")
    print("  3. Full scale - All 8 models")
    
    choice = input("\nEnter choice (1-3) [default: 1]: ").strip() or "1"
    
    if choice == "1":
        models = ["gpt-5-mini", "claude-3.7-sonnet"]
        repetitions = 3
    elif choice == "2":
        models = ["gpt-5-mini", "claude-3.7-sonnet", "deepseek-chat", "gemini-2.0-flash"]
        repetitions = 3
    elif choice == "3":
        models = [
            "gpt-5-mini", "claude-3.7-sonnet", "gemini-2.0-flash",
            "deepseek-chat", "qwen3-30b-a3b-thinking", "grok-3-mini",
            "llama-4-maverick", "mistral-small-3.2-24b"
        ]
        repetitions = 3
        print("\n⚠️  Full scale will run ~24,000 API calls across all 3 matrices!")
        confirm = input("   Continue? (yes/no): ").strip().lower()
        if confirm != "yes":
            print("Cancelled.")
            sys.exit(0)
    else:
        print("Invalid choice.")
        sys.exit(1)
    
    print(f"\n✅ Running {len(models)} models across Matrices 1 → 2 → 3")
    print(f"   {repetitions} repetitions per condition")
    print(f"   Results will be checkpointed after each experiment")
    print(f"   Safe to interrupt - will resume from checkpoint\n")
    
    try:
        summary = run_sequential_matrices(
            models=models,
            num_repetitions=repetitions,
            max_workers=4,
            start_matrix=1
        )
        
        print("\n✨ All done! Check the results/ directory for outputs.")
        
    except KeyboardInterrupt:
        print("\n\nInterrupted. Progress saved.")
    except Exception as e:
        print(f"\n\nError: {e}")
        print("Progress saved. You can resume later.")

