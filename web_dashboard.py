"""
Flask-based web dashboard for monitoring experiment progress.
Provides real-time updates using Server-Sent Events (SSE).
"""

from flask import Flask, render_template, Response, jsonify
import json
import time
from progress_tracker import get_tracker

app = Flask(__name__)

@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('dashboard.html')

@app.route('/api/state')
def get_state():
    """Get current state as JSON"""
    tracker = get_tracker()
    state = tracker.get_state()
    return jsonify(state)

@app.route('/api/stream')
def stream():
    """Server-Sent Events stream for live updates"""
    def generate():
        tracker = get_tracker()
        while True:
            state = tracker.get_state()
            yield f"data: {json.dumps(state)}\n\n"
            time.sleep(2)  # Update every 2 seconds
    
    return Response(generate(), mimetype='text/event-stream')

def run_dashboard(host='127.0.0.1', port=5000, debug=False):
    """Start the dashboard server"""
    print(f"\n{'='*60}")
    print(f"🚀 Dashboard starting at http://{host}:{port}")
    print(f"{'='*60}\n")
    app.run(host=host, port=port, debug=debug, threaded=True)

if __name__ == '__main__':
    run_dashboard(debug=True)

