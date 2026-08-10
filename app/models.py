import os
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required
from werkzeug.security import generate_password_hash, check_password_hash
current_dir = os.path.abspath(os.path.dirname(__file__))
app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = "sqlite:///" + os.path.join(current_dir, "library.sqlite3") 
db = SQLAlchemy()
db.init_app(app)
app.app_context().push()

# Define your models\
class Author(db.Model):
    userid = db.Column(db.Text, primary_key=True)
    bookid = db.Column(db.Integer, primary_key=True)

class Admin(db.Model):
    username = db.Column(db.Text,primary_key=True)
    password = db.Column(db.Text,nullable=False)

class Book(db.Model):
    bookid = db.Column(db.Integer, primary_key=True, unique=True, autoincrement=True)
    bookname = db.Column(db.Text, nullable=False)
    category = db.Column(db.Text, nullable=False)
    author = db.Column(db.Text, nullable=False)
    userid = db.Column(db.Text, nullable=False)
    bookadd = db.Column(db.Text, nullable=False, unique=True)
    book_description = db.Column(db.Text, nullable=False)
    format = db.Column(db.Text, nullable=False)
    date = db.Column(db.Text,nullable=False)

class Category(db.Model):
    category = db.Column(db.Text, nullable=False)
    image = db.Column(db.Text, nullable=False)
    format = db.Column(db.Text, nullable=False)
    description = db.Column(db.Text, nullable=False)
    date = db.Column(db.Text,nullable=False)
    catid = db.Column(db.Integer, primary_key=True, unique=True, autoincrement=True)

class Login(db.Model):
    username = db.Column(db.Text, primary_key=True, unique=True)
    password = db.Column(db.Text, nullable=False)
    address = db.Column(db.Text, nullable=False)
    contact = db.Column(db.Integer, nullable=False)
    district = db.Column(db.Text, nullable=False)
    state = db.Column(db.Integer, nullable=False)
    pincode = db.Column(db.Integer, nullable=False)
    admin = db.Column(db.Integer)
    first_name = db.Column(db.Text, nullable=False)
    last_name = db.Column(db.Text, nullable=False)

class Request(db.Model):
    userid = db.Column(db.Integer, primary_key=True)
    bookid = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.Text, nullable=False)
    access = db.Column(db.Integer)

class Sales(db.Model):
    bookid = db.Column(db.Text,nullable=False )
    userid = db.Column(db.Text, nullable=False)
    price = db.Column(db.Integer, nullable=False)
    fromdate = db.Column(db.Text, nullable=False)
    todate = db.Column(db.Text, nullable=False)
    mode_of_payment = db.Column(db.Text, nullable=False)
    id = db.Column(db.Integer,primary_key=True)

class catrate(db.Model):
    catid = db.Column(db.Integer, primary_key=True, autoincrement=True)
    username = db.Column(db.String, nullable=False)
    category = db.Column(db.String, nullable=False)
    rating = db.Column(db.Integer, nullable=False)

class bookrate(db.Model):
    raid = db.Column(db.Integer, primary_key=True, autoincrement=True)
    bookid = db.Column(db.Integer,nullable=False)
    username = db.Column(db.Text, nullable=False)
    rating = db.Column(db.Integer, nullable=False)

class Feedback(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.Text, nullable=False)
    bookid = db.Column(db.Integer, nullable=False)
    feedback = db.Column(db.Integer, nullable=False)



sort_by = None

def numcat(category_name):
    num_books = Book.query.filter_by(category=category_name).count()
    return num_books if num_books is not None else 0

# Logic to query data based on sorting option
if sort_by == 'name':
    categories = Category.query.order_by(Category.category).all()
    category_counts = [(category.category, numcat(category.category),category.description,category.image + category.format) for category in categories]
elif sort_by == 'date':
    categories = Category.query.order_by(Category.date).all()
    category_counts = [(category.category, numcat(category.category),category.description,category.image + category.format) for category in categories]
elif sort_by == 'rating':
    categories = Category.query.join(catrate, Category.category == catrate.category).order_by(catrate.rating.desc()).all()
    category_counts = [(category.category, numcat(category.category),category.description,category.image + category.format) for category in categories]
else:
    categories = Category.query.all()
    category_counts = [(category.category, numcat(category.category),category.description,category.image + category.format) for category in categories]

print(category_counts)
    