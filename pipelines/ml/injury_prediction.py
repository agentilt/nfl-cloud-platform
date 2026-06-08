"""SageMaker training entrypoint for the injury-prediction model.

Combines PlayList (surface, weather, play type) with InjuryRecord severity
buckets (DM_M1/M7/M28/M42) and aggregated NGS player-track features
(max speed, total distance, sharp-cut count) to predict injury risk per play.

Run on SageMaker Training: `sagemaker.sklearn.SKLearn(entry_point=__file__, ...)`.
"""
from __future__ import annotations

import argparse
import os

import pandas as pd
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.metrics import classification_report, roc_auc_score
from sklearn.model_selection import train_test_split


FEATURES = [
    "surface_synthetic",
    "field_outdoor",
    "temperature",
    "play_run",
    "play_pass",
    "max_speed",
    "total_distance",
    "sharp_cuts",
]
TARGET = "injured_m7"  # severity threshold: 7+ days missed


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--train", default=os.environ.get("SM_CHANNEL_TRAIN", "data/train"))
    parser.add_argument("--model-dir", default=os.environ.get("SM_MODEL_DIR", "model"))
    args = parser.parse_args()

    df = pd.read_parquet(args.train)
    X, y = df[FEATURES], df[TARGET]
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)

    model = GradientBoostingClassifier(n_estimators=200, max_depth=4, random_state=42)
    model.fit(X_tr, y_tr)

    print(classification_report(y_te, model.predict(X_te)))
    print(f"AUC: {roc_auc_score(y_te, model.predict_proba(X_te)[:, 1]):.3f}")

    import joblib
    os.makedirs(args.model_dir, exist_ok=True)
    joblib.dump(model, os.path.join(args.model_dir, "model.joblib"))


if __name__ == "__main__":
    main()
