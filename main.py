import os
import base64
import psycopg2
from datetime import datetime, timedelta
from flask import Flask, render_template_string, request, redirect, url_for, session

app = Flask(__name__)
app.secret_key = 'super_secret_key_for_riddle'
app.permanent_session_lifetime = timedelta(days=30)

DATABASE_URL = os.environ.get('DATABASE_URL')

# === НАСТРОЙКИ ВТОРОГО ЭТАПА ===
VIDEO_URL = "https://youtu.be/WRpauZrgOf4"
LEVEL2_ANSWER = "secret_word_from_video"  # Впишите сюда кодовое слово из вашего видео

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
            cur.execute('''
                CREATE TABLE IF NOT EXISTS winners_level2 (
                    id SERIAL PRIMARY KEY,
                    name TEXT NOT NULL,
                    solved_at TEXT NOT NULL
                )
            ''')
        conn.commit()

init_db()

BASE_STYLE = """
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
        padding: 35px;
        border-radius: 12px;
        border: 1px solid #00f3ff;
        box-shadow: 0 0 25px rgba(0, 243, 255, 0.3), inset 0 0 12px rgba(0, 243, 255, 0.12);
        text-align: center;
        max-width: 480px;
        width: 100%;
    }
    h1, h2 {
        color: #00f3ff;
        text-transform: uppercase;
        letter-spacing: 2px;
        text-shadow: 0 0 12px rgba(0, 243, 255, 0.8);
        margin-top: 0;
    }
    p {
        color: #a0d8ef;
        font-size: 16px;
        line-height: 1.5;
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
        margin: 6px 0 15px 0;
        font-style: italic;
    }
    .puzzle-panel {
        background: rgba(0, 243, 255, 0.04);
        border: 1px solid rgba(0, 243, 255, 0.45);
        border-radius: 10px;
        padding: 18px;
        margin: 20px 0;
        transition: 0.4s;
    }
    .puzzle-panel.solved {
        border-color: #00ff88;
        box-shadow: 0 0 20px rgba(0, 255, 136, 0.25);
        background: rgba(0, 255, 136, 0.05);
    }
    .puzzle-label {
        font-size: 12px;
        text-transform: uppercase;
        letter-spacing: 1.5px;
        color: #00f3ff;
        margin-bottom: 6px;
        font-weight: bold;
    }
    .puzzle-sub {
        font-size: 12px;
        color: #7fb3d5;
        margin-bottom: 14px;
    }
    .chunks-grid {
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
        justify-content: center;
        margin-bottom: 15px;
    }
    .chunk-btn {
        background: #050811;
        color: #00f3ff;
        border: 1px solid #0088cc;
        border-radius: 6px;
        padding: 10px 12px;
        font-family: 'Courier New', Courier, monospace;
        font-size: 14px;
        font-weight: bold;
        cursor: pointer;
        transition: 0.2s;
        user-select: none;
    }
    .chunk-btn:hover {
        border-color: #00f3ff;
        box-shadow: 0 0 10px rgba(0, 243, 255, 0.4);
    }
    .chunk-btn.selected {
        background: #00f3ff;
        color: #05050a;
        border-color: #00f3ff;
        transform: scale(1.05);
        box-shadow: 0 0 15px rgba(0, 243, 255, 0.8);
    }
    .puzzle-panel.solved .chunk-btn {
        border-color: #00ff88;
        color: #00ff88;
        cursor: default;
    }
    .decoder-box {
        background: #04080f;
        border: 1px dashed rgba(0, 243, 255, 0.35);
        border-radius: 6px;
        padding: 10px;
        font-family: 'Courier New', Courier, monospace;
        font-size: 13px;
        color: #80deea;
        word-break: break-all;
    }
    .video-link-btn {
        display: none;
        margin-top: 14px;
        padding: 10px 18px;
        background: #00ff88;
        color: #05050a;
        font-weight: bold;
        text-decoration: none;
        border-radius: 6px;
        text-transform: uppercase;
        font-size: 13px;
        letter-spacing: 1px;
        box-shadow: 0 0 15px rgba(0, 255, 136, 0.6);
    }
    .btn {
        display: inline-block;
        width: 90%;
        padding: 12px;
        margin-top: 12px;
        background: transparent;
        color: #00f3ff;
        border: 2px solid #00f3ff;
        border-radius: 6px;
        cursor: pointer;
        font-size: 15px;
        font-weight: bold;
        text-transform: uppercase;
        letter-spacing: 1px;
        text-decoration: none;
        box-shadow: 0 0 10px rgba(0, 243, 255, 0.3);
        transition: 0.3s;
        box-sizing: border-box;
    }
    .btn:hover {
        background: #00f3ff;
        color: #05050a;
        box-shadow: 0 0 25px rgba(0, 243, 255, 0.8);
    }
    .btn-secondary {
        border-color: #0088cc;
        color: #5bc0de;
        font-size: 13px;
        padding: 9px;
        margin-top: 10px;
    }
    .error {
        color: #ff2a6d;
        text-shadow: 0 0 8px rgba(255, 42, 109, 0.6);
        font-size: 14px;
        margin-bottom: 10px;
    }
    .counter {
        font-size: 18px;
        font-weight: bold;
        margin: 20px 0 15px 0;
        padding: 12px;
        border: 1px dashed #00f3ff;
        border-radius: 8px;
        color: #ffffff;
        text-shadow: 0 0 10px #00f3ff;
        background: rgba(0, 243, 255, 0.05);
    }
    .winners-list {
        text-align: left;
        margin-top: 15px;
        max-height: 200px;
        overflow-y: auto;
        border-top: 1px solid rgba(0, 243, 255, 0.3);
        padding-top: 12px;
    }
    .winners-title {
        font-size: 13px;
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
"""

LOGIN_HTML = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Level 1 - System Access</title>
    <style>{BASE_STYLE}</style>
</head>
<body>
    <div class="card">
        <h2>Level 1: Access</h2>
        {{% if error %}}<p class="error">{{{{ error }}}}</p>{{% endif %}}
        <form method="POST">
            <input type="text" name="name" placeholder="Your Name" value="{{{{ saved_name }}}}" required autocomplete="off">
            <input type="text" name="login" placeholder="Login" required autocomplete="off">
            <p class="hint">Hint: Caesar was, is, and always will be</p>
            <input type="password" name="password" placeholder="Password" required>
            <button type="submit" class="btn">Submit</button>
        </form>
    </div>
</body>
</html>
"""

SUCCESS_HTML = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Level 1 Cleared</title>
    <style>{BASE_STYLE}</style>
</head>
<body>
    <div class="card">
        <h1>Congratulations, {{{{ user_name }}}}! 🎉</h1>
        <p>Level 1 breached. Reassemble the corrupted Base64 stream to unlock the next clue:</p>
        
        <div class="puzzle-panel" id="puzzle-panel">
            <div class="puzzle-label" id="puzzle-status">Corrupted Base64 Stream</div>
            <div class="puzzle-sub">Tap two blocks to swap their positions</div>
            <div class="chunks-grid" id="chunks-grid"></div>
            <div class="decoder-box">
                <span style="color:#4a7c9b;">LIVE DECODE:</span> <span id="decoded-output">...</span>
            </div>
            <a href="#" target="_blank" class="video-link-btn" id="video-btn">Open Decoded Link &rarr;</a>
        </div>

        <a href="/level2" class="btn">Enter Secret Word from Video &rarr;</a>

        <div class="counter">Level 1 Solvers: {{{{ winners|length }}}}</div>
        
        <div class="winners-list">
            <div class="winners-title">Level 1 Hall of Fame</div>
            {{% for w in winners %}}
                <div class="winner-item">
                    <span><strong>#{{{{ loop.index }}}}</strong> {{{{ w[0] }}}}</span>
                    <span class="winner-time">{{{{ w[1] }}}}</span>
                </div>
            {{% endfor %}}
        </div>

        <a href="/success" class="btn btn-secondary">Refresh List</a>
    </div>

    <script>
        const targetB64 = "{{{{ encoded_url }}}}";
        const partLen = Math.ceil(targetB64.length / 4);
        const correctParts = [
            targetB64.slice(0, partLen),
            targetB64.slice(partLen, partLen * 2),
            targetB64.slice(partLen * 2, partLen * 3),targetB64.slice(partLen * 3)
     targetB64.slice(partLen * 3)
        ];

        // Перемешиваем части гарантированно неправильно при старте
        let currentParts = [correctParts[2], correctParts[0], correctParts[3], correctParts[1]];
        let selectedIndex = null;
        let isSolved = false;

        function safeDecode(b64) {{
            try {{
                return atob(b64);
            }} catch (e) {{
                return "[CORRUPTED DATA STREAM]";
            }}
        }}

        function renderPuzzle() {{
            const grid = document.getElementById('chunks-grid');
            grid.innerHTML = '';

            currentParts.forEach((part, idx) => {{
                const btn = document.createElement('button');
                btn.type = 'button';
                btn.className = 'chunk-btn' + (selectedIndex === idx ? ' selected' : '');
                btn.innerText = part;
                btn.onclick = () => handleChunkClick(idx);
                grid.appendChild(btn);
            }});

            const combined = currentParts.join('');
            const decoded = safeDecode(combined);
            document.getElementById('decoded-output').innerText = decoded;

            if (combined === targetB64) {{
                isSolved = true;
                document.getElementById('puzzle-panel').classList.add('solved');
                const status = document.getElementById('puzzle-status');
                status.innerText = 'Signal Restored!';
                status.style.color = '#00ff88';
                const linkBtn = document.getElementById('video-btn');
                linkBtn.href = decoded;
                linkBtn.style.display = 'inline-block';
            }}
        }}

        function handleChunkClick(idx) {{
            if (isSolved) return;
            if (selectedIndex === null) {{
                selectedIndex = idx;
            }} else {{
                const temp = currentParts[selectedIndex];
                currentParts[selectedIndex] = currentParts[idx];
                currentParts[idx] = temp;
                selectedIndex = null;
            }}
            renderPuzzle();
        }}

        renderPuzzle();
    </script>
</body>
</html>
"""

LEVEL2_HTML = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Level 2 - Final Key</title>
    <style>{BASE_STYLE}</style>
</head>
<body>
    <div class="card">
        <h2>Level 2: Final Key</h2>
        <p>Agent <strong>{{{{ user_name }}}}</strong>, enter the secret word hidden in the video:</p>
        <p class="hint">Hint: Watch closely and listen carefully.</p>
        {{% if error %}}<p class="error">{{{{ error }}}}</p>{{% endif %}}
        
        <form method="POST">
            <input type="text" name="answer" placeholder="Enter secret key" required autocomplete="off">
            <button type="submit" class="btn">Unlock</button>
        </form>
        <a href="/success" class="btn btn-secondary">&larr; Back to Base64 Puzzle</a>
    </div>
</body>
</html>
"""

FINAL_HTML = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>System Mastered!</title>
    <style>{BASE_STYLE}</style>
</head>
<body>
    <div class="card">
        <h1>Mastermind, {{{{ user_name }}}}! 🏆</h1>
        <p>You solved the Base64 cipher, decoded the video, and breached the entire system.</p>
        <div class="counter">Total Masters: {{{{ winners|length }}}}</div>
        
        <div class="winners-list">
            <div class="winners-title">Final Hall of Fame</div>
            {{% for w in winners %}}
                <div class="winner-item">
                    <span><strong>#{{{{ loop.index }}}}</strong> {{{{ w[0] }}}}</span>
                    <span class="winner-time">{{{{ w[1] }}}}</span>
                </div>
            {{% endfor %}}
        </div>

        <a href="/final" class="btn btn-secondary">Refresh List</a>
        <a href="/success" class="btn btn-secondary">View Level 1 &amp; Puzzle</a>
    </div>
</body>
</html>
"""

@app.route('/', methods=['GET', 'POST'])
def index():
    if session.get('solved_l2'):
        return redirect(url_for('final'))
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
            
    encoded_url = base64.b64encode(VIDEO_URL.encode('utf-8')).decode('utf-8')
        
    return render_template_string(
        SUCCESS_HTML,
        winners=winners,
        user_name=session.get('user_name', 'Agent'),
        encoded_url=encoded_url
    )

@app.route('/level2', methods=['GET', 'POST'])
def level2():
    if not session.get('solved'):
        return redirect(url_for('index'))
    if session.get('solved_l2'):
        return redirect(url_for('final'))

    error = None
    user_name = session.get('user_name', 'Agent')

    if request.method == 'POST':
        answer = request.form.get('answer', '').strip()
        if answer.lower() == LEVEL2_ANSWER.lower():
            now = datetime.now().strftime('%Y-%m-%d %H:%M')
            with get_db_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute('INSERT INTO winners_level2 (name, solved_at) VALUES (%s, %s)', (user_name, now))
                conn.commit()
            session['solved_l2'] = True
            return redirect(url_for('final'))
        else:
            error = 'Wrong secret word. Watch the video carefully and try again!'

    return render_template_string(LEVEL2_HTML, user_name=user_name, error=error)

@app.route('/final')
def final():
    if not session.get('solved_l2'):
        return redirect(url_for('level2'))
        
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute('SELECT name, solved_at FROM winners_level2 ORDER BY id ASC')
            winners = cur.fetchall()
        
    return render_template_string(FINAL_HTML, winners=winners, user_name=session.get('user_name', 'Agent'))

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
