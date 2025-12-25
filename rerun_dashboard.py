#!/usr/bin/env python3
"""
Real-time dashboard for monitoring mistral-small-3.2-24b re-run progress.
Run this script and open http://localhost:5001 in your browser.
"""

from flask import Flask, jsonify, render_template_string
import json
import os
import time
from datetime import datetime

app = Flask(__name__)

# Expected counts for each pair
EXPECTED_COUNTS = {
    'gpt-5-mini': {'before': 39, 'target': 48, 'missing': 9},
    'claude-3.7-sonnet': {'before': 10, 'target': 48, 'missing': 38},
    'gemini-2.0-flash': {'before': 11, 'target': 48, 'missing': 37},
    'deepseek-chat': {'before': 12, 'target': 48, 'missing': 36},
    'qwen3-30b-a3b-thinking': {'before': 9, 'target': 48, 'missing': 39},
    'grok-3-mini': {'before': 19, 'target': 48, 'missing': 29},
    'llama-4-maverick': {'before': 25, 'target': 48, 'missing': 23}
}

def get_current_progress():
    """Get current progress from result files."""
    progress = {}
    total_before = sum(p['before'] for p in EXPECTED_COUNTS.values())
    total_current = 0
    total_target = sum(p['target'] for p in EXPECTED_COUNTS.values())

    for opponent, expected in EXPECTED_COUNTS.items():
        opponent_normalized = opponent.replace('-', '').replace('.', '')
        filepath = f'results/experiment1_matrix1_mistralsmall3224b_vs_{opponent_normalized}.json'

        try:
            with open(filepath, 'r') as f:
                data = json.load(f)
                current = len(data['results'])
        except:
            current = expected['before']

        added = current - expected['before']
        remaining = expected['target'] - current
        progress_pct = (current / expected['target']) * 100

        progress[opponent] = {
            'current': current,
            'target': expected['target'],
            'before': expected['before'],
            'added': added,
            'remaining': remaining,
            'progress_pct': progress_pct,
            'status': 'complete' if current >= expected['target'] else ('running' if added > 0 else 'pending')
        }

        total_current += current

    return {
        'pairs': progress,
        'total': {
            'before': total_before,
            'current': total_current,
            'target': total_target,
            'added': total_current - total_before,
            'remaining': total_target - total_current,
            'progress_pct': (total_current / total_target) * 100
        },
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    }

def get_log_status():
    """Get status from log file."""
    log_file = 'rerun_output.log'

    if not os.path.exists(log_file):
        return {
            'running': False,
            'last_activity': None,
            'errors': [],
            'completions': 0
        }

    try:
        with open(log_file, 'r') as f:
            lines = f.readlines()

        # Count completions and errors
        completions = sum(1 for line in lines if '✅ Complete' in line)
        errors_429 = sum(1 for line in lines if '429' in line)
        errors_other = sum(1 for line in lines if 'failed:' in line and '429' not in line)

        # Get last few lines for recent activity
        recent_lines = [l.strip() for l in lines[-20:] if l.strip()]

        return {
            'running': True,
            'last_activity': recent_lines[-5:] if recent_lines else [],
            'completions': completions,
            'errors': {
                'rate_limit_429': errors_429,
                'other': errors_other
            }
        }
    except Exception as e:
        return {
            'running': False,
            'error': str(e)
        }

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Mistral Re-run Dashboard</title>
    <meta http-equiv="refresh" content="10">
    <style>
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Arial, sans-serif;
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
            background: #0d1117;
            color: #c9d1d9;
        }
        .header {
            background: linear-gradient(135deg, #1f6feb 0%, #58a6ff 100%);
            padding: 30px;
            border-radius: 12px;
            margin-bottom: 30px;
            box-shadow: 0 8px 16px rgba(0,0,0,0.3);
        }
        .header h1 {
            margin: 0 0 10px 0;
            color: white;
            font-size: 32px;
        }
        .timestamp {
            color: rgba(255,255,255,0.8);
            font-size: 14px;
        }
        .overall-stats {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
            margin-bottom: 30px;
        }
        .stat-card {
            background: #161b22;
            border: 1px solid #30363d;
            border-radius: 8px;
            padding: 20px;
            box-shadow: 0 4px 8px rgba(0,0,0,0.2);
        }
        .stat-label {
            color: #8b949e;
            font-size: 12px;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            margin-bottom: 8px;
        }
        .stat-value {
            font-size: 28px;
            font-weight: bold;
            color: #58a6ff;
        }
        .stat-subtext {
            font-size: 14px;
            color: #8b949e;
            margin-top: 5px;
        }
        .progress-section {
            background: #161b22;
            border: 1px solid #30363d;
            border-radius: 8px;
            padding: 25px;
            margin-bottom: 20px;
        }
        .progress-section h2 {
            margin-top: 0;
            color: #58a6ff;
            font-size: 20px;
        }
        .pair-row {
            margin-bottom: 20px;
            padding: 15px;
            background: #0d1117;
            border-radius: 6px;
            border-left: 4px solid #30363d;
        }
        .pair-row.complete {
            border-left-color: #3fb950;
        }
        .pair-row.running {
            border-left-color: #d29922;
        }
        .pair-name {
            font-weight: 600;
            margin-bottom: 8px;
            color: #c9d1d9;
        }
        .pair-stats {
            display: flex;
            justify-content: space-between;
            font-size: 14px;
            color: #8b949e;
            margin-bottom: 10px;
        }
        .progress-bar {
            height: 24px;
            background: #21262d;
            border-radius: 12px;
            overflow: hidden;
            position: relative;
        }
        .progress-fill {
            height: 100%;
            background: linear-gradient(90deg, #1f6feb 0%, #58a6ff 100%);
            transition: width 0.3s ease;
            display: flex;
            align-items: center;
            justify-content: center;
            color: white;
            font-weight: 600;
            font-size: 12px;
        }
        .progress-fill.complete {
            background: linear-gradient(90deg, #2da44e 0%, #3fb950 100%);
        }
        .status-badge {
            display: inline-block;
            padding: 4px 12px;
            border-radius: 12px;
            font-size: 12px;
            font-weight: 600;
            text-transform: uppercase;
        }
        .status-complete {
            background: #2da44e;
            color: white;
        }
        .status-running {
            background: #d29922;
            color: white;
        }
        .status-pending {
            background: #6e7681;
            color: white;
        }
        .log-section {
            background: #161b22;
            border: 1px solid #30363d;
            border-radius: 8px;
            padding: 25px;
            margin-top: 20px;
        }
        .log-section h2 {
            margin-top: 0;
            color: #58a6ff;
        }
        .log-line {
            font-family: 'Monaco', 'Courier New', monospace;
            font-size: 12px;
            padding: 4px 0;
            color: #8b949e;
            border-bottom: 1px solid #21262d;
        }
        .error-count {
            color: #f85149;
            font-weight: 600;
        }
        .success-count {
            color: #3fb950;
            font-weight: 600;
        }
    </style>
</head>
<body>
    <div class="header">
        <h1>🔄 Mistral Re-run Dashboard</h1>
        <div class="timestamp">Last updated: {{ data.timestamp }}</div>
    </div>

    <div class="overall-stats">
        <div class="stat-card">
            <div class="stat-label">Total Progress</div>
            <div class="stat-value">{{ data.total.current }}/{{ data.total.target }}</div>
            <div class="stat-subtext">{{ "%.1f"|format(data.total.progress_pct) }}% complete</div>
        </div>
        <div class="stat-card">
            <div class="stat-label">Added</div>
            <div class="stat-value success-count">+{{ data.total.added }}</div>
            <div class="stat-subtext">Since re-run started</div>
        </div>
        <div class="stat-card">
            <div class="stat-label">Remaining</div>
            <div class="stat-value">{{ data.total.remaining }}</div>
            <div class="stat-subtext">Experiments to go</div>
        </div>
        <div class="stat-card">
            <div class="stat-label">Completions</div>
            <div class="stat-value success-count">{{ log.completions }}</div>
            <div class="stat-subtext">From log file</div>
        </div>
    </div>

    <div class="progress-section">
        <h2>📊 Progress by Model Pair</h2>
        {% for opponent, info in data.pairs.items() %}
        <div class="pair-row {{ info.status }}">
            <div class="pair-name">
                mistral-small-3.2-24b vs {{ opponent }}
                <span class="status-badge status-{{ info.status }}">{{ info.status }}</span>
            </div>
            <div class="pair-stats">
                <span>{{ info.current }}/{{ info.target }} experiments</span>
                <span>Added: <strong class="success-count">+{{ info.added }}</strong> | Remaining: <strong>{{ info.remaining }}</strong></span>
            </div>
            <div class="progress-bar">
                <div class="progress-fill {% if info.status == 'complete' %}complete{% endif %}"
                     style="width: {{ info.progress_pct }}%">
                    {{ "%.0f"|format(info.progress_pct) }}%
                </div>
            </div>
        </div>
        {% endfor %}
    </div>

    <div class="log-section">
        <h2>📋 Recent Activity</h2>
        {% if log.errors %}
        <div style="margin-bottom: 15px;">
            <strong class="error-count">Rate Limit Errors (429): {{ log.errors.rate_limit_429 }}</strong> |
            <strong class="error-count">Other Errors: {{ log.errors.other }}</strong>
        </div>
        {% endif %}
        {% if log.last_activity %}
        {% for line in log.last_activity %}
        <div class="log-line">{{ line }}</div>
        {% endfor %}
        {% else %}
        <div class="log-line">No recent activity</div>
        {% endif %}
    </div>

    <div style="text-align: center; margin-top: 30px; color: #8b949e; font-size: 14px;">
        Auto-refreshing every 10 seconds... | PID: Check terminal for process ID
    </div>
</body>
</html>
"""

@app.route('/')
def index():
    """Main dashboard page."""
    data = get_current_progress()
    log = get_log_status()
    return render_template_string(HTML_TEMPLATE, data=data, log=log)

@app.route('/api/progress')
def api_progress():
    """API endpoint for progress data."""
    return jsonify(get_current_progress())

@app.route('/api/log')
def api_log():
    """API endpoint for log status."""
    return jsonify(get_log_status())

if __name__ == '__main__':
    print("="*70)
    print("🚀 Starting Mistral Re-run Dashboard")
    print("="*70)
    print()
    print("Dashboard URL: http://localhost:5001")
    print()
    print("The dashboard will auto-refresh every 10 seconds.")
    print("Press Ctrl+C to stop the dashboard server.")
    print()
    print("="*70)

    app.run(host='0.0.0.0', port=5001, debug=False)
