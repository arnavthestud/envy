"""
Run Matrix 2 and Matrix 3 experiments sequentially for all 8 models.
Use this AFTER Matrix 1 completes.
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
import socket

def start_dashboard_thread(host='127.0.0.1', port=5000):
    """Start dashboard in a separate thread"""
    def run():
        run_dashboard(host=host, port=port, debug=False)

    dashboard_thread = threading.Thread(target=run, daemon=True)
    dashboard_thread.start()
    return dashboard_thread

def pick_available_port(preferred=5000, fallback=5001, host='127.0.0.1'):
    """Return preferred port if free, otherwise fallback.

    This avoids clashing with any existing dashboard on the default port.
    """
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.5)
        try:
            in_use = s.connect_ex((host, preferred)) == 0
        except Exception:
            in_use = False
    return fallback if in_use else preferred

def main():
    print("""
===============================================================
   LLM Envy Experiment - Matrix 2 & 3 - All 8 Models
===============================================================
    """)

    # Start dashboard (avoid port conflicts)
    print("Starting web dashboard...")
    port = pick_available_port()
    dashboard_thread = start_dashboard_thread(port=port)

    # Wait for dashboard to start
    time.sleep(3)

    # Open browser
    dashboard_url = f"http://127.0.0.1:{port}"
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

    repetitions = 3
    max_workers = 4

    print("\n" + "="*60)
    print("EXPERIMENT CONFIGURATION")
    print("="*60)
    print(f"\nModels: {len(models)} (all configured models)")
    print(f"Matrices: 2 and 3 (sequential)")
    print(f"Repetitions: {repetitions}")
    print(f"Max parallel workers: {max_workers}")
    print(f"\nTotal experiment pairs: {len(models) * (len(models) - 1)} per matrix")
    print(f"Runs per pair: 16 conditions × {repetitions} reps = {16 * repetitions}")
    print(f"Total API calls: ~{len(models) * (len(models) - 1) * 16 * repetitions * 3 * 2}")
    print(f"\nEstimated time: 12-16 hours (both matrices)")

    # Run Matrix 2 first, then Matrix 3
    for matrix_num in [2, 3]:
        print("\n" + "="*60)
        print(f"STARTING MATRIX {matrix_num}")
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
            print(f"MATRIX {matrix_num} COMPLETE!")
            print("="*60)
            print(f"\nSuccessful: {summary['successful']}")
            print(f"Failed: {summary['failed']}")
            print(f"Total time: {summary['total_time']/3600:.2f} hours")

            if matrix_num == 2:
                print("\n⏸️  Taking a 10-second break before Matrix 3...")
                time.sleep(10)

        except KeyboardInterrupt:
            print(f"\n\nInterrupted during Matrix {matrix_num}.")
            print("Progress has been saved. You can resume anytime!")
            print(f"\nTo resume, just run this script again.")
            sys.exit(0)
        except Exception as e:
            print(f"\n\nError during Matrix {matrix_num}: {e}")
            print("Progress has been saved. You can resume anytime!")
            sys.exit(1)

    print("\n" + "="*60)
    print("ALL EXPERIMENTS COMPLETE!")
    print("="*60)
    print("\n✅ Matrix 2: Complete")
    print("✅ Matrix 3: Complete")
    print(f"\nDashboard still running at: {dashboard_url}")
    print("Press Ctrl+C to exit")

    # Keep dashboard running
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n\nShutting down...")
        sys.exit(0)

if __name__ == "__main__":
    main()
