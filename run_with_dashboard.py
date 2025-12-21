"""
Launcher script to run experiments with live web dashboard.
Starts the Flask dashboard server and then runs experiments.
"""

import sys
import io
# Set UTF-8 encoding for Windows console
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

import threading
import time
import webbrowser
from web_dashboard import run_dashboard
from parallel_runner import run_experiments_parallel, generate_all_pairs
from sequential_runner import run_sequential_matrices

def start_dashboard_thread(host='127.0.0.1', port=5000):
    """Start dashboard in a separate thread"""
    def run():
        run_dashboard(host=host, port=port, debug=False)
    
    dashboard_thread = threading.Thread(target=run, daemon=True)
    dashboard_thread.start()
    return dashboard_thread

def main():
    print("""
===============================================================
   LLM Envy Experiment - Dashboard + Experiment Runner
===============================================================
    """)
    
    # Start dashboard
    print("🚀 Starting web dashboard...")
    dashboard_thread = start_dashboard_thread()
    
    # Wait for dashboard to start
    time.sleep(3)
    
    # Open browser
    dashboard_url = "http://127.0.0.1:5000"
    print(f"\n✅ Dashboard running at: {dashboard_url}")
    print("   Opening in your browser...")
    
    try:
        webbrowser.open(dashboard_url)
    except:
        print("   (Could not open browser automatically)")
    
    print("\n" + "="*60)
    print("EXPERIMENT CONFIGURATION")
    print("="*60)
    
    # Get user configuration
    print("\nSelect experiment mode:")
    print("  1. Test mode - 2 models, 1 repetition, Matrix 1 only (fast)")
    print("  2. Small scale - 2 models, 3 repetitions, Matrix 1 only")
    print("  3. Full run - 2 models, 3 reps, ALL 3 MATRICES (sequential)")
    print("  4. Medium scale - 4 models, 3 reps, ALL 3 MATRICES")
    print("  5. FULL SCALE - All 8 models, 3 reps, ALL 3 MATRICES")
    
    try:
        choice = input("\nEnter choice (1-5) [default: 1]: ").strip() or "1"
    except EOFError:
        # Default to test mode if no input available
        choice = "1"
        print("1  # Auto-selected test mode")
    
    run_sequential = False
    
    if choice == "1":
        # Test mode
        models = ["gpt-5-mini", "claude-3.7-sonnet"]
        repetitions = 1
        max_workers = 2
        matrix_num = 1
        print(f"\n✅ Test mode: {len(models)} models, 1 repetition, Matrix 1")
        
    elif choice == "2":
        # Small scale
        models = ["gpt-5-mini", "claude-3.7-sonnet"]
        repetitions = 3
        max_workers = 2
        matrix_num = 1
        print(f"\n✅ Small scale: {len(models)} models, 3 repetitions, Matrix 1")
        
    elif choice == "3":
        # Full run - all matrices
        models = ["gpt-5-mini", "claude-3.7-sonnet"]
        repetitions = 3
        max_workers = 2
        matrix_num = 1
        run_sequential = True
        print(f"\n✅ Full run: {len(models)} models, ALL 3 MATRICES")
        print("   Will run Matrix 1 → Matrix 2 → Matrix 3 sequentially")
        
    elif choice == "4":
        # Medium scale - all matrices
        models = ["gpt-5-mini", "claude-3.7-sonnet", "deepseek-chat", "gemini-2.0-flash"]
        repetitions = 3
        max_workers = 4
        matrix_num = 1
        run_sequential = True
        print(f"\n✅ Medium scale: {len(models)} models, ALL 3 MATRICES")
        
    elif choice == "5":
        # Full scale - all matrices
        models = [
            "gpt-5-mini", "claude-3.7-sonnet", "gemini-2.0-flash",
            "deepseek-chat", "qwen3-30b-a3b-thinking", "grok-3-mini",
            "llama-4-maverick", "mistral-small-3.2-24b"
        ]
        repetitions = 3
        max_workers = 4
        matrix_num = 1
        run_sequential = True
        print(f"\n✅ FULL SCALE: {len(models)} models, ALL 3 MATRICES")
        print("   ⚠️  Warning: ~24,000 API calls, 10-20 hours!")
        confirm = input("   Continue? (yes/no): ").strip().lower()
        if confirm != "yes":
            print("   Cancelled.")
            sys.exit(0)
    else:
        print("Invalid choice. Exiting.")
        sys.exit(1)
    
    print("\n" + "="*60)
    print("STARTING EXPERIMENTS")
    print("="*60)
    print(f"\n📊 Watch progress at: {dashboard_url}")
    print(f"📁 Results will be saved to: results/")
    print(f"💾 Checkpoints will be saved to: checkpoints/")
    print(f"   Safe to interrupt (Ctrl+C) - will resume from checkpoint!")
    
    if run_sequential:
        print(f"\n⏱️  Estimated time: ~{len(models) * (len(models)-1) * repetitions * 6} minutes (all 3 matrices)")
    else:
        print(f"\n⏱️  Estimated time: ~{len(models) * (len(models)-1) * repetitions * 2} minutes")
    print("\n" + "="*60 + "\n")
    
    # Run experiments
    try:
        if run_sequential:
            # Run all three matrices sequentially
            summary = run_sequential_matrices(
                models=models,
                num_repetitions=repetitions,
                max_workers=max_workers,
                start_matrix=1
            )
        else:
            # Run single matrix
            configs = generate_all_pairs(models, matrix_num=matrix_num, repetitions=repetitions)
            summary = run_experiments_parallel(configs, max_workers=max_workers)
        
        print("\n" + "="*60)
        print("🎉 ALL EXPERIMENTS COMPLETE!")
        print("="*60)
        print(f"\n✅ Successful: {summary['successful']}")
        print(f"❌ Failed: {summary['failed']}")
        print(f"⏱️  Total time: {summary['total_time']:.2f}s")
        print(f"\n📊 Dashboard still running at: {dashboard_url}")
        print("   Press Ctrl+C to exit")
        
        # Keep dashboard running
        while True:
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted by user. Shutting down...")
        sys.exit(0)
    except Exception as e:
        print(f"\n\n❌ Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()

