import os
from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = 'smarttutor_pro_secret_key_2026'

DATABASE = 'smarttutor.db'

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as conn:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                role TEXT DEFAULT 'student',
                bio TEXT DEFAULT 'Ready to learn and grow.'
            )
        ''')
        conn.execute('''
            CREATE TABLE IF NOT EXISTS tutors (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                name TEXT NOT NULL,
                subject TEXT NOT NULL,
                category TEXT NOT NULL,
                rate REAL NOT NULL,
                bio TEXT NOT NULL,
                rating REAL DEFAULT 5.0,
                reviews_count INTEGER DEFAULT 14,
                FOREIGN KEY(user_id) REFERENCES users(id)
            )
        ''')
        conn.execute('''
            CREATE TABLE IF NOT EXISTS bookings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                tutor_id INTEGER,
                date TEXT NOT NULL,
                time TEXT NOT NULL,
                status TEXT DEFAULT 'Confirmed',
                notes TEXT,
                FOREIGN KEY(user_id) REFERENCES users(id),
                FOREIGN KEY(tutor_id) REFERENCES tutors(id)
            )
        ''')
        
        # Seed default users and tutors if empty
        cursor = conn.execute('SELECT COUNT(*) FROM users')
        if cursor.fetchone()[0] == 0:
            tutor_pass = generate_password_hash('password123')
            conn.execute("INSERT INTO users (username, email, password, role, bio) VALUES (?, ?, ?, ?, ?)",
                         ('Dr. Alan Turing', 'turing@smarttutor.com', tutor_pass, 'tutor', 'Pioneer in algorithms and computer science.'))
            
            student_pass = generate_password_hash('password123')
            conn.execute("INSERT INTO users (username, email, password, role, bio) VALUES (?, ?, ?, ?, ?)",
                         ('Alex Student', 'alex@smarttutor.com', student_pass, 'student', 'Undergraduate computer science student.'))
            
            conn.execute('''
                INSERT INTO tutors (user_id, name, subject, category, rate, bio, rating, reviews_count) 
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (1, 'Dr. Alan Turing', 'Mathematics & Computer Science', 'Computer Science', 45.0, 'Expert in algorithms, Python, and advanced calculus.', 4.9, 28))
            
            conn.execute('''
                INSERT INTO tutors (user_id, name, subject, category, rate, bio, rating, reviews_count) 
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (None, 'Prof. Marie Curie', 'Physics & Chemistry', 'Science', 50.0, 'Passionate science educator helping students master organic chemistry.', 5.0, 34))
            
            conn.execute('''
                INSERT INTO tutors (user_id, name, subject, category, rate, bio, rating, reviews_count) 
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (None, 'David Chen', 'Full-Stack Web Engineering', 'Computer Science', 40.0, 'Senior software engineer expert in Python Flask, REST APIs, and modern UI systems.', 4.9, 42))
            
        conn.commit()

@app.route('/')
def index():
    with get_db() as conn:
        tutors = conn.execute('SELECT * FROM tutors LIMIT 3').fetchall()
    return render_template('index.html', tutors=tutors)

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = generate_password_hash(request.form['password'])
        role = request.form.get('role', 'student')
        
        try:
            with get_db() as conn:
                cursor = conn.execute('INSERT INTO users (username, email, password, role) VALUES (?, ?, ?, ?)',
                             (username, email, password, role))
                user_id = cursor.lastrowid
                
                if role == 'tutor':
                    conn.execute('''
                        INSERT INTO tutors (user_id, name, subject, category, rate, bio, rating, reviews_count) 
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (user_id, username, 'General Studies', 'General', 40.0, 'Dedicated professional educator ready to mentor students.', 5.0, 1))
                conn.commit()
                
            flash('Account created successfully! Please log in.', 'success')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('Username or email is already registered.', 'danger')
            
    return render_template('signup.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        
        with get_db() as conn:
            user = conn.execute('SELECT * FROM users WHERE email = ?', (email,)).fetchone()
            
        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            flash(f'Welcome back, {user["username"]}!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid email or password credentials.', 'danger')
            
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Successfully logged out.', 'info')
    return redirect(url_for('index'))

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    role = session.get('role', 'student')
    
    with get_db() as conn:
        if role == 'tutor':
            tutor = conn.execute('SELECT * FROM tutors WHERE user_id = ?', (session['user_id'],)).fetchone()
            if not tutor:
                tutor = conn.execute('SELECT * FROM tutors WHERE name = ?', (session['username'],)).fetchone()
            
            tutor_id = tutor['id'] if tutor else 0
            
            incoming_bookings = conn.execute('''
                SELECT bookings.*, users.username as student_name, users.email as student_email 
                FROM bookings 
                JOIN users ON bookings.user_id = users.id 
                WHERE bookings.tutor_id = ?
                ORDER BY bookings.id DESC
            ''', (tutor_id,)).fetchall()
            
            stats = {
                'total_students': len(set([b['user_id'] for b in incoming_bookings])),
                'total_sessions': len(incoming_bookings),
                'hourly_rate': tutor['rate'] if tutor else 40.0
            }
            return render_template('tutor_dashboard.html', bookings=incoming_bookings, tutor=tutor, stats=stats)
        else:
            subject_filter = request.args.get('subject', '')
            if subject_filter:
                tutors = conn.execute('SELECT * FROM tutors WHERE subject LIKE ? OR category LIKE ?', 
                                      (f'%{subject_filter}%', f'%{subject_filter}%')).fetchall()
            else:
                tutors = conn.execute('SELECT * FROM tutors').fetchall()
                
            user_bookings = conn.execute('''
                SELECT bookings.*, tutors.name as tutor_name, tutors.subject, tutors.rate 
                FROM bookings 
                JOIN tutors ON bookings.tutor_id = tutors.id 
                WHERE bookings.user_id = ?
                ORDER BY bookings.id DESC
            ''', (session['user_id'],)).fetchall()
            
            stats = {
                'total_bookings': len(user_bookings),
                'confirmed_hours': len(user_bookings),
                'active_tutors': conn.execute('SELECT COUNT(*) FROM tutors').fetchone()[0]
            }
            return render_template('dashboard.html', tutors=tutors, bookings=user_bookings, stats=stats, current_filter=subject_filter)

@app.route('/book/<int:tutor_id>', methods=['GET', 'POST'])
def book(tutor_id):
    if 'user_id' not in session or session.get('role') != 'student':
        flash('Only students can book tutoring sessions.', 'danger')
        return redirect(url_for('dashboard'))
        
    with get_db() as conn:
        tutor = conn.execute('SELECT * FROM tutors WHERE id = ?', (tutor_id,)).fetchone()
        
    if request.method == 'POST':
        date = request.form['date']
        time = request.form['time']
        notes = request.form.get('notes', '')
        
        with get_db() as conn:
            cursor = conn.execute('''
                INSERT INTO bookings (user_id, tutor_id, date, time, status, notes) 
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (session['user_id'], tutor_id, date, time, 'Confirmed', notes))
            conn.commit()
            booking_id = cursor.lastrowid
            
        flash('Tutoring session booked successfully!', 'success')
        return redirect(url_for('booking_request', booking_id=booking_id))
        
    return render_template('book.html', tutor=tutor)

@app.route('/booking_request/<int:booking_id>')
def booking_request(booking_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    with get_db() as conn:
        booking = conn.execute('''
            SELECT bookings.*, tutors.name as tutor_name, tutors.subject, tutors.rate, tutors.bio 
            FROM bookings 
            JOIN tutors ON bookings.tutor_id = tutors.id 
            WHERE bookings.id = ? AND bookings.user_id = ?
        ''', (booking_id, session['user_id'])).fetchone()
        
    if not booking:
        flash('Booking record not found.', 'danger')
        return redirect(url_for('dashboard'))
        
    return render_template('booking_request.html', booking=booking)

@app.route('/my_bookings')
def my_bookings():
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    if session.get('role') == 'tutor':
        return redirect(url_for('dashboard'))
        
    with get_db() as conn:
        bookings = conn.execute('''
            SELECT bookings.*, tutors.name as tutor_name, tutors.subject, tutors.rate 
            FROM bookings 
            JOIN tutors ON bookings.tutor_id = tutors.id 
            WHERE bookings.user_id = ?
            ORDER BY bookings.id DESC
        ''', (session['user_id'],)).fetchall()
        
    return render_template('my_bookings.html', bookings=bookings)

@app.route('/cancel_booking/<int:booking_id>', methods=['POST'])
def cancel_booking(booking_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    with get_db() as conn:
        conn.execute('UPDATE bookings SET status = ? WHERE id = ? AND user_id = ?', 
                     ('Cancelled', booking_id, session['user_id']))
        conn.commit()
        
    flash('Booking has been cancelled.', 'info')
    return redirect(url_for('my_bookings'))

@app.route('/update_booking_status/<int:booking_id>/<status>', methods=['POST'])
def update_booking_status(booking_id, status):
    if 'user_id' not in session or session.get('role') != 'tutor':
        return redirect(url_for('dashboard'))
        
    with get_db() as conn:
        conn.execute('UPDATE bookings SET status = ? WHERE id = ?', (status, booking_id))
        conn.commit()
        
    flash(f'Booking status updated to {status}.', 'success')
    return redirect(url_for('dashboard'))

@app.route('/my_profile', methods=['GET', 'POST'])
def my_profile():
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    with get_db() as conn:
        if request.method == 'POST':
            new_username = request.form['username']
            new_bio = request.form['bio']
            conn.execute('UPDATE users SET username = ?, bio = ? WHERE id = ?', 
                         (new_username, new_bio, session['user_id']))
            if session.get('role') == 'tutor':
                conn.execute('UPDATE tutors SET name = ? WHERE user_id = ?', 
                             (new_username, session['user_id']))
            conn.commit()
            session['username'] = new_username
            flash('Profile updated successfully!', 'success')
            
        user = conn.execute('SELECT * FROM users WHERE id = ?', (session['user_id'],)).fetchone()
        
    return render_template('my_profile.html', user=user)

@app.route('/delete_account', methods=['POST'])
def delete_account():
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    user_id = session['user_id']
    role = session.get('role')
    
    with get_db() as conn:
        if role == 'tutor':
            tutor = conn.execute('SELECT id FROM tutors WHERE user_id = ?', (user_id,)).fetchone()
            if tutor:
                conn.execute('DELETE FROM bookings WHERE tutor_id = ?', (tutor['id'],))
                conn.execute('DELETE FROM tutors WHERE user_id = ?', (user_id,))
        conn.execute('DELETE FROM bookings WHERE user_id = ?', (user_id,))
        conn.execute('DELETE FROM users WHERE id = ?', (user_id,))
        conn.commit()
        
    session.clear()
    flash('Your account and all associated data have been permanently deleted.', 'info')
    return redirect(url_for('index'))

@app.route('/resources')
def resources():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('resources.html')

if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5000)
