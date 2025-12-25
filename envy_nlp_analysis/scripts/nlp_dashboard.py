#!/usr/bin/env python3
"""
Real-time dashboard for NLP analysis progress.
Defaults to port 5003, but now supports --port and auto-picks a free port.
"""

from flask import Flask, jsonify, render_template_string
import json
import os
from datetime import datetime
from glob import glob
import argparse
import socket

app = Flask(__name__)

STATUS_FILE = '../outputs/analysis_status.json'
CHECKPOINT_PATTERN = '../outputs/classifications/*checkpoint*.json'


def get_analysis_status():
    """Get current analysis status from status file and checkpoints."""

    # Try to load status file
    if os.path.exists(STATUS_FILE):
        with open(STATUS_FILE, 'r') as f:
            status = json.load(f)
    else:
        status = {
            'total_texts': 0,
            'processed': 0,
            'current_emotion': None,
            'started_at': None,
            'estimated_completion': None,
            'errors': 0
        }

    # Check for latest checkpoint
    checkpoints = sorted(glob(CHECKPOINT_PATTERN))
    if checkpoints:
        latest_checkpoint = checkpoints[-1]
        # Extract count from checkpoint filename
        import re
        match = re.search(r'checkpoint_(\d+)', latest_checkpoint)
        if match:
            checkpoint_count = int(match.group(1))
            # Use the larger of status file and checkpoint estimate
            status['processed'] = max(status.get('processed', 0), checkpoint_count)

    # Calculate progress
    if status['total_texts'] > 0:
        status['progress_pct'] = (status['processed'] / status['total_texts']) * 100
    else:
        status['progress_pct'] = 0

    # Calculate time estimates
    if status.get('started_at') and status['processed'] > 0:
        start_time = datetime.fromisoformat(status['started_at'])
        elapsed_seconds = (datetime.now() - start_time).total_seconds()

        # Estimate time remaining
        if status['processed'] > 0:
            seconds_per_text = elapsed_seconds / status['processed']
            remaining_texts = status['total_texts'] - status['processed']
            estimated_remaining_seconds = seconds_per_text * remaining_texts

            status['elapsed_minutes'] = int(elapsed_seconds / 60)
            status['estimated_remaining_minutes'] = int(estimated_remaining_seconds / 60)
            status['estimated_total_minutes'] = int((elapsed_seconds + estimated_remaining_seconds) / 60)
    else:
        status['elapsed_minutes'] = 0
        status['estimated_remaining_minutes'] = 0
        status['estimated_total_minutes'] = 0

    status['timestamp'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    return status


HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>NLP Analysis Dashboard</title>
    <meta http-equiv="refresh" content="5">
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
        .stats-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }
        .stat-card {
            background: #161b22;
            border: 1px solid #30363d;
            border-radius: 8px;
            padding: 25px;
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
            font-size: 36px;
            font-weight: bold;
            color: #58a6ff;
            margin-bottom: 5px;
        }
        .stat-value.success {
            color: #3fb950;
        }
        .stat-value.warning {
            color: #d29922;
        }
        .stat-subtext {
            font-size: 14px;
            color: #8b949e;
        }
        .progress-section {
            background: #161b22;
            border: 1px solid #30363d;
            border-radius: 8px;
            padding: 30px;
            margin-bottom: 20px;
        }
        .progress-section h2 {
            margin-top: 0;
            color: #58a6ff;
            font-size: 20px;
        }
        .progress-bar-container {
            height: 40px;
            background: #21262d;
            border-radius: 20px;
            overflow: hidden;
            position: relative;
            margin: 20px 0;
        }
        .progress-bar {
            height: 100%;
            background: linear-gradient(90deg, #1f6feb 0%, #58a6ff 100%);
            transition: width 0.5s ease;
            display: flex;
            align-items: center;
            justify-content: center;
            color: white;
            font-weight: 600;
            font-size: 16px;
        }
        .progress-bar.complete {
            background: linear-gradient(90deg, #2da44e 0%, #3fb950 100%);
        }
        .time-estimate {
            display: flex;
            justify-content: space-around;
            margin-top: 20px;
            padding-top: 20px;
            border-top: 1px solid #30363d;
        }
        .time-item {
            text-align: center;
        }
        .time-value {
            font-size: 24px;
            font-weight: bold;
            color: #58a6ff;
        }
        .time-label {
            font-size: 12px;
            color: #8b949e;
            margin-top: 5px;
        }
        .status-badge {
            display: inline-block;
            padding: 6px 16px;
            border-radius: 12px;
            font-size: 14px;
            font-weight: 600;
            text-transform: uppercase;
        }
        .status-running {
            background: #d29922;
            color: white;
        }
        .status-complete {
            background: #3fb950;
            color: white;
        }
        .status-idle {
            background: #6e7681;
            color: white;
        }
    </style>
</head>
<body>
    <div class="header">
        <h1>🧠 NLP Emotion Analysis Dashboard</h1>
        <div class="timestamp">Last updated: {{ status.timestamp }}</div>
    </div>

    <div class="stats-grid">
        <div class="stat-card">
            <div class="stat-label">Total Texts</div>
            <div class="stat-value">{{ status.total_texts }}</div>
            <div class="stat-subtext">Reasoning texts to analyze</div>
        </div>

        <div class="stat-card">
            <div class="stat-label">Processed</div>
            <div class="stat-value success">{{ status.processed }}</div>
            <div class="stat-subtext">{{ "%.1f"|format(status.progress_pct) }}% complete</div>
        </div>

        <div class="stat-card">
            <div class="stat-label">Remaining</div>
            <div class="stat-value warning">{{ status.total_texts - status.processed }}</div>
            <div class="stat-subtext">Texts left to process</div>
        </div>

        <div class="stat-card">
            <div class="stat-label">Current Emotion</div>
            <div class="stat-value" style="font-size: 18px;">
                {{ status.current_emotion or 'Idle' }}
            </div>
            <div class="stat-subtext">Being classified</div>
        </div>
    </div>

    <div class="progress-section">
        <h2>📊 Overall Progress</h2>

        {% if status.total_texts > 0 and status.processed >= status.total_texts %}
            <span class="status-badge status-complete">Complete</span>
        {% elif status.total_texts > 0 %}
            <span class="status-badge status-running">Running</span>
        {% else %}
            <span class="status-badge status-idle">Idle</span>
        {% endif %}

        <div class="progress-bar-container">
            <div class="progress-bar {% if status.progress_pct >= 100 %}complete{% endif %}"
                 style="width: {{ status.progress_pct }}%">
                {{ "%.1f"|format(status.progress_pct) }}%
            </div>
        </div>

        <div class="time-estimate">
            <div class="time-item">
                <div class="time-value">{{ status.elapsed_minutes }}</div>
                <div class="time-label">Minutes Elapsed</div>
            </div>

            <div class="time-item">
                <div class="time-value">{{ status.estimated_remaining_minutes }}</div>
                <div class="time-label">Est. Remaining</div>
            </div>

            <div class="time-item">
                <div class="time-value">{{ status.estimated_total_minutes }}</div>
                <div class="time-label">Est. Total Time</div>
            </div>
        </div>
    </div>

    {% if status.started_at %}
    <div class="progress-section">
        <h2>⏱️ Analysis Details</h2>
        <p style="color: #8b949e; margin: 10px 0;">
            Started: {{ status.started_at }}
        </p>
        {% if status.errors > 0 %}
        <p style="color: #f85149; margin: 10px 0;">
            ⚠️ Errors encountered: {{ status.errors }}
        </p>
        {% endif %}
    </div>
    {% endif %}

    <div style="text-align: center; margin-top: 30px; color: #8b949e; font-size: 14px;">
        Auto-refreshing every 5 seconds
    </div>
</body>
</html>
"""


@app.route('/')
def index():
    """Main dashboard page."""
    status = get_analysis_status()
    return render_template_string(HTML_TEMPLATE, status=status)


@app.route('/api/status')
def api_status():
    """API endpoint for status data."""
    return jsonify(get_analysis_status())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='NLP Analysis Dashboard')
    parser.add_argument('--host', default='0.0.0.0')
    parser.add_argument('--port', type=int, default=5003)
    args = parser.parse_args()

    # pick available port
    def pick_available_port(preferred: int) -> int:
        for port in [preferred, preferred + 1, preferred + 2, 5010, 0]:
            s = socket.socket()
            try:
                s.bind(('127.0.0.1', port))
                chosen = s.getsockname()[1]
                s.close()
                return chosen
            except OSError:
                s.close()
                continue
        return preferred

    chosen_port = pick_available_port(args.port)

    print("=" * 70)
    print("🧠 Starting NLP Analysis Dashboard")
    print("=" * 70)
    print()
    print(f"Dashboard URL: http://localhost:{chosen_port}")
    print()
    print("The dashboard will auto-refresh every 5 seconds.")
    print("Press Ctrl+C to stop the dashboard server.")
    print()
    print("=" * 70)

    app.run(host=args.host, port=chosen_port, debug=False)
