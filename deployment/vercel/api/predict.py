import io
import os
import base64
import json
import traceback

from typing import Dict, Any

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.metrics import accuracy_score, mean_squared_error
import joblib

# Global cache for model to survive warm invocations
MODEL_CACHE = {}


def _read_csv_from_body(body: bytes) -> pd.DataFrame:
    try:
        return pd.read_csv(io.BytesIO(body))
    except Exception:
        # Try decode and read
        text = body.decode('utf-8', errors='ignore')
        return pd.read_csv(io.StringIO(text))


def _plot_histogram(series, title="") -> str:
    plt.figure(figsize=(6, 4))
    sns.histplot(series.dropna(), kde=True)
    plt.title(title)
    buf = io.BytesIO()
    plt.tight_layout()
    plt.savefig(buf, format='png')
    plt.close()
    buf.seek(0)
    return base64.b64encode(buf.read()).decode('ascii')


def _summary_stats(df: pd.DataFrame) -> Dict[str, Any]:
    desc = df.describe(include='all').to_dict()
    missing = df.isna().sum().to_dict()
    types = df.dtypes.apply(lambda x: str(x)).to_dict()
    return {'describe': desc, 'missing': missing, 'dtypes': types}


def train_and_predict(df: pd.DataFrame, target: str, task: str, predict_rows: int = 5):
    X = df.drop(columns=[target])
    y = df[target]
    # Simple preprocessing: drop non-numeric columns
    X = X.select_dtypes(include=[np.number]).fillna(0)
    if X.shape[1] == 0:
        raise ValueError('No numeric features available for modeling')

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    if task == 'classification':
        model = RandomForestClassifier(n_estimators=50, random_state=42)
        model.fit(X_train, y_train)
        preds = model.predict(X_test)
        score = float(accuracy_score(y_test, preds))
    else:
        model = RandomForestRegressor(n_estimators=50, random_state=42)
        model.fit(X_train, y_train)
        preds = model.predict(X_test)
        score = float(mean_squared_error(y_test, preds))

    # Prepare small prediction on head
    small = X.head(predict_rows)
    pred_small = model.predict(small).tolist()

    return model, {'metric': score, 'predictions_sample': pred_small}


def handler(request):
    """Vercel-compatible handler

    Expects a POST with CSV payload as raw body (Content-Type: text/csv) or
    JSON with keys: {"csv_base64": "...", "task": "classification"|"regression", "target": "colname"}
    Returns JSON containing summary stats and base64-encoded PNG(s).
    """
    try:
        method = request.method
        if method != 'POST':
            return {
                'statusCode': 200,
                'headers': {'content-type': 'application/json'},
                'body': json.dumps({'message': 'Send POST with CSV body or JSON payload.'})
            }

        content_type = request.headers.get('content-type', '')
        body = request.get_data() if hasattr(request, 'get_data') else request.body

        # Accept raw CSV body
        if 'text/csv' in content_type or content_type == 'application/csv':
            df = _read_csv_from_body(body)
        else:
            # Try JSON with base64 csv
            payload = None
            try:
                payload = request.get_json()
            except Exception:
                try:
                    payload = json.loads(body.decode('utf-8'))
                except Exception:
                    payload = None

            if payload and isinstance(payload, dict) and 'csv_base64' in payload:
                csv_bytes = base64.b64decode(payload['csv_base64'])
                df = _read_csv_from_body(csv_bytes)
            else:
                # last resort: try parse body directly as CSV
                df = _read_csv_from_body(body)

        summary = _summary_stats(df)

        # Create histogram images for first 3 numeric columns
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        images = {}
        for col in numeric_cols[:3]:
            images[col] = _plot_histogram(df[col], title=f'Histogram: {col}')

        # Optionally run model if requested
        task = None
        target = None
        try:
            payload = request.get_json(silent=True) if hasattr(request, 'get_json') else None
        except Exception:
            payload = None

        if payload and isinstance(payload, dict):
            task = payload.get('task')
            target = payload.get('target')

        model_info = None
        if task and target:
            if target not in df.columns:
                raise ValueError(f'Target column "{target}" not found in CSV')
            if task not in ('classification', 'regression'):
                raise ValueError('task must be "classification" or "regression"')

            model, model_info = train_and_predict(df, target, task)
            # Cache model in memory (not persistent across cold starts)
            MODEL_CACHE['model'] = model

        result = {'summary': summary, 'images_base64': images, 'model': model_info}

        return {
            'statusCode': 200,
            'headers': {'content-type': 'application/json'},
            'body': json.dumps(result)
        }

    except Exception as e:
        tb = traceback.format_exc()
        return {
            'statusCode': 500,
            'headers': {'content-type': 'application/json'},
            'body': json.dumps({'error': str(e), 'trace': tb})
        }
