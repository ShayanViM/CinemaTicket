"""CinemaTicket: a beginner-friendly Flask + SQLite cinema booking app."""
import os
import secrets
import sqlite3
from functools import wraps
from datetime import datetime

from flask import Flask, abort, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash
from database import connect, init_db

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'local-development-only-change-before-deployment')
app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE='Lax')


def login_required(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        if 'user_id' not in session:
            flash('برای رزرو بلیت ابتدا وارد حساب خود شوید.', 'warning')
            return redirect(url_for('login'))
        return func(*args, **kwargs)
    return wrapper


def csrf_token():
    if '_csrf_token' not in session:
        session['_csrf_token'] = secrets.token_urlsafe(32)
    return session['_csrf_token']

app.jinja_env.globals['csrf_token'] = csrf_token


def verify_csrf():
    saved = session.get('_csrf_token', '')
    sent = request.form.get('csrf_token', '')
    if not saved or not secrets.compare_digest(saved, sent):
        abort(400, description='فرم نامعتبر است؛ صفحه را دوباره باز کنید.')


@app.template_filter('latin_digits')
def latin_digits(value):
    """Display every number with ASCII digits 0-9, including Farsi/Arabic input."""
    return str(value).translate(str.maketrans('۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩', '01234567890123456789'))


@app.template_filter('money')
def money(value):
    return f'{int(value):,}'


@app.context_processor
def inject_user():
    return {'current_username': session.get('username')}


@app.route('/')
def home():
    with connect() as db:
        movies = db.execute('SELECT * FROM movies WHERE featured = 1 ORDER BY id LIMIT 6').fetchall()
    return render_template('index.html', movies=movies, featured=movies[0] if movies else None)


@app.route('/movies')
def movies():
    search = request.args.get('q', '').strip()
    with connect() as db:
        if search:
            items = db.execute('SELECT * FROM movies WHERE featured = 1 AND (title LIKE ? OR genre LIKE ? OR english_title LIKE ?) ORDER BY id',
                               (f'%{search}%', f'%{search}%', f'%{search}%')).fetchall()
        else:
            items = db.execute('SELECT * FROM movies WHERE featured = 1 ORDER BY id').fetchall()
    return render_template('movies.html', movies=items, search=search)


@app.route('/movies/<int:movie_id>')
def movie_detail(movie_id):
    with connect() as db:
        movie = db.execute('SELECT * FROM movies WHERE id = ?', (movie_id,)).fetchone()
        if movie is None:
            abort(404)
        shows = db.execute('''SELECT * FROM showtimes WHERE movie_id = ?
                              AND show_date >= ? ORDER BY show_date, show_time''',
                           (movie_id, datetime.now().date().isoformat())).fetchall()
    return render_template('movie_detail.html', movie=movie, shows=shows)


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        verify_csrf()
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm = request.form.get('confirm', '')
        if len(username) < 3 or len(username) > 40 or '@' not in email or len(email) > 120:
            flash('نام کاربری باید ۳ تا ۴۰ کاراکتر و ایمیل معتبر باشد.', 'danger')
        elif len(password) < 8:
            flash('رمز عبور باید حداقل ۸ کاراکتر باشد.', 'danger')
        elif password != confirm:
            flash('تکرار رمز عبور مطابقت ندارد.', 'danger')
        else:
            try:
                with connect() as db:
                    db.execute('INSERT INTO users(username, email, password_hash) VALUES (?, ?, ?)',
                               (username, email, generate_password_hash(password)))
                    db.commit()
                flash('ثبت‌نام موفق بود. حالا وارد حساب شوید.', 'success')
                return redirect(url_for('login'))
            except sqlite3.IntegrityError:
                flash('نام کاربری یا ایمیل قبلاً ثبت شده است.', 'danger')
    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        verify_csrf()
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        with connect() as db:
            user = db.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
        if user and check_password_hash(user['password_hash'], password):
            session.clear()
            session['user_id'] = user['id']
            session['username'] = user['username']
            flash('خوش آمدید! ورود موفق بود.', 'success')
            return redirect(url_for('home'))
        flash('نام کاربری یا رمز عبور اشتباه است.', 'danger')
    return render_template('login.html')


@app.route('/logout', methods=['POST'])
def logout():
    verify_csrf()
    session.clear()
    flash('از حساب خود خارج شدید.', 'success')
    return redirect(url_for('home'))


@app.route('/book/<int:showtime_id>', methods=['POST'])
@login_required
def book(showtime_id):
    verify_csrf()
    try:
        quantity = int(request.form.get('quantity', '0'))
    except ValueError:
        quantity = 0
    if quantity < 1 or quantity > 10:
        flash('تعداد بلیت باید بین ۱ تا ۱۰ باشد.', 'danger')
        return redirect(url_for('movies'))

    # BEGIN IMMEDIATE and a conditional UPDATE protect against overselling.
    with connect() as db:
        db.execute('BEGIN IMMEDIATE')
        show = db.execute('SELECT * FROM showtimes WHERE id = ?', (showtime_id,)).fetchone()
        if show is None:
            db.rollback()
            abort(404)
        if (show['show_date'], show['show_time']) < (datetime.now().date().isoformat(), datetime.now().strftime('%H:%M')):
            db.rollback()
            flash('زمان این سانس گذشته است.', 'danger')
            return redirect(url_for('movie_detail', movie_id=show['movie_id']))
        updated = db.execute('''UPDATE showtimes SET available_seats = available_seats - ?
                                WHERE id = ? AND available_seats >= ?''',
                             (quantity, showtime_id, quantity))
        if updated.rowcount != 1:
            db.rollback()
            flash('ظرفیت کافی برای این سانس وجود ندارد.', 'danger')
            return redirect(url_for('movie_detail', movie_id=show['movie_id']))
        code = 'CT-' + secrets.token_hex(4).upper()
        total = show['price'] * quantity
        db.execute('''INSERT INTO bookings(user_id, showtime_id, quantity, total_price, booking_code)
                      VALUES (?, ?, ?, ?, ?)''',
                   (session['user_id'], showtime_id, quantity, total, code))
        db.commit()
    flash('رزرو شما با موفقیت ثبت شد.', 'success')
    return redirect(url_for('my_bookings'))


@app.route('/my-bookings')
@login_required
def my_bookings():
    with connect() as db:
        bookings = db.execute('''SELECT b.*, m.title AS movie_title, m.english_title, s.cinema_name, s.show_date, s.show_time
                                 FROM bookings b JOIN showtimes s ON s.id = b.showtime_id
                                 JOIN movies m ON m.id = s.movie_id
                                 WHERE b.user_id = ? ORDER BY b.id DESC''',
                              (session['user_id'],)).fetchall()
    return render_template('my_bookings.html', bookings=bookings)


init_db()

if __name__ == '__main__':
    app.run(debug=os.environ.get('FLASK_DEBUG') == '1')
