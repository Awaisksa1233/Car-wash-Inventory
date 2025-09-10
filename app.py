import os
from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///inventory.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
migrate = Migrate(app, db)

class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    quantity = db.Column(db.Integer, nullable=False)

class Consumption(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'), nullable=False)
    product = db.relationship('Product', backref=db.backref('consumptions', lazy=True))
    quantity = db.Column(db.Integer, nullable=False)
    taken_by = db.Column(db.String(100), nullable=False)
    timestamp = db.Column(db.DateTime, server_default=db.func.now())

@app.route('/')
def index():
    products = Product.query.all()
    return render_template('index.html', products=products)

@app.route('/add_product', methods=['POST'])
def add_product():
    name = request.form.get('name')
    quantity = request.form.get('quantity')
    if name and quantity:
        product = Product.query.filter_by(name=name).first()
        if product:
            product.quantity += int(quantity)
        else:
            product = Product(name=name, quantity=int(quantity))
            db.session.add(product)
        db.session.commit()
    return redirect(url_for('index'))

@app.route('/add_consumption', methods=['POST'])
def add_consumption():
    product_id = request.form.get('product_id')
    quantity = request.form.get('quantity')
    taken_by = request.form.get('taken_by')
    if product_id and quantity and taken_by:
        product = Product.query.get(product_id)
        if product and product.quantity >= int(quantity):
            consumption = Consumption(product_id=product_id, quantity=int(quantity), taken_by=taken_by)
            product.quantity -= int(quantity)
            db.session.add(consumption)
            db.session.commit()
    return redirect(url_for('index'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
