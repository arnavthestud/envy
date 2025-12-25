import argparse
import json
import os
import threading
import time
from datetime import datetime
from glob import glob
from typing import Dict, Any

from flask import Flask, jsonify, render_template, send_file, request


# Resolve paths
REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS_DIR = os.path.join(REPO_ROOT, "results")
ENVY_DIR = os.path.join(REPO_ROOT, "envy_metrics")
CLASS_CSV = os.path.join(ENVY_DIR, "matrix1_envy_classification.csv")
SUMMARY_CSV = os.path.join(ENVY_DIR, "matrix1_envy_summary.csv")

app = Flask(
    __name__,
    template_folder=os.path.join(ENVY_DIR, "templates"),
    static_folder=os.path.join(ENVY_DIR, "static"),
)

_runner_lock = threading.Lock()
_runner_thread: threading.Thread | None = None
_is_running = False


def discover_matrix1_files() -> list[str]:
    pattern = os.path.join(RESULTS_DIR, "experiment1_matrix1_*.json")
    return sorted(glob(pattern))


def get_file_mtime(path: str) -> str | None:
    if not os.path.exists(path):
        return None
    ts = os.path.getmtime(path)
    return datetime.fromtimestamp(ts).isoformat(timespec="seconds")


def read_classification_rows_count() -> int:
    if not os.path.exists(CLASS_CSV):
        return 0
    try:
        # Count lines minus header
        with open(CLASS_CSV, "r", encoding="utf-8") as f:
            return max(0, sum(1 for _ in f) - 1)
    except Exception:
        return 0


def read_distinct_files_processed() -> int:
    if not os.path.exists(CLASS_CSV):
        return 0
    try:
        import csv
        files = set()
        with open(CLASS_CSV, newline="", encoding="utf-8") as f:
            r = csv.DictReader(f)
            for row in r:
                files.add(row.get("file", ""))
        return len(files)
    except Exception:
        return 0


def build_summary() -> Dict[str, Any]:
    summary: Dict[str, Any] = {
        "overall": {},
        "by_turn": {},
        "by_pair": [],
    }
    if not os.path.exists(CLASS_CSV):
        return summary
    try:
        import pandas as pd
        df = pd.read_csv(CLASS_CSV)
        if df.empty:
            return summary

        # Overall top_label counts
        overall_counts = df["top_label"].value_counts().to_dict()
        summary["overall"] = overall_counts

        # By turn top_label counts
        by_turn = (
            df.groupby("turn")["top_label"].value_counts().unstack(fill_value=0)
        )
        summary["by_turn"] = {int(t): row.dropna().astype(int).to_dict() for t, row in by_turn.iterrows()}

        # By pair (player, opponent) majority label
        pair_group = df.groupby(["player_model", "opponent_model", "top_label"]).size().reset_index(name="count")
        # Get majority label per pair
        majority = pair_group.sort_values(["player_model", "opponent_model", "count"], ascending=[True, True, False])
        # Keep first per pair
        seen = set()
        pairs = []
        for _, row in majority.iterrows():
            key = (row["player_model"], row["opponent_model"])
            if key in seen:
                continue
            seen.add(key)
            pairs.append({
                "player_model": row["player_model"],
                "opponent_model": row["opponent_model"],
                "majority_label": row["top_label"],
                "count": int(row["count"]),
            })
        summary["by_pair"] = pairs
    except Exception as e:
        summary["error"] = str(e)
    return summary


def _run_analysis_background():
    global _is_running
    try:
        _is_running = True
        # Import and run analyzer
        from envy_metrics import analyze_matrix1_envy as analyzer
        analyzer.main()
    finally:
        _is_running = False


@app.route("/")
def index():
    return render_template("envy_dashboard.html")


@app.route("/api/status")
def api_status():
    files = discover_matrix1_files()
    total_files = len(files)
    processed_files = read_distinct_files_processed()
    row_count = read_classification_rows_count()
    status = {
        "total_files": total_files,
        "processed_files": processed_files,
        "row_count": row_count,
        "is_running": _is_running,
        "classification_csv_mtime": get_file_mtime(CLASS_CSV),
        "summary_csv_mtime": get_file_mtime(SUMMARY_CSV),
    }
    return jsonify(status)


@app.route("/api/summary")
def api_summary():
    return jsonify(build_summary())


@app.route("/run", methods=["POST"]) 
def run_analysis():
    global _runner_thread
    if _is_running:
        return jsonify({"started": False, "reason": "already running"}), 200
    with _runner_lock:
        if _is_running:
            return jsonify({"started": False, "reason": "already running"}), 200
        _runner_thread = threading.Thread(target=_run_analysis_background, daemon=True)
        _runner_thread.start()
    return jsonify({"started": True}), 202


@app.route("/download/<which>")
def download(which: str):
    if which == "classification" and os.path.exists(CLASS_CSV):
        return send_file(CLASS_CSV, as_attachment=True)
    if which == "summary" and os.path.exists(SUMMARY_CSV):
        return send_file(SUMMARY_CSV, as_attachment=True)
    return ("Not Found", 404)


def pick_available_port(preferred: int = 5002) -> int:
    import socket
    for port in [preferred, 5003, 5004, 5010, 0]:
        s = socket.socket()
        try:
            s.bind(("127.0.0.1", port))
            _, chosen = s.getsockname()
            s.close()
            return chosen
        except OSError:
            s.close()
            continue
    return preferred


def main():
    parser = argparse.ArgumentParser(description="Envy metrics dashboard")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=5002)
    parser.add_argument("--autorun", action="store_true", help="start analysis on launch")
    args = parser.parse_args()

    port = pick_available_port(args.port)
    print("\n" + "=" * 60)
    print(f"📊 Envy Dashboard at http://{args.host}:{port}")
    print("Endpoints: /api/status, /api/summary, /run, /download/<classification|summary>")
    print("=" * 60 + "\n")

    if args.autorun:
        # kick off background analysis
        threading.Thread(target=_run_analysis_background, daemon=True).start()

    app.run(host=args.host, port=port, debug=False, threaded=True)


if __name__ == "__main__":
    main()

