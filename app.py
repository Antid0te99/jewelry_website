from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from config import Config
from flask import jsonify


app = Flask(__name__)
app.config.from_object(Config)
app.secret_key = app.config.get("SECRET_KEY", "mysecretkey")
db = SQLAlchemy(app)

# -----------------------
# Database Models
# -----------------------
class Product(db.Model):
    __tablename__ = 'products'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text)
    price = db.Column(db.Numeric(10, 2))
    image_url = db.Column(db.String(255))
    designer = db.Column(db.String(50))
    category = db.Column(db.String(50))
    stock = db.Column(db.Integer, default=0)

class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    address = db.Column(db.Text, nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    phone = db.Column(db.String(20))
    password = db.Column(db.String(255), nullable=False)

class CartItem(db.Model):
    __tablename__ = 'cart_items'
    id = db.Column(db.Integer, primary_key=True)
    
    # User info
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    user_name = db.Column(db.String(100), nullable=False)
    user_email = db.Column(db.String(120), nullable=False)
    user_address = db.Column(db.String(255), nullable=True)

    # Product info
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
    quantity = db.Column(db.Integer, default=1, nullable=False)
    
    added_on = db.Column(db.DateTime, default=db.func.current_timestamp())

    # Relationships
    user = db.relationship('User', backref='cart_items')
    product = db.relationship('Product')

    def __repr__(self):
        return f"<CartItem {self.user_name} - {self.product.name} x{self.quantity}>"

# -----------------------
# Routes
# -----------------------
@app.route('/')
def index():
    products = Product.query.filter_by(category='Handmade').all()
    user_id = session.get('user_id')  # None if not logged in
    return render_template('index.html', products=products, user_id=user_id)

@app.route('/products')
def products_page():
    rings = Product.query.filter_by(category='Rings').all()
    necklaces = Product.query.filter_by(category='Necklaces').all()
    earrings = Product.query.filter_by(category='Earrings').all()
    bracelets = Product.query.filter_by(category='Bracelets').all()

    logged_in = 'user_id' in session

    return render_template(
        'product.html',
        rings=rings,
        necklaces=necklaces,
        earrings=earrings,
        bracelets=bracelets,
        logged_in=logged_in
    )


@app.route('/login')
def login_select():
    products = Product.query.filter_by(category='Handmade').all()
    return render_template('login.html')

# -----------------------
# User Routes
# -----------------------
@app.route('/login/user', methods=['GET', 'POST'])
def user_login():
    error = None
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password, password):
            session['user_id'] = user.id
            session['username'] = user.name
            return redirect(url_for('user_home'))
        else:
            error = "Invalid email or password"
    return render_template('user_login.html', error=error)

@app.route('/user_home')
def user_home():
    if 'user_id' not in session:
        flash('Please log in first.', 'warning')
        return redirect(url_for('user_login'))

    # Fetch products from database or any data source
    products = Product.query.filter_by(category='Handmade').all()
    return render_template('user_home.html', products=products)

@app.route('/user/products')
def user_products():
    if 'username' not in session:
        return redirect(url_for('user_login'))
    rings = Product.query.filter_by(category='Rings').all()
    necklaces = Product.query.filter_by(category='Necklaces').all()
    earrings = Product.query.filter_by(category='Earrings').all()
    bracelets = Product.query.filter_by(category='Bracelets').all()
    return render_template(
        'user_products.html',
        rings=rings,
        necklaces=necklaces,
        earrings=earrings,
        bracelets=bracelets
    )

@app.route('/register', methods=['GET', 'POST'])
def register():
    error = None
    if request.method == 'POST':
        name = request.form['name']
        address = request.form['address']
        email = request.form['email']
        phone = request.form['phone']
        password = request.form['password']

        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            error = "Email already registered"
        else:
            hashed_password = generate_password_hash(password)
            new_user = User(
                name=name,
                address=address,
                email=email,
                phone=phone,
                password=hashed_password
            )
            db.session.add(new_user)
            db.session.commit()
            return redirect(url_for('user_login'))
    return render_template('register.html', error=error)

@app.route('/profile', methods=['GET', 'POST'])
def profile():
    if 'user_id' not in session:
        flash('Please log in first.', 'warning')
        return redirect(url_for('user_login'))

    user = User.query.get(session['user_id'])
    if request.method == 'POST':
        # Update user info
        user.name = request.form['name']
        user.address = request.form['address']
        user.email = request.form['email']
        user.phone = request.form['phone']
        db.session.commit()
        flash('Profile updated successfully', 'success')

    return render_template('profile.html', user=user)
@app.route('/checkout', methods=['GET', 'POST'])
def checkout():
    if 'user_id' not in session:
        flash('Please log in first.', 'warning')
        return redirect(url_for('user_login'))

    user_id = session['user_id']
    cart_items = CartItem.query.filter_by(user_id=user_id).all()

    if not cart_items:
        flash('Your cart is empty.', 'info')
        return redirect(url_for('user_home'))

    total_price = sum(item.product.price * item.quantity for item in cart_items)

    if request.method == 'POST':
        # Here you can handle order placement logic
        flash('Order placed successfully!', 'success')
        # Clear cart after checkout
        for item in cart_items:
            db.session.delete(item)
        db.session.commit()
        return redirect(url_for('user_home'))

    return render_template('checkout.html', cart_items=cart_items, total_price=total_price)



@app.route('/logout')
def user_logout():
    session.clear()
    return redirect(url_for('index'))

# -----------------------
# Admin Routes
# -----------------------
ADMIN_USERNAME = 'admin'
ADMIN_PASSWORD = 'admin123'  # hardcoded admin

@app.route('/login/admin', methods=['GET', 'POST'])
def admin_login():
    error = None
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        if username == "admin" and password == "admin123":
            session['admin_logged_in'] = True
            return redirect(url_for('admin_dashboard'))
        else:
            error = "Incorrect username or password"
    return render_template('admin_login.html', error=error)

@app.route('/admin/dashboard')
def admin_dashboard():
    if 'admin_logged_in' not in session:
        return redirect(url_for('admin_login'))
    
    products = Product.query.all()
    users = User.query.all()
    return render_template('admin_dashboard.html', products=products, users=users, orders=[])

@app.route('/admin/add_product', methods=['GET', 'POST'])
def add_product():
    if 'admin_logged_in' not in session:
        return redirect(url_for('admin_login'))

    if request.method == 'POST':
        name = request.form['name']
        description = request.form['description']
        designer = request.form['designer']
        category = request.form['category']
        price = request.form['price']
        image_url = request.form['image_url']
        stock = int(request.form['stock'])

        new_product = Product(
            name=name,
            description=description,
            designer=designer,
            category=category,
            price=price,
            image_url=image_url,
            stock=stock   
        )

        db.session.add(new_product)
        db.session.commit()
        flash("Product added successfully", "success")
        return redirect(url_for('admin_dashboard'))

    return render_template('add_product.html')

@app.route('/admin/delete_product/<int:product_id>', methods=['POST', 'GET'])
def delete_product(product_id):
    if 'admin_logged_in' not in session:
        return redirect(url_for('admin_login'))

    product = Product.query.get_or_404(product_id)
    db.session.delete(product)
    db.session.commit()
    flash("Product deleted successfully", "success")
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/logout')
def admin_logout():
    session.pop('admin_logged_in', None)
    flash("Admin logged out", "info")
    return redirect(url_for('login_select'))

# -----------------------
# Cart Routes
# -----------------------
@app.route('/cart', methods=['GET', 'POST'])
def cart():
    if 'user_id' not in session:
        flash('Please log in first.', 'warning')
        return redirect(url_for('user_login'))

    user_id = session['user_id']

    # Handle updates
    if request.method == 'POST':
        if 'update_id' in request.form:
            item_id = int(request.form['update_id'])
            quantity = int(request.form.get(f'quantity_{item_id}', 1))
            cart_item = CartItem.query.get(item_id)
            if cart_item and quantity > 0:
                cart_item.quantity = min(quantity, cart_item.product.stock)
                db.session.commit()
                flash('Quantity updated successfully', 'success')

        if 'remove_id' in request.form:
            item_id = int(request.form['remove_id'])
            cart_item = CartItem.query.get(item_id)
            if cart_item:
                db.session.delete(cart_item)
                db.session.commit()
                flash('Item removed from cart', 'success')

    cart_items = CartItem.query.filter_by(user_id=user_id).all()
    total_price = sum(item.product.price * item.quantity for item in cart_items)
    return render_template('cart.html', cart_items=cart_items, total_price=total_price)



@app.route('/add_to_cart/<int:product_id>', methods=['POST'])
def add_to_cart(product_id):
    if 'user_id' not in session:
        return jsonify({"success": False, "message": "Please log in first."})

    data = request.get_json()
    quantity = data.get('quantity', 1)
    user = User.query.get(session['user_id'])
    product = Product.query.get_or_404(product_id)

    # Check if item already in cart
    cart_item = CartItem.query.filter_by(user_id=user.id, product_id=product.id).first()
    if cart_item:
        if cart_item.quantity + quantity <= product.stock:
            cart_item.quantity += quantity
            db.session.commit()
            return jsonify({"success": True})
        else:
            return jsonify({"success": False, "message": "Not enough stock"})
    else:
        if quantity <= product.stock:
            cart_item = CartItem(
                user_id=user.id,
                user_name=user.name,
                user_email=user.email,
                user_address=user.address,
                product_id=product.id,
                quantity=quantity
            )
            db.session.add(cart_item)
            db.session.commit()
            return jsonify({"success": True})
        else:
            return jsonify({"success": False, "message": "Not enough stock"})
# -----------------------
#   ABOUT US
# -----------------------
@app.route('/about')
def about_us():
    return render_template('about_us.html')

# -----------------------
# Run App
# -----------------------
if __name__ == '__main__':
    with app.app_context():
        db.create_all()  # create tables within app context
    app.run(debug=True)
