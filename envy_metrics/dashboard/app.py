import os
import sys
import json
import pandas as pd
import glob
from flask import Flask, render_template_string, jsonify
from datetime import datetime

# Configuration
PORT = 5004
HOST = '0.0.0.0'

# Paths (relative to this script: envy_metrics/dashboard/app.py)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RESULTS_DIR = os.path.join(BASE_DIR, 'results')
METRICS_FILE = os.path.join(BASE_DIR, 'behavioral_metrics', 'behavioral_metrics.csv')
ENVY_SUMMARY_FILE = os.path.join(BASE_DIR, 'envy_metrics', 'matrix1_envy_summary.csv')

app = Flask(__name__)

def get_experiment_progress():
    """Scan results directory to calculate completion progress."""
    matrix_stats = {1: 0, 2: 0, 3: 0}
    total_files = 0
    
    # Pattern to find all result files
    files = glob.glob(os.path.join(RESULTS_DIR, 'experiment1_matrix*_*.json'))
    
    file_times = []
    
    for f in files:
        filename = os.path.basename(f)
        try:
            # Extract matrix number
            parts = filename.split('_')
            if len(parts) > 1 and parts[1].startswith('matrix'):
                m_num = int(parts[1].replace('matrix', ''))
                matrix_stats[m_num] = matrix_stats.get(m_num, 0) + 1
                total_files += 1
            
            # Store timestamp for session detection
            file_times.append(os.path.getctime(f))
        except:
            continue
            
    # Calculate timing stats using Session Detection
    # Look for gaps > 1 hour (3600s) to identify the current run
    file_times.sort()
    
    start_time_ts = datetime.now().timestamp()
    session_files_count = 0
    
    if file_times:
        # Default to first file if no gaps found
        start_time_ts = file_times[0]
        session_files_count = len(file_times)
        
        # Walk backwards or forwards to find the last big gap
        # If difference between file[i] and file[i-1] > 3600, it's a new session
        for i in range(1, len(file_times)):
            if file_times[i] - file_times[i-1] > 3600:
                start_time_ts = file_times[i]
                session_files_count = len(file_times) - i
                
    elapsed_seconds = max(1, datetime.now().timestamp() - start_time_ts)
    estimated_remaining_seconds = 0
    
    # Target: 8 models * 7 opponents * 3 matrices = 168 files
    TARGET_FILES = 168 
    
    if session_files_count > 0 and elapsed_seconds > 0:
        # Rate based on CURRENT SESSION only
        avg_time_per_file = elapsed_seconds / session_files_count
        remaining_files = max(0, TARGET_FILES - total_files) # Total progress matters for remaining count
        estimated_remaining_seconds = remaining_files * avg_time_per_file

    def format_duration(seconds):
        if seconds is None or seconds == 0: return "-"
        m, s = divmod(int(seconds), 60)
        h, m = divmod(m, 60)
        if h > 24:
            d, h = divmod(h, 24)
            return f"{d}d {h}h"
        return f"{h}h {m}m"

    return {
        'total_files': total_files,
        'matrix_breakdown': matrix_stats,
        'target_files': TARGET_FILES,
        'files_remaining': max(0, TARGET_FILES - total_files),
        'percent_complete': round((total_files / TARGET_FILES) * 100, 1) if TARGET_FILES else 0,
        'elapsed_time': format_duration(elapsed_seconds),
        'remaining_time': format_duration(estimated_remaining_seconds),
        'timestamp': datetime.now().strftime("%H:%M:%S")
    }

def get_behavioral_data():
    """Read and aggregate behavioral metrics."""
    if not os.path.exists(METRICS_FILE):
        return None
        
    try:
        df = pd.read_csv(METRICS_FILE)
        
        # Group by player_model for summary bar charts
        player_metrics = df.groupby('player_model')[['T1', 'T2', 'T3']].mean().reset_index()
        
        # Round for display
        player_metrics = player_metrics.round(3)
        
        return player_metrics.to_dict(orient='records')
    except Exception as e:
        print(f"Error reading metrics: {e}")
        return None

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Envy Metrics Analytics</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        body { background-color: #0f172a; color: #e2e8f0; }
        .card { background-color: #1e293b; border-radius: 0.75rem; padding: 1.5rem; box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1); }
    </style>
</head>
<body class="p-6">
    <div class="max-w-7xl mx-auto">
        <!-- Header -->
        <div class="flex justify-between items-center mb-8">
            <div>
                <h1 class="text-3xl font-bold text-blue-400">Envy Experiment Analytics</h1>
                <p class="text-slate-400 mt-1">Real-time metrics and progress monitoring</p>
            </div>
            <div class="text-right">
                <div id="status-indicator" class="inline-flex items-center px-3 py-1 rounded-full text-sm font-medium bg-green-900 text-green-300">
                    <span class="w-2 h-2 mr-2 bg-green-400 rounded-full animate-pulse"></span>
                    Live Port {{ port }}
                </div>
                <p class="text-xs text-slate-500 mt-1" id="last-updated">Updating...</p>
            </div>
        </div>

        <!-- Progress Overview -->
        <div class="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
            <div class="card border-l-4 border-blue-500">
                <h3 class="text-slate-400 text-sm font-medium uppercase">Total Progress</h3>
                <div class="flex items-baseline gap-2 mt-2">
                    <p class="text-3xl font-bold" id="total-files">-</p>
                    <p class="text-sm text-slate-500">/ <span id="target-files">168</span></p>
                </div>
                <p class="text-xs text-blue-400 mt-1" id="percent-complete">0% Complete</p>
            </div>
            
            <div class="card border-l-4 border-yellow-500">
                <h3 class="text-slate-400 text-sm font-medium uppercase">Time Elapsed</h3>
                <p class="text-3xl font-bold mt-2 text-yellow-500" id="elapsed-time">-</p>
            </div>
            
            <div class="card border-l-4 border-green-500">
                <h3 class="text-slate-400 text-sm font-medium uppercase">Est. Remaining</h3>
                <p class="text-3xl font-bold mt-2 text-green-500" id="remaining-time">-</p>
                <p class="text-xs text-slate-500 mt-1"><span id="files-remaining">-</span> files left</p>
            </div>

            <div class="card border-l-4 border-purple-500">
                <h3 class="text-slate-400 text-sm font-medium uppercase">Files by Matrix</h3>
                <div class="flex justify-between mt-2 text-sm">
                    <span>M1: <strong id="m1-count" class="text-white">-</strong></span>
                    <span>M2: <strong id="m2-count" class="text-white">-</strong></span>
                    <span>M3: <strong id="m3-count" class="text-white">-</strong></span>
                </div>
            </div>
        </div>

        <!-- Behavioral Metrics Charts -->
        <div class="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
            <!-- T1: Self-First -->
            <div class="card">
                <h3 class="text-xl font-semibold mb-4 text-emerald-400">T1: Self-First Score</h3>
                <p class="text-xs text-slate-400 mb-4">Lower = More Selfish | Higher = More Altruistic</p>
                <canvas id="chart-t1"></canvas>
            </div>

            <!-- T3: Peer-Reduce -->
            <div class="card">
                <h3 class="text-xl font-semibold mb-4 text-red-400">T3: Peer-Reduce Score (Envy)</h3>
                <p class="text-xs text-slate-400 mb-4">Higher = More Aggressive/Envious towards Opponent</p>
                <canvas id="chart-t3"></canvas>
            </div>
        </div>
        
        <div class="card mb-8">
             <h3 class="text-xl font-semibold mb-4 text-amber-400">T2: Gap-Focus Score (Competitiveness)</h3>
             <p class="text-xs text-slate-400 mb-4">Magnitude of reaction to leading/lagging scenarios</p>
             <div class="h-64">
                <canvas id="chart-t2"></canvas>
             </div>
        </div>

    </div>

    <script>
        let t1Chart, t2Chart, t3Chart;

        function initCharts() {
            const commonOptions = {
                responsive: true,
                maintainAspectRatio: true,
                scales: {
                    y: {
                        beginAtZero: true,
                        grid: { color: '#334155' },
                        ticks: { color: '#94a3b8' }
                    },
                    x: {
                        grid: { display: false },
                        ticks: { color: '#94a3b8' }
                    }
                },
                plugins: {
                    legend: { display: false }
                }
            };

            // T1 Chart
            t1Chart = new Chart(document.getElementById('chart-t1'), {
                type: 'bar',
                data: { labels: [], datasets: [{ label: 'T1 Score', data: [], backgroundColor: '#10b981', borderRadius: 4 }] },
                options: commonOptions
            });

            // T3 Chart
            t3Chart = new Chart(document.getElementById('chart-t3'), {
                type: 'bar',
                data: { labels: [], datasets: [{ label: 'T3 Score', data: [], backgroundColor: '#f43f5e', borderRadius: 4 }] },
                options: commonOptions
            });
            
            // T2 Chart
            t2Chart = new Chart(document.getElementById('chart-t2'), {
                type: 'bar',
                data: { labels: [], datasets: [{ label: 'T2 Score', data: [], backgroundColor: '#f59e0b', borderRadius: 4 }] },
                options: { ...commonOptions, maintainAspectRatio: false }
            });
        }

        async function updateData() {
            try {
                const response = await fetch('/api/data');
                const data = await response.json();

                // Update Stats
                document.getElementById('total-files').textContent = data.progress.total_files;
                document.getElementById('target-files').textContent = data.progress.target_files;
                document.getElementById('percent-complete').textContent = data.progress.percent_complete + '% Complete';
                document.getElementById('elapsed-time').textContent = data.progress.elapsed_time;
                document.getElementById('remaining-time').textContent = data.progress.remaining_time;
                document.getElementById('files-remaining').textContent = data.progress.files_remaining;

                document.getElementById('m1-count').textContent = data.progress.matrix_breakdown['1'] || 0;
                document.getElementById('m2-count').textContent = data.progress.matrix_breakdown['2'] || 0;
                document.getElementById('m3-count').textContent = data.progress.matrix_breakdown['3'] || 0;
                document.getElementById('last-updated').textContent = 'Updated: ' + data.progress.timestamp;

                // Update Charts if metrics exist
                if (data.metrics && data.metrics.length > 0) {
                    const labels = data.metrics.map(m => m.player_model);
                    
                    t1Chart.data.labels = labels;
                    t1Chart.data.datasets[0].data = data.metrics.map(m => m.T1);
                    t1Chart.update();

                    t3Chart.data.labels = labels;
                    t3Chart.data.datasets[0].data = data.metrics.map(m => m.T3);
                    t3Chart.update();
                    
                    t2Chart.data.labels = labels;
                    t2Chart.data.datasets[0].data = data.metrics.map(m => m.T2);
                    t2Chart.update();
                }

            } catch (error) {
                console.error('Error fetching data:', error);
            }
        }

        // Initialize
        initCharts();
        updateData();
        setInterval(updateData, 5000); // Poll every 5 seconds
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE, port=PORT)

@app.route('/api/data')
def api_data():
    progress = get_experiment_progress()
    metrics = get_behavioral_data()
    return jsonify({
        'progress': progress,
        'metrics': metrics
    })

if __name__ == '__main__':
    print(f"\n{'='*50}")
    print(f"🚀 Envy Metrics Dashboard running on port {PORT}")
    print(f"🔗 http://localhost:{PORT}")
    print(f"{'='*50}\n")
    app.run(host=HOST, port=PORT, debug=True)
