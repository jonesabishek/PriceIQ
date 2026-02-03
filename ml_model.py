import os
import pandas as pd
from sklearn.linear_model import LinearRegression

def train_model(csv_path=None):
    if csv_path is None:
        base = os.path.dirname(__file__)
        csv_path = os.path.join(base, "data", "amazon.csv")

    try:
        df = pd.read_csv(csv_path)
    except Exception as e:
        raise RuntimeError(f"Failed to load CSV at {csv_path}: {e}")

    df['discounted_price'] = (
        df['discounted_price']
        .astype(str)
        .str.replace("₹", "")
        .str.replace(",", "")
        .astype(float)
    )

    # Ensure rating and rating_count are numeric
    df['rating'] = pd.to_numeric(df.get('rating', 0), errors='coerce').fillna(0)
    df['rating_count'] = pd.to_numeric(
        df.get('rating_count', '').astype(str).str.replace(',', ''),
        errors='coerce'
    ).fillna(0)

    X = df[['rating', 'rating_count']]
    y = df['discounted_price']

    model = LinearRegression()
    model.fit(X, y)

    return model
