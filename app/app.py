import os
from flask import Flask, render_template, request, redirect, url_for, flash,jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timedelta
from sqlalchemy import func
from werkzeug.utils import secure_filename
from time import sleep
from flask import redirect, abort
from sqlalchemy.orm import relationship
from flask import flash
import textwrap
import google.generativeai as genai
from IPython.display import Markdown



app = Flask(__name__)

current_dir = os.path.abspath(os.path.dirname(__file__))
app = Flask(__name__)
app.config['SECRET_KEY'] = 'your_secret_key_here'
app.config['SQLALCHEMY_DATABASE_URI'] = "sqlite:///" + os.path.join(current_dir, "library.sqlite3") 
db = SQLAlchemy()
db.init_app(app)
app.app_context().push()
genai.configure(api_key='AIzaSyCB7RUXm38wqFA5t-FKyJsmmBTpul99XEI')
# Define your models\

class Author(db.Model):
    bookid = db.Column(db.Integer, primary_key=True, autoincrement=True)
    username = db.Column(db.String, nullable=False, unique=True)
    description = db.Column(db.String, nullable=False)
    name = db.Column(db.String, nullable=False)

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

@app.route('/')
def index():
    current_date = datetime.now()

    # Update requests where current date is less than request.date
    requests_to_update = Request.query.filter(Request.date > current_date).all()

    # Set request.access to 0 for the filtered requests
    for request in requests_to_update:
        request.access = 0

    # Commit the changes to the database
    db.session.commit()
    return render_template('login.html')

@app.route('/admin', methods=['GET', 'POST'])
def admin():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = Admin.query.filter_by(username=username).first()
        if user and user.password == password:  # Replace this with your actual admin authentication logic
            flash('Admin login successful!', 'success')  # Pass the flash message as a tuple
            sleep(2)  # Add a delay of 2 seconds
            return redirect(url_for('admin_dashboard'))
        else:
            flash('Invalid username or password. Please try again.', 'danger')  # Pass the flash message as a tuple
    return render_template('admin.html')

@app.route('/admin_dashboard')
def admin_dashboard():
    # Add logic for displaying the admin dashboard
    return render_template('admin_dashboard.html',template='template.html')

@app.route('/adminfunc/<template>')
def adminfunc(template):
    # Add logic for displaying the admin dashboard
    categories = Category.query.all()
    books = Book.query.all()
    # Perform left join between Request and Book tables
    requests = db.session.query(Request, Book).outerjoin(Book, Request.bookid == Book.bookid).all()
    return render_template('admin_dashboard.html', template=template,categories=categories,requests=requests,books=books)

@app.route('/handle_request/<userid>/<bookid>',methods=['GET', 'POST'])
def handle_request(userid, bookid):
    # Get the request from the database
    requests = Request.query.filter_by(userid=userid, bookid=bookid).first()

    # Determine which button was clicked (Accept or Reject)
    action = request.form.get('action')
    if action == 'accept':
        flash('Access Granted','success')
        Request.query.filter_by(userid=userid, bookid=bookid).update({'access': 1})

    elif action == 'reject':
        flash('Access denied','danger')
        Request.query.filter_by(userid=userid, bookid=bookid).update({'access':0 })


    db.session.commit()
    requestss = db.session.query(Request, Book).outerjoin(Book, Request.bookid == Book.bookid).all()
    return redirect(url_for('adminfunc', template='issueebooks.html'))  # Redirect to the appropriate route after processing

@app.route('/login', methods=['GET', 'POST'])
def login():
    username = request.form.get('username')
    password = request.form.get('password')
    user = Login.query.filter_by(username=username, password=password).first()
    global userrun 
    userrun = username
    if user:
        return 'success'  # Sending 'success' response to indicate successful login
    else:
        return 'error'  # Sending 'error' response to indicate failed login

@app.route('/logout')
def logout():
    userrun = None
    return redirect(url_for('index'))

@app.route('/adminlog', methods=['GET', 'POST'])
def adminlog():
    return render_template('admin.html')

@app.route('/home')
def home():
    sort_by = request.args.get('sort')
    print("test1")
    # Logic to query data based on sorting option
    def numcat(category_name):
        num_books = Book.query.filter_by(category=category_name).count()
        return num_books if num_books is not None else 0
    def rating(category):
    # Query ratings by category and calculate mean
        mean_rating = db.session.query(func.avg(catrate.rating)).filter_by(category=category).scalar()

        # If no ratings found, return zeroh
        if mean_rating is None:
            mean_rating = 0
        
        return mean_rating

    # Logic to query data based on sorting option
    if sort_by == 'name':
        categories = Category.query.order_by(Category.category).all()
        category_counts = [(category.category, numcat(category.category),category.description,category.image + category.format,rating(category.category)) for category in categories]
    elif sort_by == 'date':
        categories = Category.query.order_by(Category.date).all()
        category_counts = [(category.category, numcat(category.category),category.description,category.image + category.format,rating(category.category)) for category in categories]
    elif sort_by == 'rating':
        categories = Category.query.join(catrate, Category.category == catrate.category).order_by(catrate.rating.desc()).all()
        category_counts = [(category.category, numcat(category.category),category.description,category.image + category.format,rating(category.category)) for category in categories]
    else:
        categories = Category.query.all()
        category_counts = [(category.category, numcat(category.category),category.description,category.image + category.format,rating(category.category)) for category in categories]

    return render_template('home.html', categories=categories, category_counts=category_counts)

@app.route('/rate_category/<category>', methods=['POST'])
def rate_category(category):
    if request.method == 'POST':
        rating = int(request.form['rating'])
        existing_rating = catrate.query.filter_by(username=userrun, category=category).first()
        if existing_rating:
            # Update the existing rating
            existing_rating.rating = rating
            db.session.commit()
            flash('Rating updated successfully!', 'success')  # Flash a success message
        else:
            # Store the new rating in the database
            new_rating = catrate(username=userrun, category=category, rating=rating)
            db.session.add(new_rating)
            db.session.commit()
            flash('Rating submitted successfully!', 'success')  # Flash a success message
        return redirect(url_for('home'))  # Redirect to the home page or wherever appropriate
    else:
        return redirect(url_for('home'))  # Redirect to the home page if the request method is not POST

@app.route('/author')
def author():
    # Fetch books sorted by author name
    author = Author.query.all()
    # Render the author.html template and pass the sorted list of books
    return render_template('author.html', authors=author)

@app.route('/viewbooks/<userid>')
def viewbooks(userid):
    # Query the database to retrieve all books associated with the given userid
    books = Book.query.filter_by(userid=userid).all()
    return render_template('viewbooks.html',books=books)
    
@app.route('/category/<category>')
def category_books(category):
    sort_by = request.args.get('sort')  # Get the sorting parameter from the URL query string
    requestss = Request.query.filter_by(userid=userrun).all()
    
    if sort_by == 'time':
        # Sort books by time
        books = Book.query.filter_by(category=category).order_by(Book.date.desc()).all()
    elif sort_by == 'name':
        books = Book.query.filter_by(category=category).order_by(Book.bookname).all()
    elif sort_by == 'rating':
        # Query books with average rating for the category
        books = db.session.query(Book, func.avg(catrate.rating).label('avg_rating')).\
                join(catrate, Book.category == catrate.category).\
                filter(Book.category == category).group_by(Book.bookid).\
                order_by('avg_rating DESC').all()
    else:
        # Default sorting: alphabetical order
        books = Book.query.filter_by(category=category).order_by(Book.bookname).all()
    categories = Category.query.order_by(Category.category).all()
    return render_template('book.html', books=books, category=category, requestss=requestss,categories=categories)

@app.route('/rate_book/<int:book_id>', methods=['POST'])
def rate_book(book_id):
    book = Book.query.filter_by(bookid=book_id).first()
    category = book.category
    if request.method == 'POST':
        rating = int(request.form['rating'])
        # Store the rating in the database
        new_rating = bookrate(bookid=book_id, username=userrun, rating=rating)
        db.session.add(new_rating)
        db.session.commit()
        flash('Rating submitted successfully!', 'success')  # Flash a success message
        return redirect(url_for('category_books',category=category))  # Redirect to the home page or wherever appropriate
    else:
        return redirect(url_for('category_books',category=category))  # Redirect to the home page if the request method is not POST

@app.route('/request_book/<int:book_id>', methods=['GET', 'POST'])
def request_book(book_id):
    # Assuming `userrun` is a global variable representing the current user
    
    requested_books = Request.query.filter_by(userid=userrun).count()
    print(requested_books)
    if requested_books >= 5:
        book = Book.query.filter_by(bookid=book_id).first()
        category = book.category
        flash('You have reached the maximum limit for requesting e-books.', 'error')
        return redirect(url_for('category_books',category=category))  # Redirect to the category books page
    else:
        # Check if a request already exists for the same user and book
        existing_request = Request.query.filter_by(userid=userrun, bookid=book_id).first()
        if existing_request:
            flash('You have already requested access to this book.', 'warning')
        else:
            # Commit request to the database
            new_request = Request(userid=userrun, bookid=book_id, date=datetime.now().strftime("%Y-%m-%d"), access=0)
            db.session.add(new_request)
            db.session.commit()
            flash('Book access requested successfully.', 'success')
        print("command2")
    return redirect(url_for('home'))

@app.route('/mybook')
def mybook():
    # Your logic to render the 'mybook.html' template goes here
    return render_template('mybook.html')

@app.route('/returnbook/<int:book_id>', methods=['GET', 'POST'])
def returnbook(book_id):
    book = Book.query.filter_by(bookid=book_id).first()
    category = book.category
    request_obj = Request.query.filter_by(bookid=book_id, userid=userrun).first()
    if request_obj:
        request_obj.access = 0
        db.session.commit()
        flash('Book returned successfully.', 'success')
    else:
        flash('Book not found.', 'error')
    return redirect(url_for('category_books',category=category))

@app.route('/read/<string:bookadd>', methods=['GET', 'POST'])
def read(bookadd):
    return render_template('read.html', bookadd=bookadd)

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        # Get form data
        first_name = request.form['firstName']
        last_name = request.form['lastName']
        username = request.form['username']
        password = request.form['password']
        confirm_password = request.form['confirmPassword']
        address = request.form['address']
        district = request.form['district']
        state = request.form['state']
        pincode = request.form['pincode']
        contact = request.form['contact']
        
        # Check if passwords match
        if password != confirm_password:
            flash('Passwords do not match!', 'danger')
            return redirect(url_for('signup'))
        
        # Check if username already exists
        existing_user = Login.query.filter_by(username=username).first()
        if existing_user:
            flash('Username already exists!', 'danger')
            return redirect(url_for('signup'))
        
        # Hash the password

        # Create a new user instance
        new_user = Login(
            first_name=first_name,
            last_name=last_name,
            username=username,
            password=password,
            address=address,
            district=district,
            state=state,
            pincode=pincode,
            contact=contact,
            admin=0  # Assuming new users are not admins
        )
        
        # Add user to the database
        db.session.add(new_user)
        db.session.commit()
        
        flash('Account created successfully. You can now login.', 'success')
        time.sleep(2)
        return redirect(url_for('index'))
    
    return render_template('signup.html')
# Route for adding a book
@app.route('/add_book', methods=['POST'])
def add_book():
    if request.method == 'POST':
        # Get form data
        bookname = request.form['bookName']
        category = request.form['categories']
        author = request.form['authorName']
        userid = request.form['username']
        book_description = request.form['book_description']
        
        # Get image and PDF file
        image = request.files['frontPageImage']
        pdf_file = request.files['pdfFile']
        
        # Extract image format and save to format field
        image_format = image.filename.split('.')[-1]
        
        # Save image to static/images folder
        image_filename = secure_filename(image.filename)
        image_path = os.path.join(app.root_path, 'static', 'images', image_filename)
        image.save(image_path)
        
        # Rename PDF file to match image name and save to static folder
        pdf_filename = secure_filename(image.filename.replace(os.path.splitext(image_filename)[1], '.pdf'))
        pdf_path = os.path.join(app.root_path, 'static', pdf_filename)
        pdf_file.save(pdf_path)
        
        # Modify image filename to include format
        image_filename_with_format = os.path.splitext(image_filename)[0]
        
        # Save current date and time
        date = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        image_format = '.'+image_format
        # Save book data to the database
        new_book = Book(bookname=bookname, category=category, author=author, userid=userid, 
                        bookadd=image_filename_with_format, book_description=book_description, 
                        format=image_format, date=date)
        db.session.add(new_book)
        db.session.commit()
        flash('Book added successfully', 'success')
        categories = Category.query.all()
        return render_template(url_for('adminfunc', template='addbook.html', categories=categories))


@app.route('/add_author', methods=['POST'])
def add_author():
    userid = request.form['username']
    # Check if the username already exists
    existing_author = Author.query.filter_by(username=userid).first()
    if existing_author:
        return jsonify({'error': 'Username already exists'}), 400
    else:
        author = request.form['authorName']
        author_description = request.form['author_description']
        new_author = Author(username=userid, name=author, description=author_description)
        db.session.add(new_author)
        db.session.commit()
        flash('Author added successfully', 'success')
        return redirect(url_for('adminfunc', template='addauthor.html'))

@app.route('/add_category', methods=['POST'])
def add_category():
    if request.method == 'POST':
        # Get form data
        category_name = request.form['category']
        description = request.form['description']
        image = request.files['image']
        
        # Extract image format
        image_format = image.filename.split('.')[-1]
        
        # Rename image file to match category name and format
        image_filename = secure_filename(category_name + '.' + image_format)
        
        # Save image to static/images folder
        image_path = os.path.join(app.root_path, 'static', 'images', image_filename)
        image.save(image_path)
        
        
        # Save current date and time
        date = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        filename = image.filename.split('.')[-1]
        filename = '.'+filename
        # Save category data to the database
        new_category = Category(category=category_name, image=category_name, 
                                format=filename, 
                                description=description, date=date)
        db.session.add(new_category)
        db.session.commit()
        flash('Category added successfully')
        return (url_for('adminfunc', template='addcategory.html'))

@app.route('/feedback/<int:book_id>', methods=['GET', 'POST'])
def feedback(book_id):
    if request.method == 'POST':
        # If it's a POST request, get the book details
        book = Book.query.get(book_id)
        if not book:
            return "Book not found", 404

        # Retrieve form data
        username = userrun
        feedback_text = request.form['feedback']

        # Check if the user has already provided feedback for this book
        existing_feedback = Feedback.query.filter_by(username=username, bookid=book_id).first()
        if existing_feedback:
            # Update existing feedback
            existing_feedback.feedback = feedback_text
            flash('Feedback updated successfully!', 'success')
        else:
            # Add new feedback
            new_feedback = Feedback(username=username, bookid=book_id, feedback=feedback_text)
            db.session.add(new_feedback)
            flash('Feedback submitted successfully!', 'success')

        db.session.commit()  # Commit changes to the database

        return redirect(url_for('feedback', book_id=book_id))

    else:
        # If it's a GET request, render the feedback form
        book = Book.query.get(book_id)
        if not book:
            return "Book not found", 404

        feedbacks = Feedback.query.filter_by(bookid=book_id).all()
        return render_template('feedback.html', book=book, feedbacks=feedbacks)

@app.route('/buy_or_rent/<int:book_id>', methods=['GET', 'POST'])
def buy_or_rent(book_id):
    book = Book.query.filter_by(bookid=book_id).first()
    category = book.category
    # Assuming `userrun` is a global variable representing the current user
    
    requested_books = Request.query.filter_by(userid=userrun).count()
    print(requested_books)
    if requested_books >= 5:
        book = Book.query.filter_by(bookid=book_id).first()
        category = book.category
        flash('You have reached the maximum limit for requesting e-books.', 'error')
        return redirect(url_for('category_books',category=category))  # Redirect to the category books page
    else:
        # Check if a request already exists for the same user and book
        existing_request = Request.query.filter_by(userid=userrun, bookid=book_id).first()
        if existing_request:
            flash('You have already requested access to this book.', 'warning')
        else:
            # Commit request to the database
            new_request = Request(userid=userrun, bookid=book_id, date=datetime.now().strftime("%Y-%m-%d"), access=0)
            db.session.add(new_request)
            db.session.commit()
            flash('Book access requested successfully.', 'success')
        print("command2")
    requestss = Request.query.filter_by(bookid=book_id).first()

    books = Book.query.filter_by(category=category).order_by(Book.date.desc()).all()
    if request.method == 'POST':
        payment_method = request.form['paymentMethod']
        # Handle payment logic here (not implemented in this example)
        

        # Set the parameters for the purchase or rent
        userid = userrun  # You may replace this with the actual user ID
        
        # Calculate the from date and to date based on the selected duration
        duration = request.form.get('duration')
        if duration == '7_days':
            from_date = datetime.now().strftime('%Y-%m-%d')
            to_date = (datetime.now() + timedelta(days=7)).strftime('%Y-%m-%d')
            requestss.date = (datetime.now() + timedelta(days=7)).strftime('%Y-%m-%d')
            requestss.access = 1
            price =  100
        elif duration == '1_month':
            from_date = datetime.now().strftime('%Y-%m-%d')
            to_date = (datetime.now() + timedelta(days=30)).strftime('%Y-%m-%d')
            requestss.date = (datetime.now() + timedelta(days=30)).strftime('%Y-%m-%d')
            requestss.access = 1
            price =  150
        elif duration == '6_months':
            from_date = datetime.now().strftime('%Y-%m-%d')
            to_date = (datetime.now() + timedelta(days=180)).strftime('%Y-%m-%d')
            requestss.date = (datetime.now() + timedelta(days=180)).strftime('%Y-%m-%d')
            requestss.access = 1
            price =  200
        else:  # Unlimited
            from_date = datetime.now().strftime('%Y-%m-%d')
            to_date = (datetime.now() + timedelta(days=36500)).strftime('%Y-%m-%d')
            requestss.date = (datetime.now() + timedelta(days=36500)).strftime('%Y-%m-%d')
            requestss.access = 1
            price = 500

        # Create a new sales record

        new_sale = Sales(bookid=book_id, userid=userid, price=price, fromdate=from_date, todate=to_date, mode_of_payment=payment_method)
        db.session.add(new_sale)
        db.session.commit()

        # Update the access status in the requests table
        request_record = Request.query.filter_by(userid=userid, bookid=book_id).first()
        if request_record:
            request_record.access = True
            db.session.commit()
            flash('Payment successful! Book access granted.', 'success')
        else:
             # Commit request to the database
            new_request = Request(userid=userrun, bookid=book_id, date=datetime.now().strftime("%Y-%m-%d"), access=0)
            db.session.add(new_request)
            db.session.commit()
            flash('Payment successful! Book access granted.', 'success')
        return redirect(url_for('category_books', category=category))
    
    return render_template('payment.html')

@app.route('/payment/<int:book_id>', methods=['GET', 'POST'])
def payment(book_id):
    book = Book.query.filter_by(bookid=book_id).first()
    return render_template('payment.html', book=book)

@app.route('/delete_category/<string:category_name>', methods=['POST'])
def delete_category(category_name):
    # Delete all books related to the category
    books = Book.query.filter_by(category=category_name).all()
    for book in books:
        # Delete book's image
        os.remove(os.path.join(app.root_path, 'static', 'images', book.bookadd+book.format))
        os.remove(os.path.join(app.root_path, 'static',  book.bookadd+'.pdf'))
        # Delete book from the database
        db.session.delete(book)

    # Delete category's image
    category = Category.query.filter_by(category=category_name).first()
    os.remove(os.path.join(app.root_path, 'static', 'images', category.image+category.format))
    
    # Delete category from the database
    db.session.delete(category)
    db.session.commit()
    flash('Category and related books deleted successfully')
    return (url_for('adminfunc', template='sectionmanagment.html'))

@app.route('/book/<int:id>')
def get_book(id):
    book = Book.query.get_or_404(id)
    return jsonify({'id': book.bookid, 'title': book.bookname, 'author': book.author})

@app.route('/delete_book/<int:id>')
def delete_book(id):
    book = Book.query.get_or_404(id)
    image_path = os.path.join(app.root_path, 'static', 'images', book.bookadd+book.format)
    pdf_path = os.path.join(app.root_path, 'static',book.bookadd+'.pdf')

    # Check if the image file exists and delete it
    if os.path.exists(image_path):
        os.remove(image_path)
    else:
        flash(f"Image file '{image_path}' not found.")
        print(f"Image file '{image_path}' not found.")

    # Check if the PDF file exists and delete it
    if os.path.exists(pdf_path):
        os.remove(pdf_path)
    else:
        flash(f"PDF file '{pdf_path}' not found.")
        print(f"PDF file '{pdf_path}' not found.")

    # Delete the book from the database
    db.session.delete(book)
    db.session.commit()
    requests_with_empty_userid = Request.query.filter(Request.userid == '').all()
    for request in requests_with_empty_userid:
        db.session.delete(request)

    # Commit the changes to the database
    db.session.commit()

    return redirect(url_for('index'))

@app.route('/edit_book/<int:bookid>', methods=['GET', 'POST'])
def edit_book(bookid):
    # Assuming you have a route named 'editbook' for editing books
    book = Book.query.filter_by(bookid=bookid).first()
    category_obj = Category.query.all()
    print(category_obj)
    return render_template('admin_dashboard.html',template='editbook.html',book=book,categories=category_obj)

@app.route('/edit_category/<string:category>', methods=['GET', 'POST'])
def edit_category(category):
    # Assuming you have a route named 'editbook' for editing books
    category_obj = Category.query.filter_by(category=category).first()
    return render_template('admin_dashboard.html',template='editcat.html', category_obj=category_obj)

@app.route('/search_results', methods=['GET'])
def search_results():
    query = request.args.get('query')  # Get the search query from the URL query string
    search_by = request.args.get('search_by')  # Get the search category (author or book name)
    
    # Query the database based on the search category
    if search_by == 'author':
        # Search by author
        books = Book.query.filter(Book.author.ilike(f'%{query}%')).all()
    elif search_by == 'book':
        # Search by book name
        books = Book.query.filter(Book.bookname.ilike(f'%{query}%')).all()
    else:
        # Invalid search category
        return "Invalid search category"
    
    return render_template('search.html', books=books, query=query, search_by=search_by)

@app.route('/update_book/<int:book_id>', methods=['POST','GET'])
def update_book(book_id):
    # Fetch the book object to be updated
    book = Book.query.get_or_404(book_id)

    # Update book details based on form submission
    book.bookname = request.form['bookName'] if request.form['bookName'] else book.bookname
    book.category = request.form['category'] if request.form['category'] else book.category
    book.author = request.form['author'] if request.form['author'] else book.author
    book.userid = request.form['userid'] if request.form['userid'] else book.userid
    book.book_description = request.form['book_description'] if request.form['book_description'] else book.book_description
    if 'pdf' in request.files and request.files['pdf'].filename:
        pdf_path = os.path.join(app.root_path, 'static', f"{book.bookadd}.pdf")
        if os.path.exists(pdf_path):
            os.remove(pdf_path)
        pdf_file = request.files['pdf']
        pdf_path = os.path.join(app.root_path, 'static', f"{book.bookadd}.pdf")
        pdf_file.save(pdf_path)

    if 'image' in request.files and request.files['image'].filename:
        image_file = request.files['image']
        image_filename = secure_filename(f"{book.bookadd}.{image_file.filename.split('.')[-1]}")
        image_path = os.path.join(app.root_path, 'static', 'images', image_filename)
        if os.path.exists(image_path):
            os.remove(image_path)
        image_file.save(image_path)
        book.format = '.' + image_filename.split('.')[-1]
    
    book.date = datetime.now()

    # Commit changes to the database
    db.session.commit()
    flash("book updated succesfully")
    # Redirect to the book details page or any other desired route
    return redirect(url_for('update_book', book_id=book.bookid))

@app.route('/update_cat/<string:category>', methods=['POST','GET'])
def update_cat(category):
    # Fetch the category object to be updated
    category_obj = Category.query.filter_by(category=category).first()
    # Update category details based on form submission
    category_obj.category = request.form['category'] if request.form['category'] else category_obj.category
    if request.form['category']:
        books_to_update = Book.query.filter_by(category=category).all()
        # Update the category for each book
        for book in books_to_update:
            book.category = request.form['category']

    category_obj.description = request.form['description'] if request.form['description'] else category_obj.description
    print('I am here3')
    if 'image' in request.files and request.files['image'].filename:
        image_file = request.files['image']
        image_filename = secure_filename(f"{category_obj.image}.{image_file.filename.split('.')[-1]}")
        image_path = os.path.join(app.root_path, 'static', 'images', image_filename)
        if os.path.exists(image_path):
            os.remove(image_path)
        image_file.save(image_path)
        category_obj.format = '.' + image_filename.split('.')[-1]
    print('I am here4')
    category_obj.date = datetime.now()
    print('I am here5')
    # Commit changes to the database
    db.session.commit()
    flash("Category updated successfully")
    print('I am here6')
    # Redirect to the category details page or any other desired route
    return redirect(url_for('edit_category', category=category_obj.category))

@app.route('/delete_request/<int:book_id>', methods=['POST'])
def delete_request(book_id):
    # Query the request by bookid and delete it
    request_to_delete = Request.query.filter_by(bookid=book_id).first()
    if request_to_delete:
        db.session.delete(request_to_delete)
        db.session.commit()
        flash('Request deleted successfully', 'success')
    else:
        flash('Request with the given book id does not exist', 'warning')

    return redirect(url_for('adminfunc', template='issueebooks.html'))

@app.route('/mybooks/',methods=['POST','GET'])
def mybooks():
    print(userrun)
    requestss = Request.query.filter_by(userid=userrun).all()
    print(requestss)
    request_query = Request.query.filter(Request.userid == userrun, Request.access == 1).all()
    print(request_query)
    # Extract the book IDs from the requests
    book_ids = [request.bookid for request in request_query]
    print(book_ids)
    # Now, use the book IDs to fetch the corresponding books from the Book table
    books = Book.query.filter(Book.bookid.in_(book_ids)).all()
    print(books)
    
    return render_template('viewbooks.html',books=books,requestss=requestss)

@app.route('/askhome')
def askhome():
    return render_template('ask.html')

def remove_leading_asterisks(text):
    # Split the text into lines
    lines = text.split('\n')
    
    # Remove leading asterisks from each line
    cleaned_lines = [line.lstrip('* ').strip() for line in lines]
    
    # Join the lines back together
    cleaned_text = '\n'.join(cleaned_lines)
    
    return cleaned_text

@app.route('/ask', methods=['POST'])
def ask():
    print('test1')
    def to_markdown(text):
        text = text.replace(' ', '*')
        return Markdown(textwrap.indent(text, '> ', predicate=lambda _: True))
    prompt = request.json.get('prompt')
    print(prompt)
    model = genai.GenerativeModel('gemini-pro')
    response = model.generate_content(prompt)
    
    candidates = response.candidates
    # Check if candidates list is not empty
    if candidates:
        # Extracting text content from the parts attribute of the first candidate
        text_content = candidates[0].content.parts[0].text
        text_content = remove_leading_asterisks(text_content)
        print(text_content)
        return {'response': str(text_content)}
    else:
        return {'response': "No valid response received."}




if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
