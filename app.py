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
    {"id": 1, "name": "Classic T-Shirt", "category": "Men", "price": 873, "image": "https://loremflickr.com/600/600/men,fashion,clothing?lock=1"},
    {"id": 2, "name": "Classic Casual Shirt", "category": "Men", "price": 1046, "image": "https://loremflickr.com/600/600/men,fashion,clothing?lock=2"},
    {"id": 3, "name": "Classic Polo Shirt", "category": "Men", "price": 1219, "image": "https://loremflickr.com/600/600/men,fashion,clothing?lock=3"},
    {"id": 4, "name": "Classic Hoodie", "category": "Men", "price": 1392, "image": "https://loremflickr.com/600/600/men,fashion,clothing?lock=4"},
    {"id": 5, "name": "Classic Jacket", "category": "Men", "price": 1565, "image": "https://loremflickr.com/600/600/men,fashion,clothing?lock=5"},
    {"id": 6, "name": "Classic Jeans", "category": "Men", "price": 1738, "image": "https://loremflickr.com/600/600/men,fashion,clothing?lock=6"},
    {"id": 7, "name": "Classic Chino Pants", "category": "Men", "price": 1911, "image": "https://loremflickr.com/600/600/men,fashion,clothing?lock=7"},
    {"id": 8, "name": "Classic Sweatshirt", "category": "Men", "price": 2084, "image": "https://loremflickr.com/600/600/men,fashion,clothing?lock=8"},
    {"id": 9, "name": "Classic Formal Shirt", "category": "Men", "price": 2257, "image": "https://loremflickr.com/600/600/men,fashion,clothing?lock=9"},
    {"id": 10, "name": "Classic Shorts", "category": "Men", "price": 2430, "image": "https://loremflickr.com/600/600/men,fashion,clothing?lock=10"},
    {"id": 11, "name": "Premium T-Shirt", "category": "Men", "price": 2603, "image": "https://loremflickr.com/600/600/men,fashion,clothing?lock=11"},
    {"id": 12, "name": "Premium Casual Shirt", "category": "Men", "price": 2776, "image": "https://loremflickr.com/600/600/men,fashion,clothing?lock=12"},
    {"id": 13, "name": "Premium Polo Shirt", "category": "Men", "price": 2949, "image": "https://loremflickr.com/600/600/men,fashion,clothing?lock=13"},
    {"id": 14, "name": "Premium Hoodie", "category": "Men", "price": 3122, "image": "https://loremflickr.com/600/600/men,fashion,clothing?lock=14"},
    {"id": 15, "name": "Premium Jacket", "category": "Men", "price": 3295, "image": "https://loremflickr.com/600/600/men,fashion,clothing?lock=15"},
    {"id": 16, "name": "Premium Jeans", "category": "Men", "price": 3468, "image": "https://loremflickr.com/600/600/men,fashion,clothing?lock=16"},
    {"id": 17, "name": "Premium Chino Pants", "category": "Men", "price": 3641, "image": "https://loremflickr.com/600/600/men,fashion,clothing?lock=17"},
    {"id": 18, "name": "Premium Sweatshirt", "category": "Men", "price": 3814, "image": "https://loremflickr.com/600/600/men,fashion,clothing?lock=18"},
    {"id": 19, "name": "Premium Formal Shirt", "category": "Men", "price": 3987, "image": "https://loremflickr.com/600/600/men,fashion,clothing?lock=19"},
    {"id": 20, "name": "Premium Shorts", "category": "Men", "price": 4160, "image": "https://loremflickr.com/600/600/men,fashion,clothing?lock=20"},
    {"id": 21, "name": "Modern T-Shirt", "category": "Men", "price": 4333, "image": "https://loremflickr.com/600/600/men,fashion,clothing?lock=21"},
    {"id": 22, "name": "Modern Casual Shirt", "category": "Men", "price": 4506, "image": "https://loremflickr.com/600/600/men,fashion,clothing?lock=22"},
    {"id": 23, "name": "Modern Polo Shirt", "category": "Men", "price": 4679, "image": "https://loremflickr.com/600/600/men,fashion,clothing?lock=23"},
    {"id": 24, "name": "Modern Hoodie", "category": "Men", "price": 4852, "image": "https://loremflickr.com/600/600/men,fashion,clothing?lock=24"},
    {"id": 25, "name": "Modern Jacket", "category": "Men", "price": 725, "image": "https://loremflickr.com/600/600/men,fashion,clothing?lock=25"},
    {"id": 26, "name": "Modern Jeans", "category": "Men", "price": 898, "image": "https://loremflickr.com/600/600/men,fashion,clothing?lock=26"},
    {"id": 27, "name": "Modern Chino Pants", "category": "Men", "price": 1071, "image": "https://loremflickr.com/600/600/men,fashion,clothing?lock=27"},
    {"id": 28, "name": "Modern Sweatshirt", "category": "Men", "price": 1244, "image": "https://loremflickr.com/600/600/men,fashion,clothing?lock=28"},
    {"id": 29, "name": "Modern Formal Shirt", "category": "Men", "price": 1417, "image": "https://loremflickr.com/600/600/men,fashion,clothing?lock=29"},
    {"id": 30, "name": "Modern Shorts", "category": "Men", "price": 1590, "image": "https://loremflickr.com/600/600/men,fashion,clothing?lock=30"},
    {"id": 31, "name": "Essential T-Shirt", "category": "Men", "price": 1763, "image": "https://loremflickr.com/600/600/men,fashion,clothing?lock=31"},
    {"id": 32, "name": "Essential Casual Shirt", "category": "Men", "price": 1936, "image": "https://loremflickr.com/600/600/men,fashion,clothing?lock=32"},
    {"id": 33, "name": "Essential Polo Shirt", "category": "Men", "price": 2109, "image": "https://loremflickr.com/600/600/men,fashion,clothing?lock=33"},
    {"id": 34, "name": "Essential Hoodie", "category": "Men", "price": 2282, "image": "https://loremflickr.com/600/600/men,fashion,clothing?lock=34"},
    {"id": 35, "name": "Essential Jacket", "category": "Men", "price": 2455, "image": "https://loremflickr.com/600/600/men,fashion,clothing?lock=35"},
    {"id": 36, "name": "Essential Jeans", "category": "Men", "price": 2628, "image": "https://loremflickr.com/600/600/men,fashion,clothing?lock=36"},
    {"id": 37, "name": "Essential Chino Pants", "category": "Men", "price": 2801, "image": "https://loremflickr.com/600/600/men,fashion,clothing?lock=37"},
    {"id": 38, "name": "Essential Sweatshirt", "category": "Men", "price": 2974, "image": "https://loremflickr.com/600/600/men,fashion,clothing?lock=38"},
    {"id": 39, "name": "Essential Formal Shirt", "category": "Men", "price": 3147, "image": "https://loremflickr.com/600/600/men,fashion,clothing?lock=39"},
    {"id": 40, "name": "Essential Shorts", "category": "Men", "price": 3320, "image": "https://loremflickr.com/600/600/men,fashion,clothing?lock=40"},
    {"id": 41, "name": "Urban T-Shirt", "category": "Men", "price": 3493, "image": "https://loremflickr.com/600/600/men,fashion,clothing?lock=41"},
    {"id": 42, "name": "Urban Casual Shirt", "category": "Men", "price": 3666, "image": "https://loremflickr.com/600/600/men,fashion,clothing?lock=42"},
    {"id": 43, "name": "Urban Polo Shirt", "category": "Men", "price": 3839, "image": "https://loremflickr.com/600/600/men,fashion,clothing?lock=43"},
    {"id": 44, "name": "Urban Hoodie", "category": "Men", "price": 4012, "image": "https://loremflickr.com/600/600/men,fashion,clothing?lock=44"},
    {"id": 45, "name": "Urban Jacket", "category": "Men", "price": 4185, "image": "https://loremflickr.com/600/600/men,fashion,clothing?lock=45"},
    {"id": 46, "name": "Urban Jeans", "category": "Men", "price": 4358, "image": "https://loremflickr.com/600/600/men,fashion,clothing?lock=46"},
    {"id": 47, "name": "Urban Chino Pants", "category": "Men", "price": 4531, "image": "https://loremflickr.com/600/600/men,fashion,clothing?lock=47"},
    {"id": 48, "name": "Urban Sweatshirt", "category": "Men", "price": 4704, "image": "https://loremflickr.com/600/600/men,fashion,clothing?lock=48"},
    {"id": 49, "name": "Urban Formal Shirt", "category": "Men", "price": 4877, "image": "https://loremflickr.com/600/600/men,fashion,clothing?lock=49"},
    {"id": 50, "name": "Urban Shorts", "category": "Men", "price": 750, "image": "https://loremflickr.com/600/600/men,fashion,clothing?lock=50"},
    {"id": 51, "name": "Elegant Fashion Top", "category": "Women", "price": 923, "image": "https://loremflickr.com/600/600/women,fashion,clothing?lock=51"},
    {"id": 52, "name": "Elegant Kurti", "category": "Women", "price": 1096, "image": "https://loremflickr.com/600/600/women,fashion,clothing?lock=52"},
    {"id": 53, "name": "Elegant Dress", "category": "Women", "price": 1269, "image": "https://loremflickr.com/600/600/women,fashion,clothing?lock=53"},
    {"id": 54, "name": "Elegant Blouse", "category": "Women", "price": 1442, "image": "https://loremflickr.com/600/600/women,fashion,clothing?lock=54"},
    {"id": 55, "name": "Elegant Cardigan", "category": "Women", "price": 1615, "image": "https://loremflickr.com/600/600/women,fashion,clothing?lock=55"},
    {"id": 56, "name": "Elegant Jeans", "category": "Women", "price": 1788, "image": "https://loremflickr.com/600/600/women,fashion,clothing?lock=56"},
    {"id": 57, "name": "Elegant Skirt", "category": "Women", "price": 1961, "image": "https://loremflickr.com/600/600/women,fashion,clothing?lock=57"},
    {"id": 58, "name": "Elegant Jumpsuit", "category": "Women", "price": 2134, "image": "https://loremflickr.com/600/600/women,fashion,clothing?lock=58"},
    {"id": 59, "name": "Elegant Sweater", "category": "Women", "price": 2307, "image": "https://loremflickr.com/600/600/women,fashion,clothing?lock=59"},
    {"id": 60, "name": "Elegant Tunic", "category": "Women", "price": 2480, "image": "https://loremflickr.com/600/600/women,fashion,clothing?lock=60"},
    {"id": 61, "name": "Classic Fashion Top", "category": "Women", "price": 2653, "image": "https://loremflickr.com/600/600/women,fashion,clothing?lock=61"},
    {"id": 62, "name": "Classic Kurti", "category": "Women", "price": 2826, "image": "https://loremflickr.com/600/600/women,fashion,clothing?lock=62"},
    {"id": 63, "name": "Classic Dress", "category": "Women", "price": 2999, "image": "https://loremflickr.com/600/600/women,fashion,clothing?lock=63"},
    {"id": 64, "name": "Classic Blouse", "category": "Women", "price": 3172, "image": "https://loremflickr.com/600/600/women,fashion,clothing?lock=64"},
    {"id": 65, "name": "Classic Cardigan", "category": "Women", "price": 3345, "image": "https://loremflickr.com/600/600/women,fashion,clothing?lock=65"},
    {"id": 66, "name": "Classic Jeans", "category": "Women", "price": 3518, "image": "https://loremflickr.com/600/600/women,fashion,clothing?lock=66"},
    {"id": 67, "name": "Classic Skirt", "category": "Women", "price": 3691, "image": "https://loremflickr.com/600/600/women,fashion,clothing?lock=67"},
    {"id": 68, "name": "Classic Jumpsuit", "category": "Women", "price": 3864, "image": "https://loremflickr.com/600/600/women,fashion,clothing?lock=68"},
    {"id": 69, "name": "Classic Sweater", "category": "Women", "price": 4037, "image": "https://loremflickr.com/600/600/women,fashion,clothing?lock=69"},
    {"id": 70, "name": "Classic Tunic", "category": "Women", "price": 4210, "image": "https://loremflickr.com/600/600/women,fashion,clothing?lock=70"},
    {"id": 71, "name": "Premium Fashion Top", "category": "Women", "price": 4383, "image": "https://loremflickr.com/600/600/women,fashion,clothing?lock=71"},
    {"id": 72, "name": "Premium Kurti", "category": "Women", "price": 4556, "image": "https://loremflickr.com/600/600/women,fashion,clothing?lock=72"},
    {"id": 73, "name": "Premium Dress", "category": "Women", "price": 4729, "image": "https://loremflickr.com/600/600/women,fashion,clothing?lock=73"},
    {"id": 74, "name": "Premium Blouse", "category": "Women", "price": 4902, "image": "https://loremflickr.com/600/600/women,fashion,clothing?lock=74"},
    {"id": 75, "name": "Premium Cardigan", "category": "Women", "price": 775, "image": "https://loremflickr.com/600/600/women,fashion,clothing?lock=75"},
    {"id": 76, "name": "Premium Jeans", "category": "Women", "price": 948, "image": "https://loremflickr.com/600/600/women,fashion,clothing?lock=76"},
    {"id": 77, "name": "Premium Skirt", "category": "Women", "price": 1121, "image": "https://loremflickr.com/600/600/women,fashion,clothing?lock=77"},
    {"id": 78, "name": "Premium Jumpsuit", "category": "Women", "price": 1294, "image": "https://loremflickr.com/600/600/women,fashion,clothing?lock=78"},
    {"id": 79, "name": "Premium Sweater", "category": "Women", "price": 1467, "image": "https://loremflickr.com/600/600/women,fashion,clothing?lock=79"},
    {"id": 80, "name": "Premium Tunic", "category": "Women", "price": 1640, "image": "https://loremflickr.com/600/600/women,fashion,clothing?lock=80"},
    {"id": 81, "name": "Modern Fashion Top", "category": "Women", "price": 1813, "image": "https://loremflickr.com/600/600/women,fashion,clothing?lock=81"},
    {"id": 82, "name": "Modern Kurti", "category": "Women", "price": 1986, "image": "https://loremflickr.com/600/600/women,fashion,clothing?lock=82"},
    {"id": 83, "name": "Modern Dress", "category": "Women", "price": 2159, "image": "https://loremflickr.com/600/600/women,fashion,clothing?lock=83"},
    {"id": 84, "name": "Modern Blouse", "category": "Women", "price": 2332, "image": "https://loremflickr.com/600/600/women,fashion,clothing?lock=84"},
    {"id": 85, "name": "Modern Cardigan", "category": "Women", "price": 2505, "image": "https://loremflickr.com/600/600/women,fashion,clothing?lock=85"},
    {"id": 86, "name": "Modern Jeans", "category": "Women", "price": 2678, "image": "https://loremflickr.com/600/600/women,fashion,clothing?lock=86"},
    {"id": 87, "name": "Modern Skirt", "category": "Women", "price": 2851, "image": "https://loremflickr.com/600/600/women,fashion,clothing?lock=87"},
    {"id": 88, "name": "Modern Jumpsuit", "category": "Women", "price": 3024, "image": "https://loremflickr.com/600/600/women,fashion,clothing?lock=88"},
    {"id": 89, "name": "Modern Sweater", "category": "Women", "price": 3197, "image": "https://loremflickr.com/600/600/women,fashion,clothing?lock=89"},
    {"id": 90, "name": "Modern Tunic", "category": "Women", "price": 3370, "image": "https://loremflickr.com/600/600/women,fashion,clothing?lock=90"},
    {"id": 91, "name": "Chic Fashion Top", "category": "Women", "price": 3543, "image": "https://loremflickr.com/600/600/women,fashion,clothing?lock=91"},
    {"id": 92, "name": "Chic Kurti", "category": "Women", "price": 3716, "image": "https://loremflickr.com/600/600/women,fashion,clothing?lock=92"},
    {"id": 93, "name": "Chic Dress", "category": "Women", "price": 3889, "image": "https://loremflickr.com/600/600/women,fashion,clothing?lock=93"},
    {"id": 94, "name": "Chic Blouse", "category": "Women", "price": 4062, "image": "https://loremflickr.com/600/600/women,fashion,clothing?lock=94"},
    {"id": 95, "name": "Chic Cardigan", "category": "Women", "price": 4235, "image": "https://loremflickr.com/600/600/women,fashion,clothing?lock=95"},
    {"id": 96, "name": "Chic Jeans", "category": "Women", "price": 4408, "image": "https://loremflickr.com/600/600/women,fashion,clothing?lock=96"},
    {"id": 97, "name": "Chic Skirt", "category": "Women", "price": 4581, "image": "https://loremflickr.com/600/600/women,fashion,clothing?lock=97"},
    {"id": 98, "name": "Chic Jumpsuit", "category": "Women", "price": 4754, "image": "https://loremflickr.com/600/600/women,fashion,clothing?lock=98"},
    {"id": 99, "name": "Chic Sweater", "category": "Women", "price": 4927, "image": "https://loremflickr.com/600/600/women,fashion,clothing?lock=99"},
    {"id": 100, "name": "Chic Tunic", "category": "Women", "price": 800, "image": "https://loremflickr.com/600/600/women,fashion,clothing?lock=100"},
    {"id": 101, "name": "Urban Sneakers", "category": "Shoes", "price": 973, "image": "https://loremflickr.com/600/600/shoes,sneakers,footwear?lock=101"},
    {"id": 102, "name": "Urban Running Shoes", "category": "Shoes", "price": 1146, "image": "https://loremflickr.com/600/600/shoes,sneakers,footwear?lock=102"},
    {"id": 103, "name": "Urban Casual Shoes", "category": "Shoes", "price": 1319, "image": "https://loremflickr.com/600/600/shoes,sneakers,footwear?lock=103"},
    {"id": 104, "name": "Urban Loafers", "category": "Shoes", "price": 1492, "image": "https://loremflickr.com/600/600/shoes,sneakers,footwear?lock=104"},
    {"id": 105, "name": "Urban Formal Shoes", "category": "Shoes", "price": 1665, "image": "https://loremflickr.com/600/600/shoes,sneakers,footwear?lock=105"},
    {"id": 106, "name": "Urban Canvas Shoes", "category": "Shoes", "price": 1838, "image": "https://loremflickr.com/600/600/shoes,sneakers,footwear?lock=106"},
    {"id": 107, "name": "Urban Slip-ons", "category": "Shoes", "price": 2011, "image": "https://loremflickr.com/600/600/shoes,sneakers,footwear?lock=107"},
    {"id": 108, "name": "Urban Walking Shoes", "category": "Shoes", "price": 2184, "image": "https://loremflickr.com/600/600/shoes,sneakers,footwear?lock=108"},
    {"id": 109, "name": "Urban Boots", "category": "Shoes", "price": 2357, "image": "https://loremflickr.com/600/600/shoes,sneakers,footwear?lock=109"},
    {"id": 110, "name": "Urban Sandals", "category": "Shoes", "price": 2530, "image": "https://loremflickr.com/600/600/shoes,sneakers,footwear?lock=110"},
    {"id": 111, "name": "Comfort Sneakers", "category": "Shoes", "price": 2703, "image": "https://loremflickr.com/600/600/shoes,sneakers,footwear?lock=111"},
    {"id": 112, "name": "Comfort Running Shoes", "category": "Shoes", "price": 2876, "image": "https://loremflickr.com/600/600/shoes,sneakers,footwear?lock=112"},
    {"id": 113, "name": "Comfort Casual Shoes", "category": "Shoes", "price": 3049, "image": "https://loremflickr.com/600/600/shoes,sneakers,footwear?lock=113"},
    {"id": 114, "name": "Comfort Loafers", "category": "Shoes", "price": 3222, "image": "https://loremflickr.com/600/600/shoes,sneakers,footwear?lock=114"},
    {"id": 115, "name": "Comfort Formal Shoes", "category": "Shoes", "price": 3395, "image": "https://loremflickr.com/600/600/shoes,sneakers,footwear?lock=115"},
    {"id": 116, "name": "Comfort Canvas Shoes", "category": "Shoes", "price": 3568, "image": "https://loremflickr.com/600/600/shoes,sneakers,footwear?lock=116"},
    {"id": 117, "name": "Comfort Slip-ons", "category": "Shoes", "price": 3741, "image": "https://loremflickr.com/600/600/shoes,sneakers,footwear?lock=117"},
    {"id": 118, "name": "Comfort Walking Shoes", "category": "Shoes", "price": 3914, "image": "https://loremflickr.com/600/600/shoes,sneakers,footwear?lock=118"},
    {"id": 119, "name": "Comfort Boots", "category": "Shoes", "price": 4087, "image": "https://loremflickr.com/600/600/shoes,sneakers,footwear?lock=119"},
    {"id": 120, "name": "Comfort Sandals", "category": "Shoes", "price": 4260, "image": "https://loremflickr.com/600/600/shoes,sneakers,footwear?lock=120"},
    {"id": 121, "name": "Classic Sneakers", "category": "Shoes", "price": 4433, "image": "https://loremflickr.com/600/600/shoes,sneakers,footwear?lock=121"},
    {"id": 122, "name": "Classic Running Shoes", "category": "Shoes", "price": 4606, "image": "https://loremflickr.com/600/600/shoes,sneakers,footwear?lock=122"},
    {"id": 123, "name": "Classic Casual Shoes", "category": "Shoes", "price": 4779, "image": "https://loremflickr.com/600/600/shoes,sneakers,footwear?lock=123"},
    {"id": 124, "name": "Classic Loafers", "category": "Shoes", "price": 4952, "image": "https://loremflickr.com/600/600/shoes,sneakers,footwear?lock=124"},
    {"id": 125, "name": "Classic Formal Shoes", "category": "Shoes", "price": 825, "image": "https://loremflickr.com/600/600/shoes,sneakers,footwear?lock=125"},
    {"id": 126, "name": "Classic Canvas Shoes", "category": "Shoes", "price": 998, "image": "https://loremflickr.com/600/600/shoes,sneakers,footwear?lock=126"},
    {"id": 127, "name": "Classic Slip-ons", "category": "Shoes", "price": 1171, "image": "https://loremflickr.com/600/600/shoes,sneakers,footwear?lock=127"},
    {"id": 128, "name": "Classic Walking Shoes", "category": "Shoes", "price": 1344, "image": "https://loremflickr.com/600/600/shoes,sneakers,footwear?lock=128"},
    {"id": 129, "name": "Classic Boots", "category": "Shoes", "price": 1517, "image": "https://loremflickr.com/600/600/shoes,sneakers,footwear?lock=129"},
    {"id": 130, "name": "Classic Sandals", "category": "Shoes", "price": 1690, "image": "https://loremflickr.com/600/600/shoes,sneakers,footwear?lock=130"},
    {"id": 131, "name": "Sport Sneakers", "category": "Shoes", "price": 1863, "image": "https://loremflickr.com/600/600/shoes,sneakers,footwear?lock=131"},
    {"id": 132, "name": "Sport Running Shoes", "category": "Shoes", "price": 2036, "image": "https://loremflickr.com/600/600/shoes,sneakers,footwear?lock=132"},
    {"id": 133, "name": "Sport Casual Shoes", "category": "Shoes", "price": 2209, "image": "https://loremflickr.com/600/600/shoes,sneakers,footwear?lock=133"},
    {"id": 134, "name": "Sport Loafers", "category": "Shoes", "price": 2382, "image": "https://loremflickr.com/600/600/shoes,sneakers,footwear?lock=134"},
    {"id": 135, "name": "Sport Formal Shoes", "category": "Shoes", "price": 2555, "image": "https://loremflickr.com/600/600/shoes,sneakers,footwear?lock=135"},
    {"id": 136, "name": "Sport Canvas Shoes", "category": "Shoes", "price": 2728, "image": "https://loremflickr.com/600/600/shoes,sneakers,footwear?lock=136"},
    {"id": 137, "name": "Sport Slip-ons", "category": "Shoes", "price": 2901, "image": "https://loremflickr.com/600/600/shoes,sneakers,footwear?lock=137"},
    {"id": 138, "name": "Sport Walking Shoes", "category": "Shoes", "price": 3074, "image": "https://loremflickr.com/600/600/shoes,sneakers,footwear?lock=138"},
    {"id": 139, "name": "Sport Boots", "category": "Shoes", "price": 3247, "image": "https://loremflickr.com/600/600/shoes,sneakers,footwear?lock=139"},
    {"id": 140, "name": "Sport Sandals", "category": "Shoes", "price": 3420, "image": "https://loremflickr.com/600/600/shoes,sneakers,footwear?lock=140"},
    {"id": 141, "name": "Everyday Sneakers", "category": "Shoes", "price": 3593, "image": "https://loremflickr.com/600/600/shoes,sneakers,footwear?lock=141"},
    {"id": 142, "name": "Everyday Running Shoes", "category": "Shoes", "price": 3766, "image": "https://loremflickr.com/600/600/shoes,sneakers,footwear?lock=142"},
    {"id": 143, "name": "Everyday Casual Shoes", "category": "Shoes", "price": 3939, "image": "https://loremflickr.com/600/600/shoes,sneakers,footwear?lock=143"},
    {"id": 144, "name": "Everyday Loafers", "category": "Shoes", "price": 4112, "image": "https://loremflickr.com/600/600/shoes,sneakers,footwear?lock=144"},
    {"id": 145, "name": "Everyday Formal Shoes", "category": "Shoes", "price": 4285, "image": "https://loremflickr.com/600/600/shoes,sneakers,footwear?lock=145"},
    {"id": 146, "name": "Everyday Canvas Shoes", "category": "Shoes", "price": 4458, "image": "https://loremflickr.com/600/600/shoes,sneakers,footwear?lock=146"},
    {"id": 147, "name": "Everyday Slip-ons", "category": "Shoes", "price": 4631, "image": "https://loremflickr.com/600/600/shoes,sneakers,footwear?lock=147"},
    {"id": 148, "name": "Everyday Walking Shoes", "category": "Shoes", "price": 4804, "image": "https://loremflickr.com/600/600/shoes,sneakers,footwear?lock=148"},
    {"id": 149, "name": "Everyday Boots", "category": "Shoes", "price": 4977, "image": "https://loremflickr.com/600/600/shoes,sneakers,footwear?lock=149"},
    {"id": 150, "name": "Everyday Sandals", "category": "Shoes", "price": 850, "image": "https://loremflickr.com/600/600/shoes,sneakers,footwear?lock=150"},
    {"id": 151, "name": "Elegant Handbag", "category": "Bags & Accessories", "price": 1023, "image": "https://loremflickr.com/600/600/bags,handbag,accessories?lock=151"},
    {"id": 152, "name": "Elegant Backpack", "category": "Bags & Accessories", "price": 1196, "image": "https://loremflickr.com/600/600/bags,handbag,accessories?lock=152"},
    {"id": 153, "name": "Elegant Crossbody Bag", "category": "Bags & Accessories", "price": 1369, "image": "https://loremflickr.com/600/600/bags,handbag,accessories?lock=153"},
    {"id": 154, "name": "Elegant Wallet", "category": "Bags & Accessories", "price": 1542, "image": "https://loremflickr.com/600/600/bags,handbag,accessories?lock=154"},
    {"id": 155, "name": "Elegant Tote Bag", "category": "Bags & Accessories", "price": 1715, "image": "https://loremflickr.com/600/600/bags,handbag,accessories?lock=155"},
    {"id": 156, "name": "Elegant Belt", "category": "Bags & Accessories", "price": 1888, "image": "https://loremflickr.com/600/600/bags,handbag,accessories?lock=156"},
    {"id": 157, "name": "Elegant Cap", "category": "Bags & Accessories", "price": 2061, "image": "https://loremflickr.com/600/600/bags,handbag,accessories?lock=157"},
    {"id": 158, "name": "Elegant Sunglasses", "category": "Bags & Accessories", "price": 2234, "image": "https://loremflickr.com/600/600/bags,handbag,accessories?lock=158"},
    {"id": 159, "name": "Elegant Travel Bag", "category": "Bags & Accessories", "price": 2407, "image": "https://loremflickr.com/600/600/bags,handbag,accessories?lock=159"},
    {"id": 160, "name": "Elegant Clutch", "category": "Bags & Accessories", "price": 2580, "image": "https://loremflickr.com/600/600/bags,handbag,accessories?lock=160"},
    {"id": 161, "name": "Everyday Handbag", "category": "Bags & Accessories", "price": 2753, "image": "https://loremflickr.com/600/600/bags,handbag,accessories?lock=161"},
    {"id": 162, "name": "Everyday Backpack", "category": "Bags & Accessories", "price": 2926, "image": "https://loremflickr.com/600/600/bags,handbag,accessories?lock=162"},
    {"id": 163, "name": "Everyday Crossbody Bag", "category": "Bags & Accessories", "price": 3099, "image": "https://loremflickr.com/600/600/bags,handbag,accessories?lock=163"},
    {"id": 164, "name": "Everyday Wallet", "category": "Bags & Accessories", "price": 3272, "image": "https://loremflickr.com/600/600/bags,handbag,accessories?lock=164"},
    {"id": 165, "name": "Everyday Tote Bag", "category": "Bags & Accessories", "price": 3445, "image": "https://loremflickr.com/600/600/bags,handbag,accessories?lock=165"},
    {"id": 166, "name": "Everyday Belt", "category": "Bags & Accessories", "price": 3618, "image": "https://loremflickr.com/600/600/bags,handbag,accessories?lock=166"},
    {"id": 167, "name": "Everyday Cap", "category": "Bags & Accessories", "price": 3791, "image": "https://loremflickr.com/600/600/bags,handbag,accessories?lock=167"},
    {"id": 168, "name": "Everyday Sunglasses", "category": "Bags & Accessories", "price": 3964, "image": "https://loremflickr.com/600/600/bags,handbag,accessories?lock=168"},
    {"id": 169, "name": "Everyday Travel Bag", "category": "Bags & Accessories", "price": 4137, "image": "https://loremflickr.com/600/600/bags,handbag,accessories?lock=169"},
    {"id": 170, "name": "Everyday Clutch", "category": "Bags & Accessories", "price": 4310, "image": "https://loremflickr.com/600/600/bags,handbag,accessories?lock=170"},
    {"id": 171, "name": "Premium Handbag", "category": "Bags & Accessories", "price": 4483, "image": "https://loremflickr.com/600/600/bags,handbag,accessories?lock=171"},
    {"id": 172, "name": "Premium Backpack", "category": "Bags & Accessories", "price": 4656, "image": "https://loremflickr.com/600/600/bags,handbag,accessories?lock=172"},
    {"id": 173, "name": "Premium Crossbody Bag", "category": "Bags & Accessories", "price": 4829, "image": "https://loremflickr.com/600/600/bags,handbag,accessories?lock=173"},
    {"id": 174, "name": "Premium Wallet", "category": "Bags & Accessories", "price": 702, "image": "https://loremflickr.com/600/600/bags,handbag,accessories?lock=174"},
    {"id": 175, "name": "Premium Tote Bag", "category": "Bags & Accessories", "price": 875, "image": "https://loremflickr.com/600/600/bags,handbag,accessories?lock=175"},
    {"id": 176, "name": "Premium Belt", "category": "Bags & Accessories", "price": 1048, "image": "https://loremflickr.com/600/600/bags,handbag,accessories?lock=176"},
    {"id": 177, "name": "Premium Cap", "category": "Bags & Accessories", "price": 1221, "image": "https://loremflickr.com/600/600/bags,handbag,accessories?lock=177"},
    {"id": 178, "name": "Premium Sunglasses", "category": "Bags & Accessories", "price": 1394, "image": "https://loremflickr.com/600/600/bags,handbag,accessories?lock=178"},
    {"id": 179, "name": "Premium Travel Bag", "category": "Bags & Accessories", "price": 1567, "image": "https://loremflickr.com/600/600/bags,handbag,accessories?lock=179"},
    {"id": 180, "name": "Premium Clutch", "category": "Bags & Accessories", "price": 1740, "image": "https://loremflickr.com/600/600/bags,handbag,accessories?lock=180"},
    {"id": 181, "name": "Minimal Handbag", "category": "Bags & Accessories", "price": 1913, "image": "https://loremflickr.com/600/600/bags,handbag,accessories?lock=181"},
    {"id": 182, "name": "Minimal Backpack", "category": "Bags & Accessories", "price": 2086, "image": "https://loremflickr.com/600/600/bags,handbag,accessories?lock=182"},
    {"id": 183, "name": "Minimal Crossbody Bag", "category": "Bags & Accessories", "price": 2259, "image": "https://loremflickr.com/600/600/bags,handbag,accessories?lock=183"},
    {"id": 184, "name": "Minimal Wallet", "category": "Bags & Accessories", "price": 2432, "image": "https://loremflickr.com/600/600/bags,handbag,accessories?lock=184"},
    {"id": 185, "name": "Minimal Tote Bag", "category": "Bags & Accessories", "price": 2605, "image": "https://loremflickr.com/600/600/bags,handbag,accessories?lock=185"},
    {"id": 186, "name": "Minimal Belt", "category": "Bags & Accessories", "price": 2778, "image": "https://loremflickr.com/600/600/bags,handbag,accessories?lock=186"},
    {"id": 187, "name": "Minimal Cap", "category": "Bags & Accessories", "price": 2951, "image": "https://loremflickr.com/600/600/bags,handbag,accessories?lock=187"},
    {"id": 188, "name": "Minimal Sunglasses", "category": "Bags & Accessories", "price": 3124, "image": "https://loremflickr.com/600/600/bags,handbag,accessories?lock=188"},
    {"id": 189, "name": "Minimal Travel Bag", "category": "Bags & Accessories", "price": 3297, "image": "https://loremflickr.com/600/600/bags,handbag,accessories?lock=189"},
    {"id": 190, "name": "Minimal Clutch", "category": "Bags & Accessories", "price": 3470, "image": "https://loremflickr.com/600/600/bags,handbag,accessories?lock=190"},
    {"id": 191, "name": "Classic Handbag", "category": "Bags & Accessories", "price": 3643, "image": "https://loremflickr.com/600/600/bags,handbag,accessories?lock=191"},
    {"id": 192, "name": "Classic Backpack", "category": "Bags & Accessories", "price": 3816, "image": "https://loremflickr.com/600/600/bags,handbag,accessories?lock=192"},
    {"id": 193, "name": "Classic Crossbody Bag", "category": "Bags & Accessories", "price": 3989, "image": "https://loremflickr.com/600/600/bags,handbag,accessories?lock=193"},
    {"id": 194, "name": "Classic Wallet", "category": "Bags & Accessories", "price": 4162, "image": "https://loremflickr.com/600/600/bags,handbag,accessories?lock=194"},
    {"id": 195, "name": "Classic Tote Bag", "category": "Bags & Accessories", "price": 4335, "image": "https://loremflickr.com/600/600/bags,handbag,accessories?lock=195"},
    {"id": 196, "name": "Classic Belt", "category": "Bags & Accessories", "price": 4508, "image": "https://loremflickr.com/600/600/bags,handbag,accessories?lock=196"},
    {"id": 197, "name": "Classic Cap", "category": "Bags & Accessories", "price": 4681, "image": "https://loremflickr.com/600/600/bags,handbag,accessories?lock=197"},
    {"id": 198, "name": "Classic Sunglasses", "category": "Bags & Accessories", "price": 4854, "image": "https://loremflickr.com/600/600/bags,handbag,accessories?lock=198"},
    {"id": 199, "name": "Classic Travel Bag", "category": "Bags & Accessories", "price": 727, "image": "https://loremflickr.com/600/600/bags,handbag,accessories?lock=199"},
    {"id": 200, "name": "Classic Clutch", "category": "Bags & Accessories", "price": 900, "image": "https://loremflickr.com/600/600/bags,handbag,accessories?lock=200"},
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
