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
    {"id": 1, "name": "Classic T-Shirt", "category": "Men", "price": 873, "image": "https://picsum.photos/seed/qavyrn-product-1/600/600"},
    {"id": 2, "name": "Classic Casual Shirt", "category": "Men", "price": 1046, "image": "https://picsum.photos/seed/qavyrn-product-2/600/600"},
    {"id": 3, "name": "Classic Polo Shirt", "category": "Men", "price": 1219, "image": "https://picsum.photos/seed/qavyrn-product-3/600/600"},
    {"id": 4, "name": "Classic Hoodie", "category": "Men", "price": 1392, "image": "https://picsum.photos/seed/qavyrn-product-4/600/600"},
    {"id": 5, "name": "Classic Jacket", "category": "Men", "price": 1565, "image": "https://picsum.photos/seed/qavyrn-product-5/600/600"},
    {"id": 6, "name": "Classic Jeans", "category": "Men", "price": 1738, "image": "https://picsum.photos/seed/qavyrn-product-6/600/600"},
    {"id": 7, "name": "Classic Chino Pants", "category": "Men", "price": 1911, "image": "https://picsum.photos/seed/qavyrn-product-7/600/600"},
    {"id": 8, "name": "Classic Sweatshirt", "category": "Men", "price": 2084, "image": "https://picsum.photos/seed/qavyrn-product-8/600/600"},
    {"id": 9, "name": "Classic Formal Shirt", "category": "Men", "price": 2257, "image": "https://picsum.photos/seed/qavyrn-product-9/600/600"},
    {"id": 10, "name": "Classic Shorts", "category": "Men", "price": 2430, "image": "https://picsum.photos/seed/qavyrn-product-10/600/600"},
    {"id": 11, "name": "Elegant Fashion Top", "category": "Women", "price": 923, "image": "https://picsum.photos/seed/qavyrn-product-51/600/600"},
    {"id": 12, "name": "Elegant Kurti", "category": "Women", "price": 1096, "image": "https://picsum.photos/seed/qavyrn-product-52/600/600"},
    {"id": 13, "name": "Elegant Dress", "category": "Women", "price": 1269, "image": "https://picsum.photos/seed/qavyrn-product-53/600/600"},
    {"id": 14, "name": "Elegant Blouse", "category": "Women", "price": 1442, "image": "https://picsum.photos/seed/qavyrn-product-54/600/600"},
    {"id": 15, "name": "Elegant Cardigan", "category": "Women", "price": 1615, "image": "https://picsum.photos/seed/qavyrn-product-55/600/600"},
    {"id": 16, "name": "Elegant Jeans", "category": "Women", "price": 1788, "image": "https://picsum.photos/seed/qavyrn-product-56/600/600"},
    {"id": 17, "name": "Elegant Skirt", "category": "Women", "price": 1961, "image": "https://picsum.photos/seed/qavyrn-product-57/600/600"},
    {"id": 18, "name": "Elegant Jumpsuit", "category": "Women", "price": 2134, "image": "https://picsum.photos/seed/qavyrn-product-58/600/600"},
    {"id": 19, "name": "Elegant Sweater", "category": "Women", "price": 2307, "image": "https://picsum.photos/seed/qavyrn-product-59/600/600"},
    {"id": 20, "name": "Elegant Tunic", "category": "Women", "price": 2480, "image": "https://picsum.photos/seed/qavyrn-product-60/600/600"},
    {"id": 21, "name": "Urban Sneakers", "category": "Shoes", "price": 973, "image": "https://picsum.photos/seed/qavyrn-product-101/600/600"},
    {"id": 22, "name": "Urban Running Shoes", "category": "Shoes", "price": 1146, "image": "https://picsum.photos/seed/qavyrn-product-102/600/600"},
    {"id": 23, "name": "Urban Casual Shoes", "category": "Shoes", "price": 1319, "image": "https://picsum.photos/seed/qavyrn-product-103/600/600"},
    {"id": 24, "name": "Urban Loafers", "category": "Shoes", "price": 1492, "image": "https://picsum.photos/seed/qavyrn-product-104/600/600"},
    {"id": 25, "name": "Urban Formal Shoes", "category": "Shoes", "price": 1665, "image": "https://picsum.photos/seed/qavyrn-product-105/600/600"},
    {"id": 26, "name": "Urban Canvas Shoes", "category": "Shoes", "price": 1838, "image": "https://picsum.photos/seed/qavyrn-product-106/600/600"},
    {"id": 27, "name": "Urban Slip-ons", "category": "Shoes", "price": 2011, "image": "https://picsum.photos/seed/qavyrn-product-107/600/600"},
    {"id": 28, "name": "Urban Walking Shoes", "category": "Shoes", "price": 2184, "image": "https://picsum.photos/seed/qavyrn-product-108/600/600"},
    {"id": 29, "name": "Urban Boots", "category": "Shoes", "price": 2357, "image": "https://picsum.photos/seed/qavyrn-product-109/600/600"},
    {"id": 30, "name": "Urban Sandals", "category": "Shoes", "price": 2530, "image": "https://picsum.photos/seed/qavyrn-product-110/600/600"},
    {"id": 31, "name": "Elegant Handbag", "category": "Bags & Accessories", "price": 1023, "image": "https://picsum.photos/seed/qavyrn-product-151/600/600"},
    {"id": 32, "name": "Elegant Backpack", "category": "Bags & Accessories", "price": 1196, "image": "https://picsum.photos/seed/qavyrn-product-152/600/600"},
    {"id": 33, "name": "Elegant Crossbody Bag", "category": "Bags & Accessories", "price": 1369, "image": "https://picsum.photos/seed/qavyrn-product-153/600/600"},
    {"id": 34, "name": "Elegant Wallet", "category": "Bags & Accessories", "price": 1542, "image": "https://picsum.photos/seed/qavyrn-product-154/600/600"},
    {"id": 35, "name": "Elegant Tote Bag", "category": "Bags & Accessories", "price": 1715, "image": "https://picsum.photos/seed/qavyrn-product-155/600/600"},
    {"id": 36, "name": "Elegant Belt", "category": "Bags & Accessories", "price": 1888, "image": "https://picsum.photos/seed/qavyrn-product-156/600/600"},
    {"id": 37, "name": "Elegant Cap", "category": "Bags & Accessories", "price": 2061, "image": "https://picsum.photos/seed/qavyrn-product-157/600/600"},
    {"id": 38, "name": "Elegant Sunglasses", "category": "Bags & Accessories", "price": 2234, "image": "https://picsum.photos/seed/qavyrn-product-158/600/600"},
    {"id": 39, "name": "Elegant Travel Bag", "category": "Bags & Accessories", "price": 2407, "image": "https://picsum.photos/seed/qavyrn-product-159/600/600"},
    {"id": 40, "name": "Elegant Clutch", "category": "Bags & Accessories", "price": 2580, "image": "https://picsum.photos/seed/qavyrn-product-160/600/600"},
]
# Product-only artwork: clean category illustrations, no models or people.
from urllib.parse import quote

def product_artwork(product):
    category = product["category"]
    name = product["name"]
    palette = ["#c9a45c", "#e2c47f", "#8b9aa8", "#b7a58a", "#68766c",
               "#a87969", "#d0c5b4", "#7d8190", "#9b835c", "#c4a4a4"]
    color = palette[(product["id"] - 1) % len(palette)]
    if category == "Shoes":
        shape = f'<path d="M75 190 Q105 185 125 145 L150 95 Q160 85 170 105 L195 150 Q220 165 260 170 Q280 175 282 195 L280 210 L75 210 Q60 205 75 190Z" fill="{color}" stroke="#f4e5c2" stroke-width="5"/><path d="M75 210 Q170 220 280 210" fill="none" stroke="#f4e5c2" stroke-width="5"/><path d="M150 150 L190 165 M145 165 L195 180" stroke="#17120c" stroke-width="5"/>'
    elif category == "Bags & Accessories":
        shape = f'<path d="M105 115 Q105 55 175 55 Q245 55 245 115" fill="none" stroke="{color}" stroke-width="16"/><rect x="75" y="110" width="200" height="145" rx="18" fill="{color}" stroke="#f4e5c2" stroke-width="5"/><path d="M75 155 H275" stroke="#17120c" stroke-width="5"/><rect x="155" y="165" width="40" height="32" rx="5" fill="#17120c" stroke="#f4e5c2" stroke-width="3"/>'
    else:
        shape = f'<path d="M120 65 L155 45 Q175 65 195 45 L230 65 L280 115 L250 145 L230 125 L230 255 L120 255 L120 125 L100 145 L70 115Z" fill="{color}" stroke="#f4e5c2" stroke-width="5"/><path d="M155 48 Q175 90 195 48" fill="none" stroke="#17120c" stroke-width="5"/><path d="M175 90 V255" stroke="#17120c" stroke-width="4"/>'
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 350 300"><defs><linearGradient id="bg" x2="1" y2="1"><stop stop-color="#262018"/><stop offset="1" stop-color="#0c0c0c"/></linearGradient><filter id="s"><feGaussianBlur stdDeviation="8"/></filter></defs><rect width="350" height="300" fill="url(#bg)"/><ellipse cx="175" cy="250" rx="115" ry="13" fill="#000" opacity=".55" filter="url(#s)"/>{shape}<text x="175" y="285" fill="#c9a45c" font-family="Arial,sans-serif" font-size="11" text-anchor="middle" letter-spacing="3">QAVYRN  •  {category.upper().replace("&", "&amp;")}</text></svg>'
    return "data:image/svg+xml;utf8," + quote(svg)

for product in products:
    product["image"] = product_artwork(product)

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
