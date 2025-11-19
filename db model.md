

# **# Database Models**



**class Product(db.Model):**

    **\_\_tablename\_\_ = 'products'**

    **id = db.Column(db.Integer, primary\_key=True)**

    **name = db.Column(db.String(150), nullable=False)**

    **description = db.Column(db.Text)**

    **price = db.Column(db.Numeric(10, 2))**

    **image\_url = db.Column(db.String(255))**

    **designer = db.Column(db.String(50))**

    **category = db.Column(db.String(50))**

    **stock = db.Column(db.Integer, default=0)**



**class User(db.Model):**

    **\_\_tablename\_\_ = 'users'**

    **id = db.Column(db.Integer, primary\_key=True)**

    **name = db.Column(db.String(150), nullable=False)**

    **address = db.Column(db.Text, nullable=False)**

    **email = db.Column(db.String(150), unique=True, nullable=False)**

    **phone = db.Column(db.String(20))**

    **password = db.Column(db.String(255), nullable=False)**



**class CartItem(db.Model):**

    **\_\_tablename\_\_ = 'cart\_items'**

    **id = db.Column(db.Integer, primary\_key=True)**

    

    **# User info**

    **user\_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)**

    **user\_name = db.Column(db.String(100), nullable=False)**

    **user\_email = db.Column(db.String(120), nullable=False)**

    **user\_address = db.Column(db.String(255), nullable=True)**



    **# Product info**

    **product\_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)**

    **quantity = db.Column(db.Integer, default=1, nullable=False)**

    

    **added\_on = db.Column(db.DateTime, default=db.func.current\_timestamp())**



    **# Relationships**

    **user = db.relationship('User', backref='cart\_items')**

    **product = db.relationship('Product')**

