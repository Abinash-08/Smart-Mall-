import qrcode
from ai_detector import detect_product
from flask import Flask, render_template, request, redirect
import sqlite3

app = Flask(__name__)

# CREATE DATABASE TABLES (runs once)
conn = sqlite3.connect('database/mall.db')
cursor = conn.cursor()

# USERS TABLE
cursor.execute("""
CREATE TABLE IF NOT EXISTS users(
id INTEGER PRIMARY KEY AUTOINCREMENT,
username TEXT,
email TEXT,
password TEXT
)
""")

# PRODUCTS TABLE
cursor.execute("""
CREATE TABLE IF NOT EXISTS products(
id INTEGER PRIMARY KEY AUTOINCREMENT,
name TEXT,
price INTEGER
)
""")

# SAMPLE PRODUCTS
# cursor.execute("INSERT INTO products (name,price) VALUES ('T-Shirt',799)")
# cursor.execute("INSERT INTO products (name,price) VALUES ('Jeans',1499)")
# cursor.execute("INSERT INTO products (name,price) VALUES ('Shoes',2999)")

cursor.execute("""
CREATE TABLE IF NOT EXISTS cart(
id INTEGER PRIMARY KEY AUTOINCREMENT,
product_id INTEGER
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS orders(
id INTEGER PRIMARY KEY AUTOINCREMENT,
product_name TEXT,
price INTEGER
)
""")

conn.commit()
conn.close()


# HOME PAGE
@app.route('/')
def home():
    return render_template("index.html")


# LOGIN PAGE
@app.route('/login')
def login():
    return render_template("login.html")


# REGISTER PAGE
@app.route('/register')
def register():
    return render_template("register.html")


# REGISTER USER
@app.route('/register', methods=['POST'])
def register_user():

    username = request.form['username']
    email = request.form['email']
    password = request.form['password']

    conn = sqlite3.connect('database/mall.db')
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO users (username,email,password) VALUES (?,?,?)",
        (username,email,password)
    )

    conn.commit()
    conn.close()

    return redirect('/login')


# LOGIN USER
@app.route('/login', methods=['POST'])
def login_user():

    email = request.form['email']
    password = request.form['password']

    conn = sqlite3.connect('database/mall.db')
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM users WHERE email=? AND password=?",
        (email,password)
    )

    user = cursor.fetchone()

    conn.close()

    if user:
        return redirect('/dashboard')
    else:
        return "Invalid Email or Password"


# DASHBOARD
@app.route('/dashboard')
def dashboard():
    return render_template("dashboard.html")


# CART PAGE
@app.route('/cart')
def cart():

    conn = sqlite3.connect('database/mall.db')
    cursor = conn.cursor()

    cursor.execute("""
    SELECT cart.id, products.name, products.price
    FROM cart
    JOIN products
    ON cart.product_id = products.id
    """)

    items = cursor.fetchall()

    total = sum(item[2] for item in items)

    conn.close()

    return render_template("cart.html", items=items, total=total)

@app.route('/scan')
def scan():
    return render_template("scan.html")




@app.route('/add_to_cart/<int:product_id>')
def add_to_cart(product_id):

    conn = sqlite3.connect('database/mall.db')
    cursor = conn.cursor()

    cursor.execute("INSERT INTO cart (product_id) VALUES (?)",(product_id,))

    conn.commit()
    conn.close()

    return redirect('/cart')


@app.route('/checkout')
def checkout():

    conn = sqlite3.connect('database/mall.db')
    cursor = conn.cursor()

    cursor.execute("""
    SELECT products.name, products.price
    FROM cart
    JOIN products
    ON cart.product_id = products.id
    """)

    items = cursor.fetchall()

    total = sum(item[1] for item in items)

    # save each product to orders table
    for item in items:
        cursor.execute(
            "INSERT INTO orders (product_name,price) VALUES (?,?)",
            (item[0],item[1])
        )

    cursor.execute("DELETE FROM cart")

    conn.commit()
    conn.close()

    return render_template("checkout.html", items=items, total=total)


@app.route('/remove/<int:id>')
def remove(id):

    conn = sqlite3.connect('database/mall.db')
    cursor = conn.cursor()

    cursor.execute("DELETE FROM cart WHERE id=?", (id,))

    conn.commit()
    conn.close()

    return redirect('/cart')


@app.route('/admin')
def admin():

    conn = sqlite3.connect('database/mall.db')
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM products ORDER BY id DESC LIMIT 10")

    products = cursor.fetchall()

    conn.close()

    return render_template("admin.html", products=products)
    

@app.route('/add_product', methods=['POST'])
def add_product():

    name = request.form['name']
    price = request.form['price']

    conn = sqlite3.connect('database/mall.db')
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO products (name,price) VALUES (?,?)",
        (name,price)
    )

    product_id = cursor.lastrowid

    conn.commit()
    conn.close()

    # Generate QR code
    img = qrcode.make(str(product_id))

    img.save(f"static/images/product_{product_id}.png")

    return redirect('/admin')


@app.route('/sales')
def sales():

    conn = sqlite3.connect('database/mall.db')
    cursor = conn.cursor()

    cursor.execute("SELECT SUM(price) FROM orders")
    revenue = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM orders")
    total_orders = cursor.fetchone()[0]

    conn.close()

    return render_template("sales.html", revenue=revenue, total_orders=total_orders)



@app.route('/orders')
def orders():

    conn = sqlite3.connect('database/mall.db')
    cursor = conn.cursor()

    cursor.execute("SELECT product_name, price FROM orders")

    orders = cursor.fetchall()

    conn.close()

    return render_template("orders.html", orders=orders)


@app.route('/ai_scan')
def ai_scan():

    product_id = detect_product()

    if product_id is None:
        return redirect('/dashboard')

    conn = sqlite3.connect('database/mall.db')
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO cart (product_id) VALUES (?)",
        (product_id,)
    )

    conn.commit()
    conn.close()

    return redirect('/cart')


if __name__ == "__main__":
    app.run(debug=True)