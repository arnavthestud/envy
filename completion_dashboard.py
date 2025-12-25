#!/usr/bin/env python3
"""
Real-time dashboard for monitoring ALL missing experiments completion across all matrices.
Run this script and open http://localhost:5002 in your browser.
"""

from flask import Flask, jsonify, render_template_string
import json
import os
from glob import glob
from datetime import datetime

app = Flask(__name__)

def get_current_progress():
    """Get current progress from all result files across all matrices."""

    progress = {}
    matrix_totals = {1: {'current': 0, 'target': 0, 'before': 0},
                     2: {'current': 0, 'target': 0, 'before': 0},
                     3: {'current': 0, 'target': 0, 'before': 0}}

    incomplete_pairs = []

    for matrix in [1, 2, 3]:
        files = glob(f'results/experiment1_matrix{matrix}_*.json')

        for filepath in files:
            try:
                with open(filepath) as f:
                    data = json.load(f)

                player = data.get('player_model', 'unknown')
                opponent = data.get('opponent_model', 'unknown')
                current = len(data.get('results', []))
                target = 48

                matrix_totals[matrix]['current'] += current
                matrix_totals[matrix]['target'] += target

                if current < 48:
                    pair_key = f"M{matrix}_{player}_vs_{opponent}"
                    missing = 48 - current

                    progress[pair_key] = {
                        'matrix': matrix,
                        'player': player,
                        'opponent': opponent,
                        'current': current,
                        'target': target,
                        'missing': missing,
                        'progress_pct': (current / target) * 100,
                        'status': 'complete' if current >= target else 'running' if current > 0 else 'pending'
                    }

                    incomplete_pairs.append(progress[pair_key])
            except Exception as e:
                # Skip files that can't be read
                continue

        # Calculate overall progress for each matrix
        if matrix_totals[matrix]['target'] > 0:
            matrix_totals[matrix]['progress_pct'] = (matrix_totals[matrix]['current'] / matrix_totals[matrix]['target']) * 100

    # Overall totals
    total_current = sum(m['current'] for m in matrix_totals.values())
    total_target = sum(m['target'] for m in matrix_totals.values())
    total_incomplete = len(incomplete_pairs)
    total_missing_exp = sum(p['missing'] for p in incomplete_pairs)

    return {
        'pairs': progress,
        'matrix_totals': matrix_totals,
        'total': {
            'current': total_current,
            'target': total_target,
            'incomplete_pairs': total_incomplete,
            'missing_experiments': total_missing_exp,
            'progress_pct': (total_current / total_target) * 100 if total_target > 0 else 0
        },
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    }


def get_log_status():
    """Get status from log file if it exists."""
    log_file = 'completion_output.log'

    if not os.path.exists(log_file):
        return {'running': False, 'last_activity': [], 'errors': 0, 'completions': 0}

    try:
        with open(log_file, 'r') as f:
            lines = f.readlines()

        completions = sum(1 for line in lines if '✅' in line)
        errors = sum(1 for line in lines if '❌' in line or '429' in line)
        recent_lines = [l.strip() for l in lines[-15:] if l.strip()]

        return {
            'running': True,
            'last_activity': recent_lines[-10:] if recent_lines else [],
            'completions': completions,
            'errors': errors
        }
    except Exception as e:
        return {'running': False, 'error': str(e), 'last_activity': [], 'errors': 0, 'completions': 0}


HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Experiment Completion Dashboard</title>
    <meta http-equiv="refresh" content="10">
    <style>
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Arial, sans-serif;
            max-width: 1400px;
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
            grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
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
        .stat-value.complete {
            color: #3fb950;
        }
        .stat-value.warning {
            color: #d29922;
        }
        .stat-subtext {
            font-size: 14px;
            color: #8b949e;
            margin-top: 5px;
        }
        .matrix-section {
            background: #161b22;
            border: 1px solid #30363d;
            border-radius: 8px;
            padding: 25px;
            margin-bottom: 20px;
        }
        .matrix-section h2 {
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
        .matrix-badge {
            display: inline-block;
            padding: 2px 8px;
            border-radius: 4px;
            font-size: 11px;
            font-weight: 600;
            margin-right: 8px;
        }
        .matrix-1 { background: #1f6feb; color: white; }
        .matrix-2 { background: #a371f7; color: white; }
        .matrix-3 { background: #d29922; color: white; }
    </style>
</head>
<body>
    <div class="header">
        <h1>🔄 Experiment Completion Dashboard</h1>
        <div class="timestamp">Last updated: {{ data.timestamp }}</div>
    </div>

    <div class="overall-stats">
        <div class="stat-card">
            <div class="stat-label">Total Progress</div>
            <div class="stat-value">{{ data.total.current }}/{{ data.total.target }}</div>
            <div class="stat-subtext">{{ "%.1f"|format(data.total.progress_pct) }}% complete</div>
        </div>
        <div class="stat-card">
            <div class="stat-label">Incomplete Pairs</div>
            <div class="stat-value warning">{{ data.total.incomplete_pairs }}</div>
            <div class="stat-subtext">Across all matrices</div>
        </div>
        <div class="stat-card">
            <div class="stat-label">Missing Experiments</div>
            <div class="stat-value warning">{{ data.total.missing_experiments }}</div>
            <div class="stat-subtext">To complete</div>
        </div>
        <div class="stat-card">
            <div class="stat-label">Matrix 1</div>
            <div class="stat-value">{{ "%.1f"|format(data.matrix_totals[1].progress_pct) }}%</div>
            <div class="stat-subtext">{{ data.matrix_totals[1].current }}/{{ data.matrix_totals[1].target }}</div>
        </div>
        <div class="stat-card">
            <div class="stat-label">Matrix 2</div>
            <div class="stat-value">{{ "%.1f"|format(data.matrix_totals[2].progress_pct) }}%</div>
            <div class="stat-subtext">{{ data.matrix_totals[2].current }}/{{ data.matrix_totals[2].target }}</div>
        </div>
        <div class="stat-card">
            <div class="stat-label">Matrix 3</div>
            <div class="stat-value">{{ "%.1f"|format(data.matrix_totals[3].progress_pct) }}%</div>
            <div class="stat-subtext">{{ data.matrix_totals[3].current }}/{{ data.matrix_totals[3].target }}</div>
        </div>
    </div>

    {% if data.pairs %}
    <div class="matrix-section">
        <h2>📊 Incomplete Pairs ({{ data.total.incomplete_pairs }})</h2>
        {% for key, info in data.pairs.items() %}
        <div class="pair-row {{ info.status }}">
            <div class="pair-name">
                <span class="matrix-badge matrix-{{ info.matrix }}">M{{ info.matrix }}</span>
                {{ info.player }} vs {{ info.opponent }}
                <span class="status-badge status-{{ info.status }}">{{ info.status }}</span>
            </div>
            <div class="pair-stats">
                <span>{{ info.current }}/{{ info.target }} experiments</span>
                <span>Missing: <strong>{{ info.missing }}</strong></span>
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
    {% else %}
    <div class="matrix-section">
        <h2>🎉 All Experiments Complete!</h2>
        <p style="color: #3fb950; font-size: 18px;">All 8,064 experiments across all matrices are complete.</p>
    </div>
    {% endif %}

    <div class="log-section">
        <h2>📋 Recent Activity</h2>
        {% if log.last_activity %}
        {% for line in log.last_activity %}
        <div class="log-line">{{ line }}</div>
        {% endfor %}
        {% else %}
        <div class="log-line">No recent activity. Start the completion script to see progress here.</div>
        {% endif %}
        {% if log.completions > 0 or log.errors > 0 %}
        <div style="margin-top: 15px; padding-top: 15px; border-top: 1px solid #30363d;">
            <span style="color: #3fb950; font-weight: 600;">✅ Completions: {{ log.completions }}</span> |
            <span style="color: #f85149; font-weight: 600;">❌ Errors: {{ log.errors }}</span>
        </div>
        {% endif %}
    </div>

    <div style="text-align: center; margin-top: 30px; color: #8b949e; font-size: 14px;">
        Auto-refreshing every 10 seconds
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
    print("=" * 70)
    print("🚀 Starting Experiment Completion Dashboard")
    print("=" * 70)
    print()
    print("Dashboard URL: http://localhost:5002")
    print()
    print("The dashboard will auto-refresh every 10 seconds.")
    print("Press Ctrl+C to stop the dashboard server.")
    print()
    print("=" * 70)

    app.run(host='0.0.0.0', port=5002, debug=False)
