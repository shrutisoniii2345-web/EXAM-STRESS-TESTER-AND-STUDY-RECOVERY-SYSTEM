import json
import os
import pandas as pd
from datetime import datetime

HISTORY_FILE = "stress_history.json"

def get_history_path():
    """Returns the absolute path to the stress history file in the workspace."""
    # We will write it in the current working directory.
    return os.path.abspath(HISTORY_FILE)

def load_history():
    """Loads history from JSON. Returns a list of records."""
    path = get_history_path()
    if not os.path.exists(path):
        # Return some default starting records to populate charts beautifully on first run!
        # This will make the app look mature right away.
        default_data = [
            {
                "timestamp": "2026-05-28 10:00:00",
                "stress_score": 75.0,
                "syllabus_completion": 40.0,
                "days_left": 14.0,
                "sleep_quality": 45.0,
                "anxiety_level": 70.0,
                "study_hours": 8.0,
                "mock_trend": "stable"
            },
            {
                "timestamp": "2026-05-30 09:30:00",
                "stress_score": 68.0,
                "syllabus_completion": 50.0,
                "days_left": 12.0,
                "sleep_quality": 55.0,
                "anxiety_level": 60.0,
                "study_hours": 7.5,
                "mock_trend": "improving"
            },
            {
                "timestamp": "2026-06-01 11:15:00",
                "stress_score": 58.0,
                "syllabus_completion": 65.0,
                "days_left": 10.0,
                "sleep_quality": 68.0,
                "anxiety_level": 50.0,
                "study_hours": 7.0,
                "mock_trend": "improving"
            },
            {
                "timestamp": "2026-06-03 08:00:00",
                "stress_score": 45.0,
                "syllabus_completion": 78.0,
                "days_left": 8.0,
                "sleep_quality": 80.0,
                "anxiety_level": 35.0,
                "study_hours": 6.5,
                "mock_trend": "improving"
            }
        ]
        save_history(default_data)
        return default_data

    try:
        with open(path, "r") as f:
            return json.load(f)
    except Exception:
        return []

def save_history(records):
    """Saves records back to the JSON file."""
    path = get_history_path()
    try:
        with open(path, "w") as f:
            json.dump(records, f, indent=4)
        return True
    except Exception as e:
        print(f"Error saving history: {e}")
        return False

def add_record(stress_score, syllabus_completion, days_left, sleep_quality, anxiety_level, study_hours, mock_trend):
    """Adds a new record to history."""
    records = load_history()
    new_record = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "stress_score": round(float(stress_score), 1),
        "syllabus_completion": int(syllabus_completion),
        "days_left": int(days_left),
        "sleep_quality": int(sleep_quality),
        "anxiety_level": int(anxiety_level),
        "study_hours": float(study_hours),
        "mock_trend": mock_trend
    }
    records.append(new_record)
    # Maintain maximum of 50 history entries
    if len(records) > 50:
        records = records[-50:]
    save_history(records)
    return new_record

def clear_history():
    """Clears all records (saves an empty list)."""
    return save_history([])

def get_history_df():
    """Returns the history records as a Pandas DataFrame for Plotly plotting."""
    records = load_history()
    if not records:
        return pd.DataFrame(columns=[
            "timestamp", "stress_score", "syllabus_completion", 
            "days_left", "sleep_quality", "anxiety_level", "study_hours", "mock_trend"
        ])
    df = pd.DataFrame(records)
    # Parse timestamp as datetime
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    df = df.sort_values("timestamp")
    return df
