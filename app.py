from flask import Flask, render_template, request, redirect, url_for, flash, session
import sqlite3
from datetime import datetime
import os

app = Flask(__name__)
app.secret_key = 'skilltrust_secret_key_2024'

# Database initialization
def init_db():
    conn = sqlite3.connect('skilltrust.db')
    cursor = conn.cursor()
    
    # Workers table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS workers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            phone TEXT NOT NULL,
            password TEXT NOT NULL,
            location TEXT NOT NULL,
            experience_years INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Skills table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS skills (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL
        )
    ''')
    
    # Worker Skills junction table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS worker_skills (
            worker_id INTEGER,
            skill_id INTEGER,
            FOREIGN KEY (worker_id) REFERENCES workers (id),
            FOREIGN KEY (skill_id) REFERENCES skills (id),
            PRIMARY KEY (worker_id, skill_id)
        )
    ''')
    
    # Businesses table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS businesses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            phone TEXT NOT NULL,
            password TEXT NOT NULL,
            location TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Jobs table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            business_id INTEGER,
            title TEXT NOT NULL,
            description TEXT,
            skill_id INTEGER,
            location TEXT NOT NULL,
            status TEXT DEFAULT 'open',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (business_id) REFERENCES businesses (id),
            FOREIGN KEY (skill_id) REFERENCES skills (id)
        )
    ''')
    
    # Job Applications table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS job_applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            job_id INTEGER,
            worker_id INTEGER,
            status TEXT DEFAULT 'pending',
            applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (job_id) REFERENCES jobs (id),
            FOREIGN KEY (worker_id) REFERENCES workers (id)
        )
    ''')
    
    # Ratings table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS ratings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            worker_id INTEGER,
            business_id INTEGER,
            job_id INTEGER,
            rating INTEGER NOT NULL CHECK (rating >= 1 AND rating <= 5),
            review TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (worker_id) REFERENCES workers (id),
            FOREIGN KEY (business_id) REFERENCES businesses (id),
            FOREIGN KEY (job_id) REFERENCES jobs (id)
        )
    ''')
    
    # Worker Portfolio table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS worker_portfolio (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            worker_id INTEGER,
            title TEXT NOT NULL,
            description TEXT,
            image_url TEXT,
            project_date DATE,
            FOREIGN KEY (worker_id) REFERENCES workers (id)
        )
    ''')
    
    # Messages table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sender_id INTEGER,
            receiver_id INTEGER,
            job_id INTEGER,
            message TEXT NOT NULL,
            is_read BOOLEAN DEFAULT FALSE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (sender_id) REFERENCES workers (id),
            FOREIGN KEY (receiver_id) REFERENCES businesses (id),
            FOREIGN KEY (job_id) REFERENCES jobs (id)
        )
    ''')
    
    # Notifications table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS notifications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            user_type TEXT NOT NULL,
            message TEXT NOT NULL,
            is_read BOOLEAN DEFAULT FALSE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Job Categories table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS job_categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL
        )
    ''')
    
    # Insert default skills
    default_skills = ['Plumbing', 'Masonry', 'Electrical Work', 'Solar Installation', 'Carpentry', 'Painting', 'Welding', 'General Labor']
    for skill in default_skills:
        cursor.execute('INSERT OR IGNORE INTO skills (name) VALUES (?)', (skill,))
    
    # Insert default job categories
    default_categories = ['Residential', 'Commercial', 'Industrial', 'Maintenance', 'New Construction', 'Renovation', 'Repair']
    for category in default_categories:
        cursor.execute('INSERT OR IGNORE INTO job_categories (name) VALUES (?)', (category,))
    
    # Update jobs table to include category and budget
    try:
        cursor.execute('ALTER TABLE jobs ADD COLUMN category_id INTEGER')
    except sqlite3.OperationalError:
        pass  # Column already exists
    
    try:
        cursor.execute('ALTER TABLE jobs ADD COLUMN budget TEXT')
    except sqlite3.OperationalError:
        pass  # Column already exists
    
    try:
        cursor.execute('ALTER TABLE jobs ADD COLUMN urgency TEXT DEFAULT "normal"')
    except sqlite3.OperationalError:
        pass  # Column already exists
    
    # Update workers table to include verification status
    try:
        cursor.execute('ALTER TABLE workers ADD COLUMN is_verified BOOLEAN DEFAULT FALSE')
    except sqlite3.OperationalError:
        pass  # Column already exists
    
    try:
        cursor.execute('ALTER TABLE workers ADD COLUMN bio TEXT')
    except sqlite3.OperationalError:
        pass  # Column already exists
    
    try:
        cursor.execute('ALTER TABLE workers ADD COLUMN availability TEXT DEFAULT "available"')
    except sqlite3.OperationalError:
        pass  # Column already exists
    
    conn.commit()
    conn.close()

# Initialize database on startup
init_db()

# Helper functions
def get_db_connection():
    conn = sqlite3.connect('skilltrust.db')
    conn.row_factory = sqlite3.Row
    return conn

def calculate_worker_rating(worker_id):
    conn = get_db_connection()
    ratings = conn.execute('SELECT AVG(rating) as avg_rating, COUNT(*) as count FROM ratings WHERE worker_id = ?', 
                          (worker_id,)).fetchone()
    conn.close()
    if ratings['count'] > 0:
        return round(ratings['avg_rating'], 1), ratings['count']
    return 0, 0

# Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register/worker', methods=['GET', 'POST'])
def register_worker():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        phone = request.form['phone']
        password = request.form['password']
        location = request.form['location']
        experience = request.form['experience']
        selected_skills = request.form.getlist('skills')
        
        conn = get_db_connection()
        try:
            cursor = conn.cursor()
            cursor.execute('INSERT INTO workers (name, email, phone, password, location, experience_years) VALUES (?, ?, ?, ?, ?, ?)',
                         (name, email, phone, password, location, experience))
            worker_id = cursor.lastrowid
            
            # Add skills
            for skill_id in selected_skills:
                cursor.execute('INSERT INTO worker_skills (worker_id, skill_id) VALUES (?, ?)', 
                             (worker_id, skill_id))
            
            conn.commit()
            flash('Worker registration successful! Please login.', 'success')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('Email already exists!', 'error')
        finally:
            conn.close()
    
    # Get available skills
    conn = get_db_connection()
    skills = conn.execute('SELECT * FROM skills').fetchall()
    conn.close()
    
    return render_template('register_worker.html', skills=skills)

@app.route('/register/business', methods=['GET', 'POST'])
def register_business():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        phone = request.form['phone']
        password = request.form['password']
        location = request.form['location']
        
        conn = get_db_connection()
        try:
            conn.execute('INSERT INTO businesses (name, email, phone, password, location) VALUES (?, ?, ?, ?, ?)',
                        (name, email, phone, password, location))
            conn.commit()
            flash('Business registration successful! Please login.', 'success')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('Email already exists!', 'error')
        finally:
            conn.close()
    
    return render_template('register_business.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        user_type = request.form['user_type']
        
        conn = get_db_connection()
        if user_type == 'worker':
            user = conn.execute('SELECT * FROM workers WHERE email = ? AND password = ?', 
                              (email, password)).fetchone()
            if user:
                session['user_id'] = user['id']
                session['user_type'] = 'worker'
                session['user_name'] = user['name']
                return redirect(url_for('worker_dashboard'))
        else:
            user = conn.execute('SELECT * FROM businesses WHERE email = ? AND password = ?', 
                              (email, password)).fetchone()
            if user:
                session['user_id'] = user['id']
                session['user_type'] = 'business'
                session['user_name'] = user['name']
                return redirect(url_for('business_dashboard'))
        
        flash('Invalid email or password!', 'error')
        conn.close()
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

@app.route('/worker/dashboard')
def worker_dashboard():
    if 'user_id' not in session or session['user_type'] != 'worker':
        return redirect(url_for('login'))
    
    worker_id = session['user_id']
    conn = get_db_connection()
    
    # Get worker info with skills and rating
    worker = conn.execute('SELECT * FROM workers WHERE id = ?', (worker_id,)).fetchone()
    skills = conn.execute('''
        SELECT s.name FROM skills s 
        JOIN worker_skills ws ON s.id = ws.skill_id 
        WHERE ws.worker_id = ?
    ''', (worker_id,)).fetchall()
    
    rating, count = calculate_worker_rating(worker_id)
    
    # Get job applications
    applications = conn.execute('''
        SELECT j.*, b.name as business_name, ja.status 
        FROM jobs j 
        JOIN businesses b ON j.business_id = b.id 
        JOIN job_applications ja ON j.id = ja.job_id 
        WHERE ja.worker_id = ?
        ORDER BY j.created_at DESC
    ''', (worker_id,)).fetchall()
    
    conn.close()
    
    return render_template('worker_dashboard.html', worker=worker, skills=skills, 
                         rating=rating, rating_count=count, applications=applications)

@app.route('/business/dashboard')
def business_dashboard():
    if 'user_id' not in session or session['user_type'] != 'business':
        return redirect(url_for('login'))
    
    business_id = session['user_id']
    conn = get_db_connection()
    
    # Get business info
    business = conn.execute('SELECT * FROM businesses WHERE id = ?', (business_id,)).fetchone()
    
    # Get posted jobs
    jobs = conn.execute('''
        SELECT j.*, s.name as skill_name, COUNT(ja.id) as application_count
        FROM jobs j 
        LEFT JOIN skills s ON j.skill_id = s.id 
        LEFT JOIN job_applications ja ON j.id = ja.job_id 
        WHERE j.business_id = ?
        GROUP BY j.id
        ORDER BY j.created_at DESC
    ''', (business_id,)).fetchall()
    
    conn.close()
    
    return render_template('business_dashboard.html', business=business, jobs=jobs)

@app.route('/search/workers', methods=['GET', 'POST'])
def search_workers():
    if request.method == 'POST':
        skill = request.form.get('skill')
        location = request.form.get('location')
        
        conn = get_db_connection()
        query = '''
            SELECT w.*, s.name as skill_name, 
                   AVG(r.rating) as avg_rating, COUNT(r.id) as rating_count
            FROM workers w
            JOIN worker_skills ws ON w.id = ws.worker_id
            JOIN skills s ON ws.skill_id = s.id
            LEFT JOIN ratings r ON w.id = r.worker_id
            WHERE 1=1
        '''
        params = []
        
        if skill:
            query += ' AND s.id = ?'
            params.append(skill)
        
        if location:
            query += ' AND w.location LIKE ?'
            params.append(f'%{location}%')
        
        query += ' GROUP BY w.id, s.name ORDER BY avg_rating DESC'
        
        workers = conn.execute(query, params).fetchall()
        conn.close()
        
        return render_template('search_results.html', workers=workers)
    
    # Get available skills for search form
    conn = get_db_connection()
    skills = conn.execute('SELECT * FROM skills').fetchall()
    conn.close()
    
    return render_template('search_workers.html', skills=skills)

@app.route('/post/job', methods=['GET', 'POST'])
def post_job():
    if 'user_id' not in session or session['user_type'] != 'business':
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']
        skill_id = request.form['skill']
        location = request.form['location']
        category_id = request.form.get('category')
        budget = request.form.get('budget', '')
        urgency = request.form.get('urgency', 'normal')
        business_id = session['user_id']
        
        conn = get_db_connection()
        conn.execute('INSERT INTO jobs (business_id, title, description, skill_id, location, category_id, budget, urgency) VALUES (?, ?, ?, ?, ?, ?, ?, ?)',
                    (business_id, title, description, skill_id, location, category_id, budget, urgency))
        conn.commit()
        conn.close()
        
        flash('Job posted successfully!', 'success')
        return redirect(url_for('business_dashboard'))
    
    # Get available skills and categories
    conn = get_db_connection()
    skills = conn.execute('SELECT * FROM skills').fetchall()
    categories = conn.execute('SELECT * FROM job_categories').fetchall()
    conn.close()
    
    return render_template('post_job.html', skills=skills, categories=categories)

@app.route('/apply/job/<int:job_id>')
def apply_job(job_id):
    if 'user_id' not in session or session['user_type'] != 'worker':
        return redirect(url_for('login'))
    
    worker_id = session['user_id']
    conn = get_db_connection()
    
    # Check if already applied
    existing = conn.execute('SELECT * FROM job_applications WHERE job_id = ? AND worker_id = ?', 
                          (job_id, worker_id)).fetchone()
    
    if existing:
        flash('You have already applied for this job!', 'error')
    else:
        conn.execute('INSERT INTO job_applications (job_id, worker_id) VALUES (?, ?)', 
                    (job_id, worker_id))
        conn.commit()
        flash('Job application submitted successfully!', 'success')
    
    conn.close()
    return redirect(url_for('worker_dashboard'))

@app.route('/rate/worker/<int:worker_id>/<int:job_id>', methods=['GET', 'POST'])
def rate_worker(worker_id, job_id):
    if 'user_id' not in session or session['user_type'] != 'business':
        return redirect(url_for('login'))
    
    business_id = session['user_id']
    
    if request.method == 'POST':
        rating = request.form['rating']
        review = request.form.get('review', '')
        
        conn = get_db_connection()
        # Check if business owns this job
        job = conn.execute('SELECT * FROM jobs WHERE id = ? AND business_id = ?', 
                          (job_id, business_id)).fetchone()
        
        if job:
            # Check if already rated
            existing = conn.execute('SELECT * FROM ratings WHERE worker_id = ? AND job_id = ?', 
                              (worker_id, job_id)).fetchone()
            
            if not existing:
                conn.execute('INSERT INTO ratings (worker_id, business_id, job_id, rating, review) VALUES (?, ?, ?, ?, ?)',
                           (worker_id, business_id, job_id, rating, review))
                conn.commit()
                flash('Rating submitted successfully!', 'success')
            else:
                flash('You have already rated this worker for this job!', 'error')
        
        conn.close()
        return redirect(url_for('business_dashboard'))
    
    # Get worker info
    conn = get_db_connection()
    worker = conn.execute('SELECT * FROM workers WHERE id = ?', (worker_id,)).fetchone()
    conn.close()
    
    return render_template('rate_worker.html', worker=worker, job_id=job_id)

# New Features Routes

@app.route('/worker/portfolio')
def worker_portfolio():
    if 'user_id' not in session or session['user_type'] != 'worker':
        return redirect(url_for('login'))
    
    worker_id = session['user_id']
    conn = get_db_connection()
    
    # Get worker's portfolio items
    portfolio = conn.execute('SELECT * FROM worker_portfolio WHERE worker_id = ? ORDER BY project_date DESC', 
                          (worker_id,)).fetchall()
    
    conn.close()
    return render_template('worker_portfolio.html', portfolio=portfolio)

@app.route('/worker/add_portfolio', methods=['GET', 'POST'])
def add_portfolio():
    if 'user_id' not in session or session['user_type'] != 'worker':
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']
        image_url = request.form.get('image_url', '')
        project_date = request.form['project_date']
        worker_id = session['user_id']
        
        conn = get_db_connection()
        conn.execute('INSERT INTO worker_portfolio (worker_id, title, description, image_url, project_date) VALUES (?, ?, ?, ?, ?)',
                   (worker_id, title, description, image_url, project_date))
        conn.commit()
        conn.close()
        
        flash('Portfolio item added successfully!', 'success')
        return redirect(url_for('worker_portfolio'))
    
    return render_template('add_portfolio.html')

@app.route('/messages')
def messages():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user_id = session['user_id']
    user_type = session['user_type']
    conn = get_db_connection()
    
    if user_type == 'worker':
        # Get messages sent to this worker
        message_list = conn.execute('''
            SELECT m.*, b.name as sender_name, j.title as job_title
            FROM messages m
            JOIN businesses b ON m.sender_id = b.id
            LEFT JOIN jobs j ON m.job_id = j.id
            WHERE m.receiver_id = ?
            ORDER BY m.created_at DESC
        ''', (user_id,)).fetchall()
    else:
        # Get messages sent to this business
        message_list = conn.execute('''
            SELECT m.*, w.name as sender_name, j.title as job_title
            FROM messages m
            JOIN workers w ON m.sender_id = w.id
            LEFT JOIN jobs j ON m.job_id = j.id
            WHERE m.receiver_id = ?
            ORDER BY m.created_at DESC
        ''', (user_id,)).fetchall()
    
    conn.close()
    return render_template('messages.html', messages=message_list, user_type=user_type)

@app.route('/send_message/<int:receiver_id>/<int:job_id>', methods=['GET', 'POST'])
def send_message(receiver_id, job_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        message = request.form['message']
        sender_id = session['user_id']
        
        conn = get_db_connection()
        conn.execute('INSERT INTO messages (sender_id, receiver_id, job_id, message) VALUES (?, ?, ?, ?)',
                   (sender_id, receiver_id, job_id, message))
        conn.commit()
        conn.close()
        
        flash('Message sent successfully!', 'success')
        return redirect(url_for('messages'))
    
    # Get job and receiver info
    conn = get_db_connection()
    job = conn.execute('SELECT * FROM jobs WHERE id = ?', (job_id,)).fetchone()
    
    if session['user_type'] == 'worker':
        receiver = conn.execute('SELECT * FROM businesses WHERE id = ?', (receiver_id,)).fetchone()
    else:
        receiver = conn.execute('SELECT * FROM workers WHERE id = ?', (receiver_id,)).fetchone()
    
    conn.close()
    return render_template('send_message.html', job=job, receiver=receiver)

@app.route('/notifications')
def notifications():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user_id = session['user_id']
    user_type = session['user_type']
    conn = get_db_connection()
    
    notification_list = conn.execute('''
        SELECT * FROM notifications 
        WHERE user_id = ? AND user_type = ?
        ORDER BY created_at DESC
    ''', (user_id, user_type)).fetchall()
    
    # Mark notifications as read
    conn.execute('UPDATE notifications SET is_read = TRUE WHERE user_id = ? AND user_type = ?',
               (user_id, user_type))
    conn.commit()
    conn.close()
    
    return render_template('notifications.html', notifications=notification_list)


@app.route('/worker/profile/<int:worker_id>')
def worker_profile(worker_id):
    conn = get_db_connection()
    
    # Get worker info
    worker = conn.execute('SELECT * FROM workers WHERE id = ?', (worker_id,)).fetchone()
    
    if not worker:
        flash('Worker not found!', 'error')
        return redirect(url_for('search_workers'))
    
    # Get worker skills
    skills = conn.execute('''
        SELECT s.name FROM skills s 
        JOIN worker_skills ws ON s.id = ws.skill_id 
        WHERE ws.worker_id = ?
    ''', (worker_id,)).fetchall()
    
    # Get worker portfolio
    portfolio = conn.execute('SELECT * FROM worker_portfolio WHERE worker_id = ? ORDER BY project_date DESC', 
                          (worker_id,)).fetchall()
    
    # Get worker rating
    rating, count = calculate_worker_rating(worker_id)
    
    conn.close()
    
    return render_template('worker_profile.html', worker=worker, skills=skills, 
                       portfolio=portfolio, rating=rating, rating_count=count)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
