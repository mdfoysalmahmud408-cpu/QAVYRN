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
    pid = product["id"]
    palette = ["#c9a45c", "#e2c47f", "#8b9aa8", "#b7a58a", "#68766c",
               "#a87969", "#d0c5b4", "#7d8190", "#9b835c", "#c4a4a4"]
    color = palette[(pid - 1) % len(palette)]
    stroke = "#f4e5c2"
    if category == "Men":
        designs = {
            1: f'<path d="M120 65 L155 45 Q175 65 195 45 L230 65 L280 115 L250 145 L230 125 L230 255 L120 255 L120 125 L100 145 L70 115Z" fill="{color}" stroke="{stroke}" stroke-width="5"/>',
            2: f'<path d="M120 65 L155 45 L175 70 L195 45 L230 65 L280 115 L250 145 L230 125 L230 255 L120 255 L120 125 L100 145 L70 115Z" fill="{color}" stroke="{stroke}" stroke-width="5"/><path d="M175 72 V255 M160 95 L175 110 L190 95" stroke="#211b12" stroke-width="4"/><circle cx="185" cy="135" r="3" fill="{stroke}"/><circle cx="185" cy="165" r="3" fill="{stroke}"/>',
            3: f'<path d="M120 65 L155 45 L175 70 L195 45 L230 65 L280 115 L250 145 L230 125 L230 255 L120 255 L120 125 L100 145 L70 115Z" fill="{color}" stroke="{stroke}" stroke-width="5"/><path d="M155 48 L175 88 L195 48 M175 88 V125" fill="none" stroke="#211b12" stroke-width="5"/>',
            4: f'<path d="M120 75 L155 48 Q175 65 195 48 L230 75 L280 120 L250 150 L230 130 L230 255 L120 255 L120 130 L100 150 L70 120Z" fill="{color}" stroke="{stroke}" stroke-width="5"/><path d="M145 58 Q175 130 205 58" fill="none" stroke="#211b12" stroke-width="7"/><path d="M140 205 Q175 190 210 205 L210 240 L140 240Z" fill="#211b12" opacity=".3"/>',
            5: f'<path d="M115 65 L155 42 L175 70 L195 42 L235 65 L285 120 L250 150 L230 128 L230 255 L120 255 L120 128 L100 150 L65 120Z" fill="{color}" stroke="{stroke}" stroke-width="5"/><path d="M175 70 V255 M145 85 L145 255 M205 85 L205 255" stroke="#211b12" stroke-width="4"/>',
            6: f'<path d="M105 55 L245 55 L235 135 L220 255 L180 255 L175 145 L165 255 L125 255 L115 135Z" fill="{color}" stroke="{stroke}" stroke-width="5"/><path d="M105 95 H245 M175 60 V140" stroke="#211b12" stroke-width="4"/>',
            7: f'<path d="M110 55 H240 L230 130 L215 255 H180 L175 145 L165 255 H130 L115 130Z" fill="{color}" stroke="{stroke}" stroke-width="5"/><path d="M110 95 H240 M175 60 V125" stroke="#211b12" stroke-width="4"/>',
            8: f'<path d="M120 65 L155 45 Q175 65 195 45 L230 65 L280 115 L250 145 L230 125 L230 255 L120 255 L120 125 L100 145 L70 115Z" fill="{color}" stroke="{stroke}" stroke-width="5"/><path d="M155 48 Q175 95 195 48 M145 255 V220 H205 V255" fill="none" stroke="#211b12" stroke-width="5"/>',
            9: f'<path d="M120 65 L155 45 L175 70 L195 45 L230 65 L280 115 L250 145 L230 125 L230 255 L120 255 L120 125 L100 145 L70 115Z" fill="{color}" stroke="{stroke}" stroke-width="5"/><path d="M155 48 L175 88 L195 48 L175 115 L175 255" fill="none" stroke="#211b12" stroke-width="4"/>',
            10: f'<path d="M105 55 H245 L235 145 L225 245 H180 L175 145 L165 245 H120 L115 145Z" fill="{color}" stroke="{stroke}" stroke-width="5"/><path d="M105 95 H245 M175 60 V140" stroke="#211b12" stroke-width="4"/>'
        }
        shape = designs.get(pid, designs[1])
    elif category == "Women":
        designs = {
            11: f'<path d="M120 65 L155 45 Q175 65 195 45 L230 65 L280 115 L250 145 L230 125 L230 255 L120 255 L120 125 L100 145 L70 115Z" fill="{color}" stroke="{stroke}" stroke-width="5"/>',
            12: f'<path d="M130 55 L160 40 L175 65 L190 40 L220 55 L260 105 L235 130 L220 115 L220 255 L130 255 L130 115 L115 130 L90 105Z" fill="{color}" stroke="{stroke}" stroke-width="5"/><path d="M175 65 V255 M150 110 H200" stroke="#211b12" stroke-width="4"/>',
            13: f'<path d="M135 55 L160 40 L175 65 L190 40 L215 55 L240 115 L215 135 L260 255 H90 L135 135 L110 115Z" fill="{color}" stroke="{stroke}" stroke-width="5"/><path d="M175 65 V120" stroke="#211b12" stroke-width="4"/>',
            14: f'<path d="M120 65 L155 45 Q175 65 195 45 L230 65 L280 115 L250 145 L230 125 L230 230 L120 230 L120 125 L100 145 L70 115Z" fill="{color}" stroke="{stroke}" stroke-width="5"/><path d="M155 48 Q175 85 195 48" fill="none" stroke="#211b12" stroke-width="5"/>',
            15: f'<path d="M120 65 L155 45 L175 70 L195 45 L230 65 L280 115 L250 145 L230 125 L230 255 L120 255 L120 125 L100 145 L70 115Z" fill="{color}" stroke="{stroke}" stroke-width="5"/><path d="M175 70 V255 M145 90 V255 M205 90 V255" stroke="#211b12" stroke-width="4"/>',
            16: f'<path d="M105 55 H245 L235 135 L220 255 H180 L175 145 L165 255 H125 L115 135Z" fill="{color}" stroke="{stroke}" stroke-width="5"/><path d="M105 95 H245 M175 60 V140" stroke="#211b12" stroke-width="4"/>',
            17: f'<path d="M130 65 H220 L235 115 L270 245 H80 L115 115Z" fill="{color}" stroke="{stroke}" stroke-width="5"/><path d="M130 65 Q175 95 220 65 M175 90 V245" stroke="#211b12" stroke-width="4"/>',
            18: f'<path d="M125 55 L160 40 L175 65 L190 40 L225 55 L250 115 L220 135 L215 255 H135 L130 135 L100 115Z" fill="{color}" stroke="{stroke}" stroke-width="5"/><path d="M175 65 V255 M130 135 H220" stroke="#211b12" stroke-width="4"/>',
            19: f'<path d="M120 65 L155 45 Q175 65 195 45 L230 65 L280 115 L250 145 L230 125 L230 255 L120 255 L120 125 L100 145 L70 115Z" fill="{color}" stroke="{stroke}" stroke-width="5"/><path d="M155 48 Q175 90 195 48" fill="none" stroke="#211b12" stroke-width="5"/>',
            20: f'<path d="M130 55 L160 40 L175 65 L190 40 L220 55 L255 110 L230 140 L220 125 L220 245 L130 245 L130 125 L120 140 L95 110Z" fill="{color}" stroke="{stroke}" stroke-width="5"/><path d="M175 65 V245 M145 105 H205" stroke="#211b12" stroke-width="4"/>'
        }
        shape = designs.get(pid, designs[11])
    elif category == "Shoes":
        shoe_types = [
            f'<path d="M65 190 Q115 185 135 120 L165 95 L195 155 Q225 175 285 180 Q305 190 295 215 H75 Q55 210 65 190Z" fill="{color}" stroke="{stroke}" stroke-width="5"/>',
            f'<path d="M65 190 Q115 185 135 120 L165 85 L195 155 Q225 175 285 180 Q305 190 295 215 H75Z" fill="{color}" stroke="{stroke}" stroke-width="5"/><path d="M145 145 L205 175 M140 160 L210 190" stroke="#211b12" stroke-width="5"/>',
            f'<path d="M75 185 L130 160 L160 110 L190 155 L275 175 Q300 185 295 215 H75Z" fill="{color}" stroke="{stroke}" stroke-width="5"/>',
            f'<path d="M85 190 L120 165 L150 105 L185 160 L270 180 Q300 190 290 215 H85Z" fill="{color}" stroke="{stroke}" stroke-width="5"/><path d="M120 185 H230" stroke="#211b12" stroke-width="5"/>',
            f'<path d="M105 65 H225 L235 175 Q260 185 290 190 L290 215 H75 L75 190 Q100 175 105 150Z" fill="{color}" stroke="{stroke}" stroke-width="5"/>',
            f'<path d="M65 190 Q115 185 135 120 L165 95 L195 155 Q225 175 285 180 Q305 190 295 215 H75Z" fill="{color}" stroke="{stroke}" stroke-width="5"/><path d="M85 200 H280" stroke="#211b12" stroke-width="5"/>',
            f'<path d="M75 190 Q110 185 140 135 L170 115 L195 165 Q230 180 285 185 L290 215 H75Z" fill="{color}" stroke="{stroke}" stroke-width="5"/>',
            f'<path d="M70 190 Q115 180 140 115 L165 90 L195 155 Q225 175 285 180 Q305 190 295 215 H75Z" fill="{color}" stroke="{stroke}" stroke-width="5"/><path d="M120 190 L155 150 L195 185" fill="none" stroke="#211b12" stroke-width="5"/>',
            f'<path d="M115 55 H205 L220 175 Q255 185 290 190 V215 H75 V190 Q105 175 110 145Z" fill="{color}" stroke="{stroke}" stroke-width="5"/>',
            f'<path d="M75 175 Q130 155 175 175 Q225 195 285 180 L295 215 H65Z" fill="{color}" stroke="{stroke}" stroke-width="5"/><path d="M175 175 V205" stroke="#211b12" stroke-width="5"/>'
        ]
        shape = shoe_types[(pid - 21) % 10]
    else:
        bag_types = [
            f'<path d="M105 115 Q105 55 175 55 Q245 55 245 115" fill="none" stroke="{color}" stroke-width="16"/><rect x="75" y="110" width="200" height="145" rx="18" fill="{color}" stroke="{stroke}" stroke-width="5"/>',
            f'<path d="M105 115 V75 Q175 35 245 75 V115" fill="none" stroke="{color}" stroke-width="18"/><rect x="85" y="105" width="180" height="150" rx="22" fill="{color}" stroke="{stroke}" stroke-width="5"/><path d="M120 125 V245 M230 125 V245" stroke="#211b12" stroke-width="5"/>',
            f'<path d="M125 110 Q125 65 175 65 Q225 65 225 110" fill="none" stroke="{color}" stroke-width="13"/><path d="M90 120 Q175 95 260 120 L245 250 H105Z" fill="{color}" stroke="{stroke}" stroke-width="5"/>',
            f'<rect x="95" y="105" width="160" height="150" rx="18" fill="{color}" stroke="{stroke}" stroke-width="5"/><path d="M135 105 V80 H215 V105" fill="none" stroke="{stroke}" stroke-width="9"/>',
            f'<path d="M105 115 Q105 55 175 55 Q245 55 245 115" fill="none" stroke="{color}" stroke-width="15"/><path d="M65 125 H285 L265 245 H85Z" fill="{color}" stroke="{stroke}" stroke-width="5"/>',
            f'<path d="M75 155 Q175 105 275 155 L260 210 Q175 250 90 210Z" fill="{color}" stroke="{stroke}" stroke-width="5"/><rect x="155" y="150" width="40" height="20" fill="#211b12"/>',
            f'<path d="M100 110 H250 L235 245 H115Z" fill="{color}" stroke="{stroke}" stroke-width="5"/><path d="M125 110 Q175 30 225 110" fill="none" stroke="{stroke}" stroke-width="9"/>',
            f'<path d="M90 125 Q175 95 260 125 L245 245 H105Z" fill="{color}" stroke="{stroke}" stroke-width="5"/><path d="M120 125 L100 70 M230 125 L250 70" stroke="{stroke}" stroke-width="8"/>',
            f'<rect x="55" y="125" width="240" height="120" rx="22" fill="{color}" stroke="{stroke}" stroke-width="5"/><path d="M105 125 Q105 70 175 70 Q245 70 245 125" fill="none" stroke="{stroke}" stroke-width="12"/>',
            f'<path d="M95 150 Q175 95 255 150 L235 235 H115Z" fill="{color}" stroke="{stroke}" stroke-width="5"/><path d="M130 150 Q175 120 220 150" fill="none" stroke="#211b12" stroke-width="5"/>'
        ]
        shape = bag_types[(pid - 31) % 10]
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 350 300"><defs><linearGradient id="bg" x2="1" y2="1"><stop stop-color="#262018"/><stop offset="1" stop-color="#0c0c0c"/></linearGradient></defs><rect width="350" height="300" fill="url(#bg)"/><ellipse cx="175" cy="260" rx="115" ry="10" fill="#000" opacity=".5"/>{shape}<text x="175" y="285" fill="#c9a45c" font-family="Arial,sans-serif" font-size="11" text-anchor="middle" letter-spacing="3">QAVYRN • {category.upper().replace("&", "&amp;")}</text></svg>'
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
