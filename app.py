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
    {"id": 1, "name": "Classic T-Shirt", "category": "Men", "price": 873, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 2, "name": "Classic Casual Shirt", "category": "Men", "price": 1046, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 3, "name": "Classic Polo Shirt", "category": "Men", "price": 1219, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 4, "name": "Classic Hoodie", "category": "Men", "price": 1392, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 5, "name": "Classic Jacket", "category": "Men", "price": 1565, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 6, "name": "Classic Jeans", "category": "Men", "price": 1738, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 7, "name": "Classic Chino Pants", "category": "Men", "price": 1911, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 8, "name": "Classic Sweatshirt", "category": "Men", "price": 2084, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 9, "name": "Classic Formal Shirt", "category": "Men", "price": 2257, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 10, "name": "Classic Shorts", "category": "Men", "price": 2430, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 11, "name": "Premium T-Shirt", "category": "Men", "price": 2603, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 12, "name": "Premium Casual Shirt", "category": "Men", "price": 2776, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 13, "name": "Premium Polo Shirt", "category": "Men", "price": 2949, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 14, "name": "Premium Hoodie", "category": "Men", "price": 3122, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 15, "name": "Premium Jacket", "category": "Men", "price": 3295, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 16, "name": "Premium Jeans", "category": "Men", "price": 3468, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 17, "name": "Premium Chino Pants", "category": "Men", "price": 3641, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 18, "name": "Premium Sweatshirt", "category": "Men", "price": 3814, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 19, "name": "Premium Formal Shirt", "category": "Men", "price": 3987, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 20, "name": "Premium Shorts", "category": "Men", "price": 4160, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 21, "name": "Modern T-Shirt", "category": "Men", "price": 4333, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 22, "name": "Modern Casual Shirt", "category": "Men", "price": 4506, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 23, "name": "Modern Polo Shirt", "category": "Men", "price": 4679, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 24, "name": "Modern Hoodie", "category": "Men", "price": 4852, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 25, "name": "Modern Jacket", "category": "Men", "price": 725, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 26, "name": "Modern Jeans", "category": "Men", "price": 898, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 27, "name": "Modern Chino Pants", "category": "Men", "price": 1071, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 28, "name": "Modern Sweatshirt", "category": "Men", "price": 1244, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 29, "name": "Modern Formal Shirt", "category": "Men", "price": 1417, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 30, "name": "Modern Shorts", "category": "Men", "price": 1590, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 31, "name": "Essential T-Shirt", "category": "Men", "price": 1763, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 32, "name": "Essential Casual Shirt", "category": "Men", "price": 1936, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 33, "name": "Essential Polo Shirt", "category": "Men", "price": 2109, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 34, "name": "Essential Hoodie", "category": "Men", "price": 2282, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 35, "name": "Essential Jacket", "category": "Men", "price": 2455, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 36, "name": "Essential Jeans", "category": "Men", "price": 2628, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 37, "name": "Essential Chino Pants", "category": "Men", "price": 2801, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 38, "name": "Essential Sweatshirt", "category": "Men", "price": 2974, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 39, "name": "Essential Formal Shirt", "category": "Men", "price": 3147, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 40, "name": "Essential Shorts", "category": "Men", "price": 3320, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 41, "name": "Urban T-Shirt", "category": "Men", "price": 3493, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 42, "name": "Urban Casual Shirt", "category": "Men", "price": 3666, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 43, "name": "Urban Polo Shirt", "category": "Men", "price": 3839, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 44, "name": "Urban Hoodie", "category": "Men", "price": 4012, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 45, "name": "Urban Jacket", "category": "Men", "price": 4185, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 46, "name": "Urban Jeans", "category": "Men", "price": 4358, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 47, "name": "Urban Chino Pants", "category": "Men", "price": 4531, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 48, "name": "Urban Sweatshirt", "category": "Men", "price": 4704, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 49, "name": "Urban Formal Shirt", "category": "Men", "price": 4877, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 50, "name": "Urban Shorts", "category": "Men", "price": 750, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 51, "name": "Elegant Fashion Top", "category": "Women", "price": 923, "image": "https://images.unsplash.com/photo-1529139574466-a303027c1d8b?w=600&q=80"},
    {"id": 52, "name": "Elegant Kurti", "category": "Women", "price": 1096, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 53, "name": "Elegant Dress", "category": "Women", "price": 1269, "image": "https://images.unsplash.com/photo-1529139574466-a303027c1d8b?w=600&q=80"},
    {"id": 54, "name": "Elegant Blouse", "category": "Women", "price": 1442, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 55, "name": "Elegant Cardigan", "category": "Women", "price": 1615, "image": "https://images.unsplash.com/photo-1529139574466-a303027c1d8b?w=600&q=80"},
    {"id": 56, "name": "Elegant Jeans", "category": "Women", "price": 1788, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 57, "name": "Elegant Skirt", "category": "Women", "price": 1961, "image": "https://images.unsplash.com/photo-1529139574466-a303027c1d8b?w=600&q=80"},
    {"id": 58, "name": "Elegant Jumpsuit", "category": "Women", "price": 2134, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 59, "name": "Elegant Sweater", "category": "Women", "price": 2307, "image": "https://images.unsplash.com/photo-1529139574466-a303027c1d8b?w=600&q=80"},
    {"id": 60, "name": "Elegant Tunic", "category": "Women", "price": 2480, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 61, "name": "Classic Fashion Top", "category": "Women", "price": 2653, "image": "https://images.unsplash.com/photo-1529139574466-a303027c1d8b?w=600&q=80"},
    {"id": 62, "name": "Classic Kurti", "category": "Women", "price": 2826, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 63, "name": "Classic Dress", "category": "Women", "price": 2999, "image": "https://images.unsplash.com/photo-1529139574466-a303027c1d8b?w=600&q=80"},
    {"id": 64, "name": "Classic Blouse", "category": "Women", "price": 3172, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 65, "name": "Classic Cardigan", "category": "Women", "price": 3345, "image": "https://images.unsplash.com/photo-1529139574466-a303027c1d8b?w=600&q=80"},
    {"id": 66, "name": "Classic Jeans", "category": "Women", "price": 3518, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 67, "name": "Classic Skirt", "category": "Women", "price": 3691, "image": "https://images.unsplash.com/photo-1529139574466-a303027c1d8b?w=600&q=80"},
    {"id": 68, "name": "Classic Jumpsuit", "category": "Women", "price": 3864, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 69, "name": "Classic Sweater", "category": "Women", "price": 4037, "image": "https://images.unsplash.com/photo-1529139574466-a303027c1d8b?w=600&q=80"},
    {"id": 70, "name": "Classic Tunic", "category": "Women", "price": 4210, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 71, "name": "Premium Fashion Top", "category": "Women", "price": 4383, "image": "https://images.unsplash.com/photo-1529139574466-a303027c1d8b?w=600&q=80"},
    {"id": 72, "name": "Premium Kurti", "category": "Women", "price": 4556, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 73, "name": "Premium Dress", "category": "Women", "price": 4729, "image": "https://images.unsplash.com/photo-1529139574466-a303027c1d8b?w=600&q=80"},
    {"id": 74, "name": "Premium Blouse", "category": "Women", "price": 4902, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 75, "name": "Premium Cardigan", "category": "Women", "price": 775, "image": "https://images.unsplash.com/photo-1529139574466-a303027c1d8b?w=600&q=80"},
    {"id": 76, "name": "Premium Jeans", "category": "Women", "price": 948, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 77, "name": "Premium Skirt", "category": "Women", "price": 1121, "image": "https://images.unsplash.com/photo-1529139574466-a303027c1d8b?w=600&q=80"},
    {"id": 78, "name": "Premium Jumpsuit", "category": "Women", "price": 1294, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 79, "name": "Premium Sweater", "category": "Women", "price": 1467, "image": "https://images.unsplash.com/photo-1529139574466-a303027c1d8b?w=600&q=80"},
    {"id": 80, "name": "Premium Tunic", "category": "Women", "price": 1640, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 81, "name": "Modern Fashion Top", "category": "Women", "price": 1813, "image": "https://images.unsplash.com/photo-1529139574466-a303027c1d8b?w=600&q=80"},
    {"id": 82, "name": "Modern Kurti", "category": "Women", "price": 1986, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 83, "name": "Modern Dress", "category": "Women", "price": 2159, "image": "https://images.unsplash.com/photo-1529139574466-a303027c1d8b?w=600&q=80"},
    {"id": 84, "name": "Modern Blouse", "category": "Women", "price": 2332, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 85, "name": "Modern Cardigan", "category": "Women", "price": 2505, "image": "https://images.unsplash.com/photo-1529139574466-a303027c1d8b?w=600&q=80"},
    {"id": 86, "name": "Modern Jeans", "category": "Women", "price": 2678, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 87, "name": "Modern Skirt", "category": "Women", "price": 2851, "image": "https://images.unsplash.com/photo-1529139574466-a303027c1d8b?w=600&q=80"},
    {"id": 88, "name": "Modern Jumpsuit", "category": "Women", "price": 3024, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 89, "name": "Modern Sweater", "category": "Women", "price": 3197, "image": "https://images.unsplash.com/photo-1529139574466-a303027c1d8b?w=600&q=80"},
    {"id": 90, "name": "Modern Tunic", "category": "Women", "price": 3370, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 91, "name": "Chic Fashion Top", "category": "Women", "price": 3543, "image": "https://images.unsplash.com/photo-1529139574466-a303027c1d8b?w=600&q=80"},
    {"id": 92, "name": "Chic Kurti", "category": "Women", "price": 3716, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 93, "name": "Chic Dress", "category": "Women", "price": 3889, "image": "https://images.unsplash.com/photo-1529139574466-a303027c1d8b?w=600&q=80"},
    {"id": 94, "name": "Chic Blouse", "category": "Women", "price": 4062, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 95, "name": "Chic Cardigan", "category": "Women", "price": 4235, "image": "https://images.unsplash.com/photo-1529139574466-a303027c1d8b?w=600&q=80"},
    {"id": 96, "name": "Chic Jeans", "category": "Women", "price": 4408, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 97, "name": "Chic Skirt", "category": "Women", "price": 4581, "image": "https://images.unsplash.com/photo-1529139574466-a303027c1d8b?w=600&q=80"},
    {"id": 98, "name": "Chic Jumpsuit", "category": "Women", "price": 4754, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 99, "name": "Chic Sweater", "category": "Women", "price": 4927, "image": "https://images.unsplash.com/photo-1529139574466-a303027c1d8b?w=600&q=80"},
    {"id": 100, "name": "Chic Tunic", "category": "Women", "price": 800, "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80"},
    {"id": 101, "name": "Urban Sneakers", "category": "Shoes", "price": 973, "image": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=600&q=80"},
    {"id": 102, "name": "Urban Running Shoes", "category": "Shoes", "price": 1146, "image": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=600&q=80"},
    {"id": 103, "name": "Urban Casual Shoes", "category": "Shoes", "price": 1319, "image": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=600&q=80"},
    {"id": 104, "name": "Urban Loafers", "category": "Shoes", "price": 1492, "image": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=600&q=80"},
    {"id": 105, "name": "Urban Formal Shoes", "category": "Shoes", "price": 1665, "image": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=600&q=80"},
    {"id": 106, "name": "Urban Canvas Shoes", "category": "Shoes", "price": 1838, "image": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=600&q=80"},
    {"id": 107, "name": "Urban Slip-ons", "category": "Shoes", "price": 2011, "image": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=600&q=80"},
    {"id": 108, "name": "Urban Walking Shoes", "category": "Shoes", "price": 2184, "image": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=600&q=80"},
    {"id": 109, "name": "Urban Boots", "category": "Shoes", "price": 2357, "image": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=600&q=80"},
    {"id": 110, "name": "Urban Sandals", "category": "Shoes", "price": 2530, "image": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=600&q=80"},
    {"id": 111, "name": "Comfort Sneakers", "category": "Shoes", "price": 2703, "image": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=600&q=80"},
    {"id": 112, "name": "Comfort Running Shoes", "category": "Shoes", "price": 2876, "image": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=600&q=80"},
    {"id": 113, "name": "Comfort Casual Shoes", "category": "Shoes", "price": 3049, "image": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=600&q=80"},
    {"id": 114, "name": "Comfort Loafers", "category": "Shoes", "price": 3222, "image": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=600&q=80"},
    {"id": 115, "name": "Comfort Formal Shoes", "category": "Shoes", "price": 3395, "image": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=600&q=80"},
    {"id": 116, "name": "Comfort Canvas Shoes", "category": "Shoes", "price": 3568, "image": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=600&q=80"},
    {"id": 117, "name": "Comfort Slip-ons", "category": "Shoes", "price": 3741, "image": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=600&q=80"},
    {"id": 118, "name": "Comfort Walking Shoes", "category": "Shoes", "price": 3914, "image": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=600&q=80"},
    {"id": 119, "name": "Comfort Boots", "category": "Shoes", "price": 4087, "image": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=600&q=80"},
    {"id": 120, "name": "Comfort Sandals", "category": "Shoes", "price": 4260, "image": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=600&q=80"},
    {"id": 121, "name": "Classic Sneakers", "category": "Shoes", "price": 4433, "image": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=600&q=80"},
    {"id": 122, "name": "Classic Running Shoes", "category": "Shoes", "price": 4606, "image": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=600&q=80"},
    {"id": 123, "name": "Classic Casual Shoes", "category": "Shoes", "price": 4779, "image": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=600&q=80"},
    {"id": 124, "name": "Classic Loafers", "category": "Shoes", "price": 4952, "image": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=600&q=80"},
    {"id": 125, "name": "Classic Formal Shoes", "category": "Shoes", "price": 825, "image": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=600&q=80"},
    {"id": 126, "name": "Classic Canvas Shoes", "category": "Shoes", "price": 998, "image": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=600&q=80"},
    {"id": 127, "name": "Classic Slip-ons", "category": "Shoes", "price": 1171, "image": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=600&q=80"},
    {"id": 128, "name": "Classic Walking Shoes", "category": "Shoes", "price": 1344, "image": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=600&q=80"},
    {"id": 129, "name": "Classic Boots", "category": "Shoes", "price": 1517, "image": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=600&q=80"},
    {"id": 130, "name": "Classic Sandals", "category": "Shoes", "price": 1690, "image": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=600&q=80"},
    {"id": 131, "name": "Sport Sneakers", "category": "Shoes", "price": 1863, "image": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=600&q=80"},
    {"id": 132, "name": "Sport Running Shoes", "category": "Shoes", "price": 2036, "image": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=600&q=80"},
    {"id": 133, "name": "Sport Casual Shoes", "category": "Shoes", "price": 2209, "image": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=600&q=80"},
    {"id": 134, "name": "Sport Loafers", "category": "Shoes", "price": 2382, "image": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=600&q=80"},
    {"id": 135, "name": "Sport Formal Shoes", "category": "Shoes", "price": 2555, "image": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=600&q=80"},
    {"id": 136, "name": "Sport Canvas Shoes", "category": "Shoes", "price": 2728, "image": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=600&q=80"},
    {"id": 137, "name": "Sport Slip-ons", "category": "Shoes", "price": 2901, "image": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=600&q=80"},
    {"id": 138, "name": "Sport Walking Shoes", "category": "Shoes", "price": 3074, "image": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=600&q=80"},
    {"id": 139, "name": "Sport Boots", "category": "Shoes", "price": 3247, "image": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=600&q=80"},
    {"id": 140, "name": "Sport Sandals", "category": "Shoes", "price": 3420, "image": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=600&q=80"},
    {"id": 141, "name": "Everyday Sneakers", "category": "Shoes", "price": 3593, "image": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=600&q=80"},
    {"id": 142, "name": "Everyday Running Shoes", "category": "Shoes", "price": 3766, "image": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=600&q=80"},
    {"id": 143, "name": "Everyday Casual Shoes", "category": "Shoes", "price": 3939, "image": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=600&q=80"},
    {"id": 144, "name": "Everyday Loafers", "category": "Shoes", "price": 4112, "image": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=600&q=80"},
    {"id": 145, "name": "Everyday Formal Shoes", "category": "Shoes", "price": 4285, "image": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=600&q=80"},
    {"id": 146, "name": "Everyday Canvas Shoes", "category": "Shoes", "price": 4458, "image": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=600&q=80"},
    {"id": 147, "name": "Everyday Slip-ons", "category": "Shoes", "price": 4631, "image": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=600&q=80"},
    {"id": 148, "name": "Everyday Walking Shoes", "category": "Shoes", "price": 4804, "image": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=600&q=80"},
    {"id": 149, "name": "Everyday Boots", "category": "Shoes", "price": 4977, "image": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=600&q=80"},
    {"id": 150, "name": "Everyday Sandals", "category": "Shoes", "price": 850, "image": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=600&q=80"},
    {"id": 151, "name": "Elegant Handbag", "category": "Bags & Accessories", "price": 1023, "image": "https://images.unsplash.com/photo-1548036328-c9fa89d128fa?w=600&q=80"},
    {"id": 152, "name": "Elegant Backpack", "category": "Bags & Accessories", "price": 1196, "image": "https://images.unsplash.com/photo-1548036328-c9fa89d128fa?w=600&q=80"},
    {"id": 153, "name": "Elegant Crossbody Bag", "category": "Bags & Accessories", "price": 1369, "image": "https://images.unsplash.com/photo-1548036328-c9fa89d128fa?w=600&q=80"},
    {"id": 154, "name": "Elegant Wallet", "category": "Bags & Accessories", "price": 1542, "image": "https://images.unsplash.com/photo-1548036328-c9fa89d128fa?w=600&q=80"},
    {"id": 155, "name": "Elegant Tote Bag", "category": "Bags & Accessories", "price": 1715, "image": "https://images.unsplash.com/photo-1548036328-c9fa89d128fa?w=600&q=80"},
    {"id": 156, "name": "Elegant Belt", "category": "Bags & Accessories", "price": 1888, "image": "https://images.unsplash.com/photo-1548036328-c9fa89d128fa?w=600&q=80"},
    {"id": 157, "name": "Elegant Cap", "category": "Bags & Accessories", "price": 2061, "image": "https://images.unsplash.com/photo-1548036328-c9fa89d128fa?w=600&q=80"},
    {"id": 158, "name": "Elegant Sunglasses", "category": "Bags & Accessories", "price": 2234, "image": "https://images.unsplash.com/photo-1548036328-c9fa89d128fa?w=600&q=80"},
    {"id": 159, "name": "Elegant Travel Bag", "category": "Bags & Accessories", "price": 2407, "image": "https://images.unsplash.com/photo-1548036328-c9fa89d128fa?w=600&q=80"},
    {"id": 160, "name": "Elegant Clutch", "category": "Bags & Accessories", "price": 2580, "image": "https://images.unsplash.com/photo-1548036328-c9fa89d128fa?w=600&q=80"},
    {"id": 161, "name": "Everyday Handbag", "category": "Bags & Accessories", "price": 2753, "image": "https://images.unsplash.com/photo-1548036328-c9fa89d128fa?w=600&q=80"},
    {"id": 162, "name": "Everyday Backpack", "category": "Bags & Accessories", "price": 2926, "image": "https://images.unsplash.com/photo-1548036328-c9fa89d128fa?w=600&q=80"},
    {"id": 163, "name": "Everyday Crossbody Bag", "category": "Bags & Accessories", "price": 3099, "image": "https://images.unsplash.com/photo-1548036328-c9fa89d128fa?w=600&q=80"},
    {"id": 164, "name": "Everyday Wallet", "category": "Bags & Accessories", "price": 3272, "image": "https://images.unsplash.com/photo-1548036328-c9fa89d128fa?w=600&q=80"},
    {"id": 165, "name": "Everyday Tote Bag", "category": "Bags & Accessories", "price": 3445, "image": "https://images.unsplash.com/photo-1548036328-c9fa89d128fa?w=600&q=80"},
    {"id": 166, "name": "Everyday Belt", "category": "Bags & Accessories", "price": 3618, "image": "https://images.unsplash.com/photo-1548036328-c9fa89d128fa?w=600&q=80"},
    {"id": 167, "name": "Everyday Cap", "category": "Bags & Accessories", "price": 3791, "image": "https://images.unsplash.com/photo-1548036328-c9fa89d128fa?w=600&q=80"},
    {"id": 168, "name": "Everyday Sunglasses", "category": "Bags & Accessories", "price": 3964, "image": "https://images.unsplash.com/photo-1548036328-c9fa89d128fa?w=600&q=80"},
    {"id": 169, "name": "Everyday Travel Bag", "category": "Bags & Accessories", "price": 4137, "image": "https://images.unsplash.com/photo-1548036328-c9fa89d128fa?w=600&q=80"},
    {"id": 170, "name": "Everyday Clutch", "category": "Bags & Accessories", "price": 4310, "image": "https://images.unsplash.com/photo-1548036328-c9fa89d128fa?w=600&q=80"},
    {"id": 171, "name": "Premium Handbag", "category": "Bags & Accessories", "price": 4483, "image": "https://images.unsplash.com/photo-1548036328-c9fa89d128fa?w=600&q=80"},
    {"id": 172, "name": "Premium Backpack", "category": "Bags & Accessories", "price": 4656, "image": "https://images.unsplash.com/photo-1548036328-c9fa89d128fa?w=600&q=80"},
    {"id": 173, "name": "Premium Crossbody Bag", "category": "Bags & Accessories", "price": 4829, "image": "https://images.unsplash.com/photo-1548036328-c9fa89d128fa?w=600&q=80"},
    {"id": 174, "name": "Premium Wallet", "category": "Bags & Accessories", "price": 702, "image": "https://images.unsplash.com/photo-1548036328-c9fa89d128fa?w=600&q=80"},
    {"id": 175, "name": "Premium Tote Bag", "category": "Bags & Accessories", "price": 875, "image": "https://images.unsplash.com/photo-1548036328-c9fa89d128fa?w=600&q=80"},
    {"id": 176, "name": "Premium Belt", "category": "Bags & Accessories", "price": 1048, "image": "https://images.unsplash.com/photo-1548036328-c9fa89d128fa?w=600&q=80"},
    {"id": 177, "name": "Premium Cap", "category": "Bags & Accessories", "price": 1221, "image": "https://images.unsplash.com/photo-1548036328-c9fa89d128fa?w=600&q=80"},
    {"id": 178, "name": "Premium Sunglasses", "category": "Bags & Accessories", "price": 1394, "image": "https://images.unsplash.com/photo-1548036328-c9fa89d128fa?w=600&q=80"},
    {"id": 179, "name": "Premium Travel Bag", "category": "Bags & Accessories", "price": 1567, "image": "https://images.unsplash.com/photo-1548036328-c9fa89d128fa?w=600&q=80"},
    {"id": 180, "name": "Premium Clutch", "category": "Bags & Accessories", "price": 1740, "image": "https://images.unsplash.com/photo-1548036328-c9fa89d128fa?w=600&q=80"},
    {"id": 181, "name": "Minimal Handbag", "category": "Bags & Accessories", "price": 1913, "image": "https://images.unsplash.com/photo-1548036328-c9fa89d128fa?w=600&q=80"},
    {"id": 182, "name": "Minimal Backpack", "category": "Bags & Accessories", "price": 2086, "image": "https://images.unsplash.com/photo-1548036328-c9fa89d128fa?w=600&q=80"},
    {"id": 183, "name": "Minimal Crossbody Bag", "category": "Bags & Accessories", "price": 2259, "image": "https://images.unsplash.com/photo-1548036328-c9fa89d128fa?w=600&q=80"},
    {"id": 184, "name": "Minimal Wallet", "category": "Bags & Accessories", "price": 2432, "image": "https://images.unsplash.com/photo-1548036328-c9fa89d128fa?w=600&q=80"},
    {"id": 185, "name": "Minimal Tote Bag", "category": "Bags & Accessories", "price": 2605, "image": "https://images.unsplash.com/photo-1548036328-c9fa89d128fa?w=600&q=80"},
    {"id": 186, "name": "Minimal Belt", "category": "Bags & Accessories", "price": 2778, "image": "https://images.unsplash.com/photo-1548036328-c9fa89d128fa?w=600&q=80"},
    {"id": 187, "name": "Minimal Cap", "category": "Bags & Accessories", "price": 2951, "image": "https://images.unsplash.com/photo-1548036328-c9fa89d128fa?w=600&q=80"},
    {"id": 188, "name": "Minimal Sunglasses", "category": "Bags & Accessories", "price": 3124, "image": "https://images.unsplash.com/photo-1548036328-c9fa89d128fa?w=600&q=80"},
    {"id": 189, "name": "Minimal Travel Bag", "category": "Bags & Accessories", "price": 3297, "image": "https://images.unsplash.com/photo-1548036328-c9fa89d128fa?w=600&q=80"},
    {"id": 190, "name": "Minimal Clutch", "category": "Bags & Accessories", "price": 3470, "image": "https://images.unsplash.com/photo-1548036328-c9fa89d128fa?w=600&q=80"},
    {"id": 191, "name": "Classic Handbag", "category": "Bags & Accessories", "price": 3643, "image": "https://images.unsplash.com/photo-1548036328-c9fa89d128fa?w=600&q=80"},
    {"id": 192, "name": "Classic Backpack", "category": "Bags & Accessories", "price": 3816, "image": "https://images.unsplash.com/photo-1548036328-c9fa89d128fa?w=600&q=80"},
    {"id": 193, "name": "Classic Crossbody Bag", "category": "Bags & Accessories", "price": 3989, "image": "https://images.unsplash.com/photo-1548036328-c9fa89d128fa?w=600&q=80"},
    {"id": 194, "name": "Classic Wallet", "category": "Bags & Accessories", "price": 4162, "image": "https://images.unsplash.com/photo-1548036328-c9fa89d128fa?w=600&q=80"},
    {"id": 195, "name": "Classic Tote Bag", "category": "Bags & Accessories", "price": 4335, "image": "https://images.unsplash.com/photo-1548036328-c9fa89d128fa?w=600&q=80"},
    {"id": 196, "name": "Classic Belt", "category": "Bags & Accessories", "price": 4508, "image": "https://images.unsplash.com/photo-1548036328-c9fa89d128fa?w=600&q=80"},
    {"id": 197, "name": "Classic Cap", "category": "Bags & Accessories", "price": 4681, "image": "https://images.unsplash.com/photo-1548036328-c9fa89d128fa?w=600&q=80"},
    {"id": 198, "name": "Classic Sunglasses", "category": "Bags & Accessories", "price": 4854, "image": "https://images.unsplash.com/photo-1548036328-c9fa89d128fa?w=600&q=80"},
    {"id": 199, "name": "Classic Travel Bag", "category": "Bags & Accessories", "price": 727, "image": "https://images.unsplash.com/photo-1548036328-c9fa89d128fa?w=600&q=80"},
    {"id": 200, "name": "Classic Clutch", "category": "Bags & Accessories", "price": 900, "image": "https://images.unsplash.com/photo-1548036328-c9fa89d128fa?w=600&q=80"},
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
