from flask import Flask, request, render_template, redirect, url_for, flash, session, jsonify
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = 'your_secret_key'  # Change this to a more secure key

import sqlite3

def init_db():
    conn = sqlite3.connect('mental_health.db')
    cursor = conn.cursor()

    # Create the users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    ''')

    # Create the journal_entries table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS journal_entries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            entry TEXT NOT NULL,
            mood TEXT NOT NULL,
            date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    ''')

    conn.commit()
    conn.close()



@app.route('/initdb')
def initialize_db():
    init_db()
    return "Database initialized successfully!"

# Route for Login
@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        # Check user in the database
        conn = sqlite3.connect('users.db')
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users WHERE email=?', (email,))
        user = cursor.fetchone()
        conn.close()

        if user and check_password_hash(user[2], password):
            session['user_id'] = user[0]  # Store user ID in session
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid email or password!')
    return render_template('login.html')

# Route for Register
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        email = request.form['email']
        password = generate_password_hash(request.form['password'])

        conn = sqlite3.connect('users.db')
        cursor = conn.cursor()
        try:
            cursor.execute('INSERT INTO users (email, password) VALUES (?, ?)', (email, password))
            conn.commit()
            flash('Registration successful! Please log in.')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('Email already registered!')
        finally:
            conn.close()
    return render_template('register.html')

# Route for Dashboard (Only accessible if logged in)
@app.route('/dashboard')
def dashboard():
    # Check if user is logged in (session exists)
    if 'user_id' not in session:
        return redirect(url_for('login'))  # Redirect to login if not logged in
    
    # Fetch user details from the database
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    cursor.execute('SELECT email FROM users WHERE id=?', (session['user_id'],))
    user = cursor.fetchone()
    conn.close()

    # Render the dashboard with user data
    return render_template('dashboard.html', user=user)

# Route to Log Out
@app.route('/logout')
def logout():
    session.pop('user_id', None)  # Remove the user_id from session
    return redirect(url_for('login'))  # Redirect to login page

@app.route('/yoga')
def yoga():
    return render_template('yoga.html')

@app.route('/beginner')
def beginner():
    return render_template('beginner.html')

@app.route('/intermediate')
def intermediate():
    return render_template('intermediate.html')

@app.route('/expert')
def expert():
    return render_template('expert.html')

@app.route('/diet')
def diet():
    return render_template('diet.html')  

@app.route('/journaling')
def journaling():
    return render_template('journaling.html')

@app.route('/exercise')
def exercise():
    return render_template('exercise.html')

def analyze_mental_health_responses(responses):
    total_score = sum(responses)
    recommendations = {
        "yoga": False,
        "meditation": False,
        "diet": False,
        "exercise": False
    }

    if total_score <= 12:
        recommendations["meditation"] = True
        recommendations["exercise"] = True
    elif 13 <= total_score <= 20:
        recommendations["yoga"] = True
        recommendations["diet"] = True
        recommendations["meditation"] = True
    elif total_score > 20:
        recommendations["yoga"] = True
        recommendations["meditation"] = True
        recommendations["diet"] = True
        recommendations["exercise"] = True

    return {
        "total_score": total_score,
        "recommendations": recommendations
    }

# Route for test page
@app.route('/test', methods=['GET', 'POST'])
def test():
    if request.method == 'POST':
        # Get responses from the form
        responses = [int(request.form[f'q{i+1}']) for i in range(8)]
        result = analyze_mental_health_responses(responses)
        
        # Pass recommendations to the result template
        return render_template('result.html', result=result)

    return render_template('test.html')

@app.route('/save_entry', methods=['POST'])
def save_entry():
    data = request.get_json()
    entry = data['entry']
    mood = data['mood']

    try:
        conn = sqlite3.connect('mental_health.db')
        cursor = conn.cursor()
        cursor.execute("INSERT INTO journal_entries (entry, mood) VALUES (?, ?)", (entry, mood))
        conn.commit()
    except sqlite3.OperationalError as e:
        return jsonify({'success': False, 'message': str(e)})
    finally:
        conn.close()  # Always close the connection to avoid database lock

    return jsonify({'success': True})


@app.route('/get_entries', methods=['GET'])
def get_entries():
    try:
        with sqlite3.connect('mental_health.db') as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM journal_entries ORDER BY date DESC")
            entries = cursor.fetchall()
            print(entries)  # Print entries to the console for debugging
    except sqlite3.OperationalError as e:
        return jsonify({'success': False, 'message': str(e)})

    return jsonify(entries)


if __name__ == '__main__':
    app.run(debug=True) 