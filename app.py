from flask import Flask, render_template, request
import os
import pandas as pd
# Import pricing logic with fallbacks in case module variant differs
try:
    from pricing_engine import pricing_logic
except Exception:
    import pricing_engine as _pe
    if hasattr(_pe, 'pricing_logic'):
        pricing_logic = _pe.pricing_logic
    elif hasattr(_pe, 'analyze_product'):
        def pricing_logic(price, rating, stock, sold):
            demand, decision = _pe.analyze_product({'rating': rating, 'rating_count': sold})
            percent = 15 if decision == 'Increase Price' else (-10 if decision == 'Decrease Price' else 0)
            new_price = round(price + (price * percent / 100), 2)
            return decision, percent, new_price
    else:
        def pricing_logic(price, rating, stock, sold):
            demand = rating * sold

            if demand > 60 and stock < 30:
                percent = 15
                action = "Increase Price"
            elif demand < 30:
                percent = -10
                action = "Decrease Price"
            else:
                percent = 0
                action = "Keep Price"

            new_price = round(price + (price * percent / 100), 2)

            return action, percent, new_price

from ml_model import train_model

app = Flask(__name__)

BASE_DIR = os.path.dirname(__file__)
CSV_PATH = os.path.join(BASE_DIR, "data", "amazon.csv")

try:
    df = pd.read_csv(CSV_PATH)
except Exception as e:
    raise RuntimeError(f"Failed to load CSV at {CSV_PATH}: {e}")

df['discounted_price'] = (
    df['discounted_price']
    .astype(str)
    .str.replace("₹", "")
    .str.replace(",", "")
    .astype(float)
)

# Sanitize numeric columns used by the app
# - rating: can contain non-numeric garbage; coerce to numeric and fill missing with 0
# - rating_count: remove thousands separators and coerce to numeric
df['rating'] = pd.to_numeric(df.get('rating', 0), errors='coerce').fillna(0)
df['rating_count'] = pd.to_numeric(
    df.get('rating_count', '').astype(str).str.replace(',', ''),
    errors='coerce'
).fillna(0)

model = train_model()

@app.route("/")
def dashboard():
    print("DEBUG: received GET / -> dashboard")
    # Compute safe summaries (handle empty or invalid numeric data)
    products = int(df.shape[0])

    avg_price = 0
    if not df['discounted_price'].dropna().empty:
        avg_price = round(df['discounted_price'].mean(), 2)

    avg_rating = 0
    if not df['rating'].dropna().empty:
        avg_rating = round(pd.to_numeric(df['rating'], errors='coerce').mean(), 2)

    summary = {
        "products": products,
        "avg_price": avg_price,
        "avg_rating": avg_rating
    }

    try:
        # Debug stub: return simple text to check response body

        html = render_template("dashboard.html", summary=summary)
        app.logger.info(f"/ rendered {len(html)} bytes")
        return html
    except Exception as e:
        app.logger.exception("Error rendering dashboard")
        return "Server error", 500

@app.route("/analytics")
def analytics():
    print("DEBUG: received GET /analytics")
    products = df['product_name'].head(10).tolist()
    prices = df['discounted_price'].head(10).tolist()

    return render_template(
        "analytics.html",
        products=products,
        prices=prices
    )

@app.route("/search")
def search():
    query = request.args.get("q", "").lower()
    results = []
    
    if query:
        # Simple case-insensitive partial match
        matches = df[df['product_name'].str.lower().str.contains(query, na=False)]
        
        # Limit to top 20 results for performance
        for limit, (index, row) in enumerate(matches.iterrows()):
            if limit >= 20: break
            results.append({
                "id": index,
                "name": row['product_name'],
                "price": row['discounted_price'],
                "rating": row['rating'],
                "reviews": row['rating_count'],
                "image": row.get('img_link', '') # Assuming img_link exists, otherwise empty
            })
            
    return render_template("search.html", results=results, query=query)

@app.route("/product/<int:product_id>")
def product_analysis(product_id):
    try:
        row = df.iloc[product_id]
    except IndexError:
        return "Product not found", 404

    current_price = float(row['discounted_price'])
    rating = float(row['rating'])
    reviews = float(row['rating_count'])
    
    # Heuristic adjustment for the existing pricing logic
    if rating >= 4.0:
        sim_sold = 50 
        sim_stock = 10 # Low stock, high demand -> Increase
    else:
        sim_sold = 5
        sim_stock = 50 # High stock, low demand -> Decrease
        
    action, percent, new_price = pricing_logic(current_price, rating, stock=sim_stock, sold=sim_sold)
    
    product_data = {
        "name": row['product_name'],
        "current_price": current_price,
        "rating": rating,
        "reviews": reviews,
        "category": row.get('category', 'General'),
        "id": product_id
    }
    
    analysis = {
        "action": action,
        "percent": percent,
        "new_price": new_price,
        "reason": f"Rating of {rating} with {int(reviews)} reviews indicates {action.lower().split(' ')[0]} demand."
    }
    
    return render_template("product_analysis.html", product=product_data, analysis=analysis)

@app.route("/health")
def health():
    """Simple health endpoint for debugging and CI checks."""
    print("DEBUG: received GET /health")
    app.logger.info("/health requested")
    return "OK", 200

@app.route('/raw_dashboard')
def raw_dashboard():
    """Return the dashboard HTML without base layout for quick debugging."""
    print("DEBUG: received GET /raw_dashboard")
    from flask import render_template_string
    raw = open('templates/dashboard.html', encoding='utf-8').read()
    print(f"DEBUG: raw template length {len(raw)}")
    print(f"DEBUG: raw template preview: {raw[:200]!r}")
    html = render_template_string(raw)
    print(f"DEBUG: rendered HTML length {len(html)}")
    app.logger.info(f"/raw_dashboard returned {len(html)} bytes")
    return html

@app.before_request
def log_request_info():
    app.logger.info(f"Request: {request.method} {request.path}")

if __name__ == "__main__":
    # Run without the reloader to avoid background detaching issues on Windows
    app.logger.info('Starting app (no reloader)')
    # Bind to all interfaces to avoid IPv4/IPv6 or loopback mismatch on some Windows setups
    app.run(host='0.0.0.0', port=5000, debug=True, use_reloader=False)
