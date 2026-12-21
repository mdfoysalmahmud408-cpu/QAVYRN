
from flask import Flask, render_template, request, jsonify, redirect, url_for
import sqlite3
import json

app = Flask(__name__)

DATABASE = "qavyrn_orders.db"


# =================================
# PRODUCT LIST
# =================================

products = [
    {
        "id": 1,
        "name": "Classic White T-Shirt",
        "category": "Men",
        "price": 1200,
        "image": "https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?w=600"
    },
    {
        "id": 2,
        "name": "Premium Casual Shirt",
        "category": "Men",
        "price": 2200,
        "image": "https://images.unsplash.com/photo-1598033129183-c4f50c736f10?w=600"
    },
    {
        "id": 3,
        "name": "Women's Fashion Top",
        "category": "Women",
        "price": 1800,
        "image": "https://images.unsplash.com/photo-1551163943-3f6a855d1153?w=600"
    },
    {
        "id": 4,
        "name": "Elegant Fashion Bag",
        "category": "Women",
        "price": 2500,
        "image": "https://images.unsplash.com/photo-1584917865442-de89df76afd3?w=600"
    },
    {
        "id": 5,
        "name": "Modern Sneakers",
        "category": "Men",
        "price": 3500,
        "image": "https://images.unsplash.com/photo-1549298916-b41d501d3772?w=600"
    },
    {
        "id": 6,
        "name": "Elegant Women's Dress",
        "category": "Women",
        "price": 3200,
        "image": "https://images.unsplash.com/photo-1539008835657-9e8e9680c956?w=600"
    }
]


# =================================
# DATABASE SETUP
# =================================

def init_db():

    connection = sqlite3.connect(DATABASE)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT NOT NULL,
            phone TEXT NOT NULL,
            address TEXT NOT NULL,
            items TEXT NOT NULL,
            total INTEGER NOT NULL,
            payment_method TEXT NOT NULL,
            order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Add status column to existing database
    columns = connection.execute(
        "PRAGMA table_info(orders)"
    ).fetchall()

    column_names = [column[1] for column in columns]

    if "status" not in column_names:

        connection.execute("""
            ALTER TABLE orders
            ADD COLUMN status TEXT DEFAULT 'Pending'
        """)

    connection.commit()
    connection.close()


# =================================
# HOME PAGE
# =================================

@app.route("/")
def home():

    return render_template(
        "index.html",
        products=products
    )


# =================================
# CUSTOMER PLACE ORDER
# =================================

@app.route("/place-order", methods=["POST"])
def place_order():

    data = request.get_json(silent=True) or {}

    name = str(data.get("name", "")).strip()
    phone = str(data.get("phone", "")).strip()
    address = str(data.get("address", "")).strip()

    cart = data.get("cart", [])

    payment = data.get(
        "payment",
        "Cash on Delivery"
    )

    if not name or not phone or not address:

        return jsonify({
            "success": False,
            "message": "Please fill in all information."
        }), 400

    if (
        not phone.isdigit()
        or len(phone) != 11
        or not phone.startswith("01")
    ):

        return jsonify({
            "success": False,
            "message": "Enter a valid 11-digit mobile number."
        }), 400

    if not isinstance(cart, list) or not cart:

        return jsonify({
            "success": False,
            "message": "Your cart is empty."
        }), 400

    if payment != "Cash on Delivery":

        return jsonify({
            "success": False,
            "message": "Invalid payment method."
        }), 400

    order_items = []
    total = 0

    for item in cart:

        try:

            product_id = int(item["id"])
            quantity = int(item["quantity"])

            product = next(
                (
                    p for p in products
                    if p["id"] == product_id
                ),
                None
            )

            if (
                product is None
                or quantity < 1
                or quantity > 100
            ):
                raise ValueError()

            order_items.append({
                "id": product["id"],
                "name": product["name"],
                "price": product["price"],
                "quantity": quantity
            })

            total += product["price"] * quantity

        except (KeyError, TypeError, ValueError):

            return jsonify({
                "success": False,
                "message": "Invalid product information."
            }), 400

    connection = sqlite3.connect(DATABASE)

    cursor = connection.execute("""
        INSERT INTO orders
        (
            customer_name,
            phone,
            address,
            items,
            total,
            payment_method,
            status
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        name,
        phone,
        address,
        json.dumps(order_items),
        total,
        payment,
        "Pending"
    ))

    order_id = cursor.lastrowid

    connection.commit()
    connection.close()

    return jsonify({
        "success": True,
        "message": "Order placed successfully!",
        "order_id": order_id,
        "total": total
    })


# =================================
# ADMIN DASHBOARD
# =================================

@app.route("/admin/orders")
def admin_orders():

    connection = sqlite3.connect(DATABASE)

    connection.row_factory = sqlite3.Row

    orders = connection.execute("""
        SELECT *
        FROM orders
        ORDER BY id DESC
    """).fetchall()

    connection.close()

    order_list = []

    for order in orders:

        order_data = dict(order)

        order_data["items"] = json.loads(
            order_data["items"]
        )

        order_list.append(order_data)

    return render_template(
        "admin_orders.html",
        orders=order_list
    )


# =================================
# UPDATE ORDER STATUS
# =================================

@app.route(
    "/admin/update-status/<int:order_id>",
    methods=["POST"]
)
def update_order_status(order_id):

    new_status = request.form.get("status")

    allowed_statuses = [
        "Pending",
        "Confirmed",
        "Delivered",
        "Cancelled"
    ]

    if new_status not in allowed_statuses:

        return "Invalid order status", 400

    connection = sqlite3.connect(DATABASE)

    connection.execute("""
        UPDATE orders
        SET status = ?
        WHERE id = ?
    """, (new_status, order_id))

    connection.commit()
    connection.close()

    return redirect(url_for("admin_orders"))


# =================================
# RUN APPLICATION
# =================================

if __name__ == "__main__":

    init_db()

    app.run(debug=True)
