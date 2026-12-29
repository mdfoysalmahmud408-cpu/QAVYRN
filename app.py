import os
import json
import sqlite3
import secrets
from functools import wraps
from flask import (
    Flask, render_template, request, jsonify, redirect,
    url_for, session, flash
)

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.environ.get("COOKIE_SECURE", "false").lower() == "true",
)

DATABASE = os.environ.get("DATABASE_PATH", "qavyrn_orders.db")

products = [
    {"id": 1, "name": "Classic White T-Shirt", "category": "Men", "price": 1200,
     "image": "https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?w=600"},
    {"id": 2, "name": "Premium Casual Shirt", "category": "Men", "price": 2200,
     "image": "https://images.unsplash.com/photo-1598033129183-c4f50c736f10?w=600"},
    {"id": 3, "name": "Women's Fashion Top", "category": "Women", "price": 1800,
     "image": "https://images.unsplash.com/photo-1551163943-3f6a855d1153?w=600"},
    {"id": 4, "name": "Elegant Fashion Bag", "category": "Bags & Accessories", "price": 2500,
     "image": "https://images.unsplash.com/photo-1584917865442-de89df76afd3?w=600"},
    {"id": 5, "name": "Modern Sneakers", "category": "Shoes", "price": 3500,
     "image": "https://images.unsplash.com/photo-1549298916-b41d501d3772?w=600"},
    {"id": 6, "name": "Elegant Women's Dress", "category": "Women", "price": 3200,
     "image": "https://images.unsplash.com/photo-1539008835657-9e8e9680c956?w=600"},
]

def get_db():
    connection = sqlite3.connect(DATABASE, timeout=20)
    connection.row_factory = sqlite3.Row
    return connection

def init_db():
    connection = get_db()
    connection.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT NOT NULL,
            phone TEXT NOT NULL,
            address TEXT NOT NULL,
            items TEXT NOT NULL,
            total INTEGER NOT NULL,
            payment_method TEXT NOT NULL,
            order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            status TEXT DEFAULT 'Pending'
        )
    """)
    columns = [row["name"] for row in connection.execute("PRAGMA table_info(orders)").fetchall()]
    if "status" not in columns:
        connection.execute("ALTER TABLE orders ADD COLUMN status TEXT DEFAULT 'Pending'")
    connection.commit()
    connection.close()

def csrf_token():
    if "_csrf_token" not in session:
        session["_csrf_token"] = secrets.token_urlsafe(32)
    return session["_csrf_token"]

def valid_csrf():
    submitted = request.form.get("csrf_token", "")
    saved = session.get("_csrf_token", "")
    return bool(saved and submitted and secrets.compare_digest(saved, submitted))

def admin_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("admin_logged_in"):
            return redirect(url_for("admin_login", next=request.path))
        return view(*args, **kwargs)
    return wrapped

@app.route("/")
def home():
    return render_template("index.html", products=products)

@app.route("/place-order", methods=["POST"])
def place_order():
    data = request.get_json(silent=True) or {}
    name = str(data.get("name", "")).strip()
    phone = str(data.get("phone", "")).strip()
    address = str(data.get("address", "")).strip()
    cart = data.get("cart", [])
    payment = data.get("payment", "Cash on Delivery")

    if not name or not phone or not address:
        return jsonify(success=False, message="Please fill in all information."), 400
    if not phone.isdigit() or len(phone) != 11 or not phone.startswith("01"):
        return jsonify(success=False, message="Enter a valid 11-digit mobile number."), 400
    if not isinstance(cart, list) or not cart or len(cart) > 50:
        return jsonify(success=False, message="Your cart is empty or invalid."), 400
    if payment != "Cash on Delivery":
        return jsonify(success=False, message="Invalid payment method."), 400

    order_items = []
    total = 0
    for item in cart:
        try:
            product_id = int(item["id"])
            quantity = int(item["quantity"])
            product = next((p for p in products if p["id"] == product_id), None)
            if product is None or quantity < 1 or quantity > 100:
                raise ValueError
        except (KeyError, TypeError, ValueError):
            return jsonify(success=False, message="Invalid product information."), 400
        order_items.append({
            "id": product["id"], "name": product["name"],
            "price": product["price"], "quantity": quantity
        })
        total += product["price"] * quantity

    connection = get_db()
    cursor = connection.execute("""
        INSERT INTO orders
        (customer_name, phone, address, items, total, payment_method, status)
        VALUES (?, ?, ?, ?, ?, ?, 'Pending')
    """, (name, phone, address, json.dumps(order_items), total, payment))
    order_id = cursor.lastrowid
    connection.commit()
    connection.close()

    return jsonify(success=True, message="Order placed successfully!",
                   order_id=order_id, total=total)

@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if session.get("admin_logged_in"):
        return redirect(url_for("admin_orders"))

    if request.method == "POST":
        if not valid_csrf():
            return render_template("admin_login.html", error="Session expired. Please try again.",
                                   csrf_token=csrf_token()), 400

        username = os.environ.get("ADMIN_USERNAME")
        password = os.environ.get("ADMIN_PASSWORD")
        if not username or not password:
            return render_template(
                "admin_login.html",
                error="Admin login is not configured yet. Set ADMIN_USERNAME and ADMIN_PASSWORD in Render environment variables.",
                csrf_token=csrf_token()
            ), 503

        entered_username = request.form.get("username", "")
        entered_password = request.form.get("password", "")
        if secrets.compare_digest(entered_username, username) and secrets.compare_digest(entered_password, password):
            session.clear()
            session["admin_logged_in"] = True
            session["_csrf_token"] = secrets.token_urlsafe(32)
            return redirect(url_for("admin_orders"))

        return render_template("admin_login.html", error="Incorrect username or password.",
                               csrf_token=csrf_token()), 401

    return render_template("admin_login.html", error=None, csrf_token=csrf_token())

@app.route("/admin/logout", methods=["POST"])
@admin_required
def admin_logout():
    if not valid_csrf():
        return "Invalid security token. Please refresh and try again.", 400
    session.clear()
    return redirect(url_for("admin_login"))

@app.route("/admin/orders")
@admin_required
def admin_orders():
    connection = get_db()
    orders = connection.execute("SELECT * FROM orders ORDER BY id DESC").fetchall()
    connection.close()

    order_list = []
    for order in orders:
        order_data = dict(order)
        try:
            order_data["items"] = json.loads(order_data["items"])
        except (TypeError, json.JSONDecodeError):
            order_data["items"] = []
        order_list.append(order_data)

    return render_template("admin_orders.html", orders=order_list,
                           csrf_token=csrf_token())

@app.route("/admin/update-status/<int:order_id>", methods=["POST"])
@admin_required
def update_order_status(order_id):
    if not valid_csrf():
        return "Invalid security token. Please refresh and try again.", 400

    new_status = request.form.get("status", "")
    allowed_statuses = {"Pending", "Confirmed", "Delivered", "Cancelled"}
    if new_status not in allowed_statuses:
        return "Invalid order status", 400

    connection = get_db()
    connection.execute("UPDATE orders SET status = ? WHERE id = ?", (new_status, order_id))
    connection.commit()
    connection.close()
    return redirect(url_for("admin_orders"))

@app.context_processor
def inject_template_helpers():
    return {"csrf_token": csrf_token}

init_db()

if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")
