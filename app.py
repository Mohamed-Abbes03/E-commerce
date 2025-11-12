from flask import Flask, render_template_string, request, redirect, session, url_for, flash
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = 'S3cretKey99'

PRODUCTS = [
    {'id': 1, 'name': 'Laptop', 'price': 900, 'image': 'laptop.jpg', 'stock': 5},
    {'id': 2, 'name': 'Phone', 'price': 400, 'image': 'phone.jpg', 'stock': 10}
]
USERS = {'admin': generate_password_hash('pass123')}
ORDERS = []

def get_cart():
    return session.get('cart', [])

@app.route('/', methods=['GET'])
def index():
    user = session.get('user')
    cart = get_cart()
    html = open('templates.html').read()
    return render_template_string(html, products=PRODUCTS, cart=cart, user=user, orders=ORDERS)

@app.route('/login', methods=['POST'])
def login():
    username = request.form.get('username')
    password = request.form.get('password')
    hash = USERS.get(username)
    if hash and check_password_hash(hash, password):
        session['user'] = username
        flash('Logged in successfully!')
    else:
        flash('Invalid credentials.')
    return redirect(url_for('index'))

@app.route('/logout')
def logout():
    session.pop('user', None)
    session.pop('cart', None)
    flash('Logged out.')
    return redirect(url_for('index'))

@app.route('/add/<int:pid>')
def add_to_cart(pid):
    cart = get_cart()
    product = next((p for p in PRODUCTS if p['id'] == pid), None)
    if product and product['stock'] > 0:
        cart.append({'id': product['id'], 'name': product['name'], 'price': product['price']})
        product['stock'] -= 1
        session['cart'] = cart
        flash('Product added to cart.')
    else:
        flash('Product is out of stock.')
    return redirect(url_for('index'))

@app.route('/checkout')
def checkout():
    cart = get_cart()
    user = session.get('user')
    if cart and user:
        ORDERS.append({'user': user, 'items': list(cart)})
        session['cart'] = []
        flash('Order placed successfully!')
    else:
        flash('Login and add products to cart before checkout.')
    return redirect(url_for('index'))

@app.route('/admin/products', methods=['GET', 'POST'])
def admin_products():
    if session.get('user') != 'admin':
        flash('Admin privileges required.')
        return redirect(url_for('index'))
    if request.method == 'POST':
        name = request.form['name']
        price = int(request.form['price'])
        stock = int(request.form['stock'])
        if name and price > 0 and stock >= 0:
            PRODUCTS.append({'id': len(PRODUCTS)+1, 'name': name, 'price': price, 'image': 'default.jpg', 'stock': stock})
            flash('Product added.')
        else:
            flash('Invalid product details.')
    html = open('templates.html').read()
    return render_template_string(html, admin=True, products=PRODUCTS, user='admin', cart=[], orders=ORDERS)

if __name__ == "__main__":
    app.run(debug=True)
