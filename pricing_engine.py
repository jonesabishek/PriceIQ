import pandas as pd

def load_data(path="amazon.csv"):
    df = pd.read_csv(path, encoding="utf-8-sig")
    df.columns = df.columns.str.strip().str.lower()

    if "product_name" not in df.columns:
        raise ValueError("product_name column missing")

    for col in ["actual_price", "discounted_price"]:
        df[col] = (
            df[col].astype(str)
            .str.replace("₹", "", regex=False)
            .str.replace(",", "", regex=False)
        )
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df["rating"] = pd.to_numeric(df["rating"], errors="coerce").fillna(0)
    df["rating_count"] = pd.to_numeric(df["rating_count"], errors="coerce").fillna(0)

    df.dropna(subset=["product_name", "discounted_price"], inplace=True)
    return df


def analyze_product(product_row):
    rating = product_row["rating"]
    reviews = product_row["rating_count"]

    if rating >= 4.2 and reviews > 5000:
        demand = "High"
        decision = "Increase Price"
    elif rating >= 3.5 and reviews > 1000:
        demand = "Medium"
        decision = "Keep Price"
    else:
        demand = "Low"
        decision = "Decrease Price"

    return demand, decision