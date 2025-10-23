import pandas as pd
import os

def load_sentiment_data(path="data/real_madrid_sentiment.csv"):
    """
    Load and preprocess the Real Madrid sentiment dataset.
    Ensures proper datatypes and cleans text for Streamlit dashboard use.
    """

    if not os.path.exists(path):
        print(f"❌ File not found: {path}")
        return pd.DataFrame()

    try:
        df = pd.read_csv(path)
    except Exception as e:
        print(f"⚠️ Error reading file: {e}")
        return pd.DataFrame()

    # --- Basic Cleaning ---
    if "date" in df.columns:
        df["date"] = pd.to_datetime(df["date"], errors="coerce")

    for col in ["sentiment_score", "engagement"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    if "text" in df.columns:
        df["text"] = df["text"].fillna("").astype(str).str.strip()

    if "player" in df.columns:
        df["player"] = df["player"].fillna("Unknown").astype(str).str.strip()

    # --- Drop rows missing essentials ---
    essential_cols = ["date", "player", "sentiment_score", "sentiment_label"]
    df = df.dropna(subset=essential_cols)

    return df
