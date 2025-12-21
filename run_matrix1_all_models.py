"""
Run Matrix 1 experiments for all 8 models with live dashboard.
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
   LLM Envy Experiment - Matrix 1 - All 8 Models
===============================================================
    """)
    
    # Start dashboard
    print("Starting web dashboard...")
    dashboard_thread = start_dashboard_thread()
    
    # Wait for dashboard to start
    time.sleep(3)
    
    # Open browser
    dashboard_url = "http://127.0.0.1:5000"
    print(f"\nDashboard running at: {dashboard_url}")
    print("Opening in your browser...")
    
    try:
        webbrowser.open(dashboard_url)
    except:
        print("(Could not open browser automatically)")
    
    # All 8 models
    models = [
        "gpt-5-mini", "claude-3.7-sonnet", "gemini-2.0-flash",
        "deepseek-chat", "qwen3-30b-a3b-thinking", "grok-3-mini",
        "llama-4-maverick", "mistral-small-3.2-24b"
    ]
    
    matrix_num = 1
    repetitions = 3
    max_workers = 4
    
    print("\n" + "="*60)
    print("EXPERIMENT CONFIGURATION")
    print("="*60)
    print(f"\nModels: {len(models)} (all configured models)")
    print(f"Matrix: {matrix_num}")
    print(f"Repetitions: {repetitions}")
    print(f"Max parallel workers: {max_workers}")
    print(f"\nTotal experiment pairs: {len(models) * (len(models) - 1)}")
    print(f"Runs per pair: 16 conditions × {repetitions} reps = {16 * repetitions}")
    print(f"Total API calls: ~{len(models) * (len(models) - 1) * 16 * repetitions * 3}")
    print(f"\nEstimated time: 6-8 hours")
    
    print("\n" + "="*60)
    print("STARTING EXPERIMENTS")
    print("="*60)
    print(f"\nWatch progress at: {dashboard_url}")
    print(f"Results will be saved to: results/")
    print(f"Checkpoints will be saved to: checkpoints/")
    print(f"\nSafe to interrupt (Ctrl+C) - will resume from checkpoint!")
    print("\n" + "="*60 + "\n")
    
    # Generate experiment configurations
    configs = generate_all_pairs(models, matrix_num=matrix_num, repetitions=repetitions)
    
    # Run experiments
    try:
        summary = run_experiments_parallel(configs, max_workers=max_workers)
        
        print("\n" + "="*60)
        print("ALL EXPERIMENTS COMPLETE!")
        print("="*60)
        print(f"\nSuccessful: {summary['successful']}")
        print(f"Failed: {summary['failed']}")
        print(f"Total time: {summary['total_time']/3600:.2f} hours")
        print(f"\nDashboard still running at: {dashboard_url}")
        print("Press Ctrl+C to exit")
        
        # Keep dashboard running
        while True:
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\n\nInterrupted by user. Shutting down...")
        print("Progress has been saved. You can resume anytime!")
        sys.exit(0)
    except Exception as e:
        print(f"\n\nError: {e}")
        print("Progress has been saved. You can resume anytime!")
        sys.exit(1)

if __name__ == "__main__":
    main()

