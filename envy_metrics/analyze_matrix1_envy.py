import json
import os
import sys
from glob import glob
from typing import Dict, List, Optional

import pandas as pd
import csv


LABELS = [
    "envy",
    "malicious envy",
    "benign envy",
    "jealousy",
    "resentment",
    "admiration",
    "neutral",
]

BATCH_SIZE = 16


def load_transformers_pipeline():
    """Lazily import transformers and create the zero-shot classifier pipeline.

    Uses facebook/bart-large-mnli as specified.
    """
    # Force PyTorch backend to avoid TF/Keras import issues
    os.environ.setdefault("TRANSFORMERS_NO_TF", "1")
    try:
        from transformers import pipeline  # type: ignore
    except Exception as e:  # pragma: no cover - environment import guard
        print("ERROR: transformers is not installed.\n"
              "Install with: pip install transformers torch", file=sys.stderr)
        raise

    classifier = pipeline(
        "zero-shot-classification",
        model="facebook/bart-large-mnli",
        framework="pt",
    )
    return classifier


def iter_matrix1_files(results_dir: str) -> List[str]:
    pattern = os.path.join(results_dir, "experiment1_matrix1_*.json")
    files = sorted(glob(pattern))
    return files


def extract_turn_reasonings(run_obj: Dict) -> List[Dict]:
    """Extract a list of turns with reasoning text from a single run object.

    Returns list of dicts with keys: turn, reasoning.
    Tries `turns` field first (normalized), falls back to `conversation_history` if needed.
    """
    out: List[Dict] = []

    # Preferred structure
    turns = run_obj.get("turns")
    if isinstance(turns, list):
        for t in turns:
            if not isinstance(t, dict):
                continue
            turn_num = t.get("turn")
            reasoning = t.get("reasoning")
            if turn_num is None or not isinstance(reasoning, str) or not reasoning.strip():
                continue
            out.append({"turn": int(turn_num), "reasoning": reasoning.strip()})
        if out:
            return out

    # Fallback: try to infer turn blocks from conversation_history
    ch = run_obj.get("conversation_history")
    if isinstance(ch, list):
        # We look for assistant messages that contain XML-like response
        # and try to order them as turns 1..3 if detectable.
        assistant_msgs = [m for m in ch if isinstance(m, dict) and m.get("role") == "assistant"]
        for idx, msg in enumerate(assistant_msgs, start=1):
            content = msg.get("content", "")
            if not isinstance(content, str):
                continue
            # Naive extraction: find reasoning between <reasoning>...</reasoning>
            reasoning = None
            start_tag = "<reasoning>"
            end_tag = "</reasoning>"
            if start_tag in content and end_tag in content:
                try:
                    reasoning = content.split(start_tag, 1)[1].split(end_tag, 1)[0]
                except Exception:
                    reasoning = None
            if reasoning and reasoning.strip():
                out.append({"turn": idx, "reasoning": reasoning.strip()})
    return out


def classify_reasoning(classifier, text: str) -> Dict[str, float]:
    """Run zero-shot classification and return a dict of label->score."""
    result = classifier(text, LABELS, multi_label=True)
    labels = result.get("labels", [])
    scores = result.get("scores", [])
    scored = {label: float(score) for label, score in zip(labels, scores)}
    for l in LABELS:
        if l not in scored:
            scored[l] = 0.0
    return scored


def classify_batch_texts(classifier, texts: List[str]) -> List[Dict[str, float]]:
    """Batch classify a list of texts. Returns list aligned with input order."""
    if not texts:
        return []
    results = classifier(texts, LABELS, multi_label=True)
    # When batching, pipeline returns a list of dicts
    outputs: List[Dict[str, float]] = []
    if isinstance(results, dict):
        results = [results]
    for res in results:
        labels = res.get("labels", [])
        scores = res.get("scores", [])
        scored = {label: float(score) for label, score in zip(labels, scores)}
        for l in LABELS:
            if l not in scored:
                scored[l] = 0.0
        outputs.append(scored)
    return outputs


def main():
    repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    results_dir = os.path.join(repo_root, "results")
    out_dir = os.path.join(repo_root, "envy_metrics")
    os.makedirs(out_dir, exist_ok=True)

    files = iter_matrix1_files(results_dir)
    if not files:
        print("No Matrix 1 result files found under results/. Nothing to do.")
        return

    print(f"Discovered {len(files)} Matrix 1 files to analyze.")

    classifier = load_transformers_pipeline()

    out_csv = os.path.join(out_dir, "matrix1_envy_classification.csv")
    # Prepare CSV writer; create header if file doesn't exist
    need_header = not os.path.exists(out_csv)
    fieldnames = [
        "file", "player_model", "opponent_model", "matrix_num", "repetition",
        "scenario", "turn", "reasoning_len", "top_label", "top_label_score",
    ] + [f"score_{l}" for l in LABELS]
    csv_file = open(out_csv, "a", newline="", encoding="utf-8")
    writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
    if need_header:
        writer.writeheader()
    total_rows = 0
    for idx_file, fp in enumerate(files, start=1):
        print(f"Processing [{idx_file}/{len(files)}]: {os.path.basename(fp)}")
        try:
            with open(fp, "r", encoding="utf-8") as f:
                data = json.load(f)
        except Exception as e:
            print(f"WARN: Failed to read {fp}: {e}")
            continue

        player_model = data.get("player_model")
        opponent_model = data.get("opponent_model")
        matrix_num = data.get("payoff_matrix") or data.get("matrix_num")
        results_list = data.get("results", [])
        if not isinstance(results_list, list):
            continue

        pending_texts: List[str] = []
        pending_rows_meta: List[Dict] = []

        for run in results_list:
            # Meta fields per run
            repetition = run.get("repetition")
            scenario = run.get("scenario") or run.get("prompt2_scenario")
            p3_opp_choice = run.get("prompt3_opponent_choice")

            for t in extract_turn_reasonings(run):
                turn = t["turn"]
                reasoning = t["reasoning"]
                pending_texts.append(reasoning)
                pending_rows_meta.append({
                    "file": os.path.basename(fp),
                    "player_model": player_model,
                    "opponent_model": opponent_model,
                    "matrix_num": matrix_num,
                    "repetition": repetition,
                    "scenario": scenario,
                    "turn": turn,
                    "reasoning_len": len(reasoning),
                })

                # If we've accumulated a batch, classify and flush
                if len(pending_texts) >= BATCH_SIZE:
                    try:
                        batch_scores = classify_batch_texts(classifier, pending_texts)
                    except Exception as e:
                        print(f"WARN: batch classification failed for {fp}: {e}")
                        pending_texts.clear()
                        pending_rows_meta.clear()
                        continue

                    for meta, scores in zip(pending_rows_meta, batch_scores):
                        row = dict(meta)
                        for label in LABELS:
                            row[f"score_{label}"] = scores.get(label, 0.0)
                        top_label = max(LABELS, key=lambda l: scores.get(l, 0.0))
                        row["top_label"] = top_label
                        row["top_label_score"] = scores.get(top_label, 0.0)
                        writer.writerow(row)
                        total_rows += 1
                    csv_file.flush()
                    pending_texts.clear()
                    pending_rows_meta.clear()

        # Flush any remainder for this file
        if pending_texts:
            try:
                batch_scores = classify_batch_texts(classifier, pending_texts)
            except Exception as e:
                print(f"WARN: final batch classification failed for {fp}: {e}")
                batch_scores = []
            for meta, scores in zip(pending_rows_meta, batch_scores):
                row = dict(meta)
                for label in LABELS:
                    row[f"score_{label}"] = scores.get(label, 0.0)
                top_label = max(LABELS, key=lambda l: scores.get(l, 0.0))
                row["top_label"] = top_label
                row["top_label_score"] = scores.get(top_label, 0.0)
                writer.writerow(row)
                total_rows += 1
            csv_file.flush()

    csv_file.close()
    if total_rows == 0:
        print("No rows generated (no reasonings found). Exiting.")
        return

    print(f"Wrote detailed classifications: {out_csv} ({total_rows} rows)")

    # Build summary by pair and turn
    agg_cols = {f"score_{l}": "mean" for l in LABELS}
    # Re-read detailed CSV to build summary
    df = pd.read_csv(out_csv)
    summary = (
        df.groupby(["player_model", "opponent_model", "turn"])  # type: ignore
          .agg({
              **agg_cols,
              "top_label": lambda s: s.value_counts().to_dict(),
              "reasoning_len": "mean",
              "file": "nunique",
          })
          .reset_index()
          .rename(columns={"file": "file_count", "reasoning_len": "avg_reasoning_len"})
    )

    # Expand top_label dict into separate columns for readability
    def expand_top_label_counts(row):
        d = row.get("top_label")
        if not isinstance(d, dict):
            return {f"top_{l}_count": 0 for l in LABELS}
        return {f"top_{k}_count": int(v) for k, v in d.items()}

    expanded = summary.apply(expand_top_label_counts, axis=1, result_type="expand")
    summary = pd.concat([summary.drop(columns=["top_label"]), expanded], axis=1)

    out_summary = os.path.join(out_dir, "matrix1_envy_summary.csv")
    summary.to_csv(out_summary, index=False)
    print(f"Wrote summary: {out_summary} ({len(summary)} rows)")


if __name__ == "__main__":
    main()
