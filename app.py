from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = 'secret123'

# =========================
# DATABASE CONNECTION
# =========================

def connect_db():
    conn = sqlite3.connect('library.db')
    conn.row_factory = sqlite3.Row
    return conn

# =========================
# CREATE TABLES
# =========================

def create_tables():
    conn = connect_db()

    conn.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    ''')

    conn.execute('''
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            category TEXT NOT NULL,
            quantity INTEGER NOT NULL
        )
    ''')

    conn.commit()
    conn.close()

create_tables()

# =========================
# LOGIN
# =========================

@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        conn = connect_db()

        user = conn.execute(
            'SELECT * FROM users WHERE username=? AND password=?',
            (username, password)
        ).fetchone()

        conn.close()

        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            return redirect('/')
        else:
            return 'Invalid Username or Password'

    return render_template('login.html')

# =========================
# DASHBOARD
# =========================

@app.route('/dashboard')
def dashboard():

    if 'user_id' not in session:
        return redirect('/login')

    conn = connect_db()

    total_books = conn.execute(
        'SELECT COUNT(*) FROM books'
    ).fetchone()[0]

    total_quantity = conn.execute(
        'SELECT SUM(quantity) FROM books'
    ).fetchone()[0]

    conn.close()

    return render_template(
        'dashboard.html',
        total_books=total_books,
        total_quantity=total_quantity
    )

# =========================
# PROFILE
# =========================

@app.route('/profile')
def profile():

    if 'user_id' not in session:
        return redirect('/login')

    conn = connect_db()

    user = conn.execute(
        'SELECT * FROM users WHERE id=?',
        (session['user_id'],)
    ).fetchone()

    conn.close()

    return render_template('profile.html', user=user)

# =========================
# SIGNUP
# =========================

@app.route('/signup', methods=['GET', 'POST'])
def signup():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        conn = connect_db()

        try:
            conn.execute(
                'INSERT INTO users (username, password) VALUES (?, ?)',
                (username, password)
            )

            conn.commit()
            conn.close()

            return redirect('/login')

        except:
            return 'Username already exists'

    return render_template('signup.html')

# =========================
# LOGOUT
# =========================

@app.route('/logout')
def logout():

    session.clear()
    return redirect('/login')

# =========================
# HOME PAGE
# =========================

@app.route('/')
def index():

    if 'user_id' not in session:
        return redirect('/login')

    conn = connect_db()

    books = conn.execute(
        'SELECT * FROM books'
    ).fetchall()

    conn.close()

    return render_template('index.html', books=books)

# =========================
# ADD BOOK
# =========================

@app.route('/add', methods=['GET', 'POST'])
def add_book():

    if 'user_id' not in session:
        return redirect('/login')

    if request.method == 'POST':

        title = request.form['title']
        author = request.form['author']
        category = request.form['category']
        quantity = request.form['quantity']

        conn = connect_db()

        conn.execute(
            '''
            INSERT INTO books
            (title, author, category, quantity)
            VALUES (?, ?, ?, ?)
            ''',
            (title, author, category, quantity)
        )

        conn.commit()
        conn.close()

        return redirect('/')

    return render_template('add_book.html')

# =========================
# EDIT BOOK
# =========================

@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit_book(id):

    if 'user_id' not in session:
        return redirect('/login')

    conn = connect_db()

    book = conn.execute(
        'SELECT * FROM books WHERE id = ?',
        (id,)
    ).fetchone()

    if request.method == 'POST':

        title = request.form['title']
        author = request.form['author']
        category = request.form['category']
        quantity = request.form['quantity']

        conn.execute(
            '''
            UPDATE books
            SET title=?,
                author=?,
                category=?,
                quantity=?
            WHERE id=?
            ''',
            (title, author, category, quantity, id)
        )

        conn.commit()
        conn.close()

        return redirect('/')

    conn.close()

    return render_template('edit_book.html', book=book)

# =========================
# DELETE BOOK
# =========================

@app.route('/delete/<int:id>')
def delete_book(id):

    if 'user_id' not in session:
        return redirect('/login')

    conn = connect_db()

    conn.execute(
        'DELETE FROM books WHERE id = ?',
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect('/')

# =========================
# RUN APP
# =========================

if __name__ == '__main__':
    app.run(debug=True)