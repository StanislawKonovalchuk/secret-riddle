import os
import psycopg2
from datetime import datetime, timedelta
from flask import Flask, render_template_string, request, redirect, url_for, session

app = Flask(__name__)
app.secret_key = 'super_secret_key_for_riddle'
app.permanent_session_lifetime = timedelta(days=30)

DATABASE_URL = os.environ.get('DATABASE_URL')

def get_db_connection():
    return psycopg2.connect(DATABASE_URL)

def init_db():
    if not DATABASE_URL:
        return
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute('''
                CREATE TABLE IF NOT EXISTS winners (
                    id SERIAL PRIMARY KEY,
                    name TEXT NOT NULL,
                    solved_at TEXT NOT NULL
                )
            ''')
        conn.commit()

init_db()

LOGIN_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>System Access</title>
    <style>
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            display: flex;
            justify-content: center;
            align-items: center;
            min-height: 100vh;
            background-color: #05050a;
            background-image: radial-gradient(circle at center, #0a192f 0%, #05050a 100%);
            color: #e0f7fa;
            margin: 0;
        }
        .card {
            background: #0a0a12;
            padding: 35px;
            border-radius: 12px;
            border: 1px solid #00f3ff;
            box-shadow: 0 0 20px rgba(0, 243, 255, 0.25), inset 0 0 10px rgba(0, 243, 255, 0.1);
            width: 320px;
            text-align: center;
        }
        h2 {
            color: #00f3ff;
            text-transform: uppercase;
            letter-spacing: 2px;
            text-shadow: 0 0 10px rgba(0, 243, 255, 0.7);
            margin-top: 0;
        }
        input {
            width: 90%;
            padding: 12px;
            margin: 10px 0 5px 0;
            background: #050508;
            border: 1px solid #0088cc;
            border-radius: 6px;
            color: #00f3ff;
            font-size: 15px;
            outline: none;
            transition: 0.3s;
        }
        input::placeholder { color: #4a7c9b; }
        input:focus {
            border-color: #00f3ff;
            box-shadow: 0 0 10px rgba(0, 243, 255, 0.5);
        }
        .hint {
            font-size: 13px;
            color: #5bc0de;
            margin: 4px 0 15px 0;
            font-style: italic;
        }
        button {
            width: 98%;
            padding: 12px;
            margin-top: 15px;
            background: transparent;
            color: #00f3ff;
            border: 2px solid #00f3ff;
            border-radius: 6px;
            cursor: pointer;
            font-size: 16px;
            font-weight: bold;
            text-transform: uppercase;
            letter-spacing: 1px;
            box-shadow: 0 0 10px rgba(0, 243, 255, 0.3);
            transition: 0.3s;
        }
        button:hover {
            background: #00f3ff;
            color: #05050a;
            box-shadow: 0 0 25px rgba(0, 243, 255, 0.8);
        }
        .error {
            color: #ff2a6d;
            text-shadow: 0 0 8px rgba(255, 42, 109, 0.6);
            font-size: 14px;
            margin-bottom: 10px;
        }
    </style>
</head>
<body>
    <div class="card">
        <h2>Enter the Answer</h2>
        {% if error %}<p class="error">{{ error }}</p>{% endif %}
        <form method="POST">
            <input type="text" name="name" placeholder="Your Name" value="{{ saved_name }}" required autocomplete="off">
            <input type="text" name="login" placeholder="Login" required autocomplete="off">
            <p class="hint">Hint: Caesar was, is, and always will be</p>
            <input type="password" name="password" placeholder="Password" required>
            <button type="submit">Submit</button>
        </form>
    </div>
</body>
</html>
"""

SUCCESS_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Access Granted</title>
    <style>
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            display: flex;
            justify-content: center;
            align-items: center;
            min-height: 100vh;
            background-color: #05050a;
            background-image: radial-gradient(circle at center, #0a192f 0%, #05050a 100%);
            color: #e0f7fa;
            margin: 0;
            padding: 20px;
            box-sizing: border-box;
        }
        .card {
            background: #0a0a12;
            padding: 40px;
            border-radius: 12px;
            border: 1px solid #00f3ff;
            box-shadow: 0 0 25px rgba(0, 243, 255, 0.35), inset 0 0 15px rgba(0, 243, 255, 0.15);
            text-align: center;
            max-width: 450px;
            width: 100%;
        }
        h1 {
            color: #00f3ff;
            text-shadow: 0 0 15px rgba(0, 243, 255, 0.8);
            margin-top: 0;
        }
        p {
            color: #a0d8ef;
            font-size: 16px;
            line-height: 1.5;
        }
        .counter {
            font-size: 20px;
            font-weight: bold;
            margin: 25px 0 15px 0;
            padding: 15px;
            border: 1px dashed #00f3ff;
            border-radius: 8px;
            color: #ffffff;
            text-shadow: 0 0 10px #00f3ff;
            background: rgba(0, 243, 255, 0.05);
        }
        .winners-list {
            text-align: left;
            margin-top: 20px;
            max-height: 220px;
            overflow-y: auto;
            border-top: 1px solid rgba(0, 243, 255, 0.3);
            padding-top: 15px;
        }
        .winners-title {
            font-size: 14px;
            text-transform: uppercase;
            letter-spacing: 1px;
            color: #00f3ff;
            margin-bottom: 10px;
            text-align: center;
        }
        .winner-item {
            display: flex;
            justify-content: space-between;
            padding: 8px 12px;
            margin-bottom: 6px;
            background: rgba(0, 243, 255, 0.07);
            border-left: 3px solid #00f3ff;
            border-radius: 4px;
            font-size: 14px;
        }
        .winner-time {
            color: #5bc0de;
            font-size: 12px;
        }
        .refresh-btn {
            display: inline-block;
            margin-top: 18px;
            padding: 10px 20px;
            background: transparent;
            color: #00f3ff;
            border: 1px solid #00f3ff;
            border-radius: 6px;
            text-decoration: none;
            font-size: 13px;
            text-transform: uppercase;
            letter-spacing: 1px;
            transition: 0.3s;
        }
        .refresh-btn:hover {
            background: #00f3ff;
            color: #05050a;
            box-shadow: 0 0 15px rgba(0, 243, 255, 0.7);
        }
    </style>
</head>
<body>
    <div class="card">
        <h1>Congratulations, {{ user_name }}! 🎉</h1>
        <p>You successfully solved the riddle and cracked the system.</p>
        <div class="counter">Total people who solved it: {{ winners|length }}</div>
        
        <div class="winners-list">
            <div class="winners-title">Hall of Fame</div>
            {% for w in winners %}
                <div class="winner-item">
                    <span><strong>#{{ loop.index }}</strong> {{ w[0] }}</span>
                    <span class="winner-time">{{ w[1] }}</span>
                </div>
            {% endfor %}
        </div>

        <a href="/success" class="refresh-btn">Refresh List</a>
    </div>
</body>
</html>
"""

@app.route('/', methods=['GET', 'POST'])
def index():
    if session.get('solved'):
        return redirect(url_for('success'))

    error = None
    saved_name = ''
    
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        login = request.form.get('login', '').strip()
        password = request.form.get('password', '').strip()
        saved_name = name
        
        if not name:
            error = 'Please enter your name first.'
        elif login.lower() == 'caesar' and password == 'penguin':
            now = datetime.now().strftime('%Y-%m-%d %H:%M')
            with get_db_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute('INSERT INTO winners (name, solved_at) VALUES (%s, %s)', (name, now))
                conn.commit()
            
            session.permanent = True
            session['solved'] = True
            session['user_name'] = name
            return redirect(url_for('success'))
        else:
            error = 'Access Denied: Incorrect login or password.'
            
    return render_template_string(LOGIN_HTML, error=error, saved_name=saved_name)

@app.route('/success')
def success():
    if not session.get('solved'):
        return redirect(url_for('index'))
        
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute('SELECT name, solved_at FROM winners ORDER BY id ASC')
            winners = cur.fetchall()
        
    return render_template_string(SUCCESS_HTML, winners=winners, user_name=session.get('user_name', 'Agent'))

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
