"""Flag anomalies in a column of operational data.

It computes a z-score for each row against the column's mean and standard
deviation and flags anything past a threshold. Plain statistics, no model
needed. The optional --explain flag asks Claude to write a short plain-English
note about what was flagged, which is handy for a daily ops summary.

Usage:
    python watch.py sample_data.csv orders
    python watch.py sample_data.csv refunds --threshold 2.5
    python watch.py sample_data.csv orders --explain
"""

import argparse
import os
import sys

import pandas as pd


def find_anomalies(df, column, threshold=3.0):
    series = df[column].astype(float)
    std = series.std()
    if std == 0:
        return df.iloc[0:0]  # everything identical, nothing to flag

    scores = (series - series.mean()) / std
    mask = scores.abs() >= threshold
    out = df[mask].copy()
    out["z_score"] = scores[mask].round(2)
    return out


def explain(column, flagged):
    import anthropic

    rows = flagged.to_csv(index=False)
    client = anthropic.Anthropic()
    model = os.environ.get("TAYCON_MODEL", "claude-sonnet-4-6")
    message = client.messages.create(
        model=model,
        max_tokens=400,
        messages=[
            {
                "role": "user",
                "content": (
                    f"These rows were flagged as outliers in the '{column}' column "
                    f"of an operations report. Write two or three sentences a manager "
                    f"could read in a morning summary. Do not guess at causes you "
                    f"cannot see in the data.\n\n{rows}"
                ),
            }
        ],
    )
    return "".join(b.text for b in message.content if b.type == "text").strip()


def main():
    parser = argparse.ArgumentParser(description="Flag outliers in a CSV column.")
    parser.add_argument("csv", help="Path to a CSV file.")
    parser.add_argument("column", help="Name of the numeric column to check.")
    parser.add_argument("--threshold", type=float, default=3.0, help="Z-score cutoff. Default 3.0.")
    parser.add_argument("--explain", action="store_true", help="Add a plain-English note via Claude.")
    args = parser.parse_args()

    df = pd.read_csv(args.csv)
    if args.column not in df.columns:
        sys.exit(f"Column '{args.column}' not found. Columns are: {', '.join(df.columns)}")

    flagged = find_anomalies(df, args.column, args.threshold)

    if flagged.empty:
        print(f"No anomalies in '{args.column}' at threshold {args.threshold}.")
        return

    print(f"Flagged {len(flagged)} row(s) in '{args.column}':\n")
    print(flagged.to_string(index=False))

    if args.explain:
        if not os.environ.get("ANTHROPIC_API_KEY"):
            sys.exit("\n--explain needs ANTHROPIC_API_KEY set.")
        print("\nSummary:\n" + explain(args.column, flagged))


if __name__ == "__main__":
    main()
