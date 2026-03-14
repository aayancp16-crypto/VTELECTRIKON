import os
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, session

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "fallback_secret")

# ---------------- DATABASE ----------------
def init_db():
    conn = sqlite3.connect("database.db")
    c = conn.cursor()
    c.execute("""
    CREATE TABLE IF NOT EXISTS products(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        brand TEXT,
        price REAL,
        stock INTEGER,
        image TEXT
    )
    """)
    c.execute("SELECT COUNT(*) FROM products")
    count = c.fetchone()[0]
    if count == 0:
        c.execute("""
        INSERT INTO products (name,brand,price,stock,image)
        VALUES
        ('Multispan Digital Timer','Multispan',1200,5,'multispan_timer.jpg'),
        ('Sibass MCB','Sibass',850,2,'sibass_mcb.jpg')
        """)
    conn.commit()
    conn.close()

# ---------------- HOME ----------------
@app.route("/", methods=["GET", "HEAD"])
def home():
    conn = sqlite3.connect("database.db")
    c = conn.cursor()
    c.execute("SELECT * FROM products")
    products = c.fetchall()
    conn.close()
    return render_template("index.html", products=products)

# ---------------- ADD TO CART ----------------
@app.route("/add_to_cart/<int:product_id>")
def add_to_cart(product_id):
    cart = session.get("cart", [])
    cart.append(product_id)
    session["cart"] = cart
    return redirect(url_for("cart"))

# ---------------- CART PAGE ----------------
@app.route("/cart")
def cart():
    cart_ids = session.get("cart", [])
    conn = sqlite3.connect("database.db")
    c = conn.cursor()
    products = []
    for pid in cart_ids:
        c.execute("SELECT * FROM products WHERE id=?", (pid,))
        product = c.fetchone()
        if product:
            products.append(product)
    conn.close()
    return render_template("cart.html", products=products)

# ---------------- BUY PRODUCT ----------------
@app.route("/buy/<int:product_id>")
def buy(product_id):
    conn = sqlite3.connect("database.db")
    c = conn.cursor()
    c.execute("SELECT stock FROM products WHERE id=?", (product_id,))
    stock = c.fetchone()
    if stock and stock[0] > 0:
        c.execute("UPDATE products SET stock = stock - 1 WHERE id=?", (product_id,))
        conn.commit()
    conn.close()
    return redirect(url_for("home"))

# ---------------- STARTUP ----------------
if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000)
