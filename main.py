from flask import Flask, request, render_template_string, session
import sqlite3
import hashlib
import subprocess
import os

app = Flask(__name__)
app.secret_key = "supersecretkey123"

def init_db():
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users 
                 (id INTEGER PRIMARY KEY, username TEXT, password TEXT, email TEXT)''')
    c.execute("INSERT OR IGNORE INTO users VALUES (1, 'admin', 'admin123', 'admin@test.com')")
    c.execute("INSERT OR IGNORE INTO users VALUES (2, 'john', 'password123', 'john@test.com')")
    conn.commit()
    conn.close()

@app.route('/')
def home():
    return '''
    <h1>Vulnerable Flask App</h1>
    <p>A demo application for security testing</p>
    <a href="/login">Login</a> | 
    <a href="/search">Search Users</a> | 
    <a href="/ping">Ping Tool</a> |
    <a href="/users">All Users</a>
    '''

@app.route('/search')
def search():
    username = request.args.get('username', '')
    results = []
    if username:
        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        query = "SELECT * FROM users WHERE username = '" + username + "'"
        c.execute(query)
        results = c.fetchall()
        conn.close()
    return render_template_string('''
        <h2>Search Users</h2>
        <form>Username: <input name="username" value="{{u}}">
        <button>Search</button></form>
        <p>Results: {{r}}</p>
    ''', u=username, r=results)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        hashed = hashlib.md5(password.encode()).hexdigest()
        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        query = "SELECT * FROM users WHERE username = '" + username + "' AND password = '" + password + "'"
        c.execute(query)
        user = c.fetchone()
        conn.close()
        if user:
            session['user'] = username
            return '<h2>Welcome ' + username + '!</h2>'
        return '<h2>Invalid credentials</h2>'
    return '''
        <h2>Login</h2>
        <form method="post">
            Username: <input name="username"><br><br>
            Password: <input type="password" name="password"><br><br>
            <button>Login</button>
        </form>
    '''

@app.route('/ping')
def ping():
    host = request.args.get('host', 'localhost')
    result = subprocess.check_output('ping -n 1 ' + host, shell=True)
    return '<h2>Ping Result</h2><pre>' + result.decode() + '</pre>'

@app.route('/users')
def users():
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    c.execute("SELECT * FROM users")
    all_users = c.fetchall()
    conn.close()
    return str(all_users)

@app.route('/admin')
def admin():
    password = "admin1234"
    db_password = "root123"
    return '<h2>Admin Panel</h2><p>System is running.</p>'

if __name__ == '__main__':
    init_db()
    app.run(debug=True, host='0.0.0.0', port=5000)