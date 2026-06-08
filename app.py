from flask import Flask, request, jsonify, render_template
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import time
import threading
import sqlite3
from datetime import datetime

app = Flask(__name__)

# -------------------------
# Email Settings
# -------------------------
SENDER_EMAIL = "patilmohan8111@gmail.com"
SENDER_PASSWORD = "yuhi lurb cjzb axxk"
RECEIVER_EMAIL = "mohanpatil8455@gmail.com"

# -------------------------
# State Variables
# -------------------------
latest_sound = 0.0
high_noise_start = None
email_sent = False
last_email_time = 0
EMAIL_COOLDOWN = 300

# -------------------------
# Database Setup
# -------------------------
def init_db():
    conn = sqlite3.connect('noise_data.db')
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS readings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            db_value REAL,
            status TEXT
        )
    ''')
    conn.commit()
    conn.close()

init_db()

# -------------------------
# Save Reading to DB
# -------------------------
def save_reading(db_value, status):
    conn = sqlite3.connect('noise_data.db')
    c = conn.cursor()
    c.execute('INSERT INTO readings (timestamp, db_value, status) VALUES (?, ?, ?)',
              (datetime.now().strftime('%Y-%m-%d %H:%M:%S'), db_value, status))
    conn.commit()
    conn.close()

# -------------------------
# Send Email Function
# -------------------------
def send_email(db_value):
    try:
        msg = MIMEMultipart()
        msg['From'] = SENDER_EMAIL
        msg['To'] = RECEIVER_EMAIL
        msg['Subject'] = "🚨 High Noise Alert - Smart Classroom"

        body = f"""
        High noise detected in classroom!

        Sound Level : {db_value} dB
        Status      : NOISY
        Time        : {time.strftime('%Y-%m-%d %H:%M:%S')}

        Please take action immediately.

        - Smart Classroom Noise Monitor
        """

        msg.attach(MIMEText(body, 'plain'))

        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        server.sendmail(SENDER_EMAIL, RECEIVER_EMAIL, msg.as_string())
        server.quit()

        print("Email sent successfully!")

    except Exception as e:
        print(f"Email error: {e}")

# -------------------------
# ESP sends data here
# -------------------------
@app.route('/update')
def update():
    global latest_sound, high_noise_start, email_sent, last_email_time

    sound = request.args.get('sound')
    if sound:
        latest_sound = float(sound)

    db = latest_sound

    # Get status
    if db < 45:
        status = "QUIET"
    elif db < 70:
        status = "MODERATE"
    else:
        status = "NOISY"

    # Save to database every reading
    save_reading(db, status)

    if db >= 70:
        if high_noise_start is None:
            high_noise_start = time.time()
        elif time.time() - high_noise_start >= 10 and not email_sent:
            if time.time() - last_email_time >= EMAIL_COOLDOWN:
                threading.Thread(target=send_email, args=(db,)).start()
                email_sent = True
                last_email_time = time.time()
    else:
        high_noise_start = None
        email_sent = False

    return "OK"

# -------------------------
# UI gets data here
# -------------------------
@app.route('/data')
def data():
    db = latest_sound

    if db < 45:
        status = "QUIET"
    elif db < 70:
        status = "MODERATE"
    else:
        status = "NOISY"

    if db <= 35:
        percentage = 0.0
    else:
        percentage = max(0, round(((db - 35) / 35) * 100, 1))

    return jsonify({
        "sound": db,
        "status": status,
        "percentage": percentage
    })

# -------------------------
# Hourly History
# -------------------------

@app.route('/history/hourly')
def hourly():
    conn = sqlite3.connect('noise_data.db')
    c = conn.cursor()
    c.execute('''
        SELECT strftime('%Y-%m-%d %H:00', timestamp) as hour,
               ROUND(AVG(db_value), 1) as avg_db,
               MAX(db_value) as max_db,
               COUNT(*) as count
        FROM readings
        GROUP BY hour
        ORDER BY hour ASC
        LIMIT 48
    ''')
    rows = c.fetchall()
    conn.close()

    result = []
    for row in rows:
        result.append({
            "time": row[0],
            "avg_db": row[1],
            "max_db": row[2],
            "count": row[3]
        })

    return jsonify(result)

# -------------------------
# Daily History
# -------------------------
@app.route('/history/daily')
def daily():
    conn = sqlite3.connect('noise_data.db')
    c = conn.cursor()
    c.execute('''
        SELECT strftime('%Y-%m-%d', timestamp) as day,
               ROUND(AVG(db_value), 1) as avg_db,
               MAX(db_value) as max_db,
               COUNT(*) as count
        FROM readings
        GROUP BY day
        ORDER BY day ASC
        LIMIT 30
    ''')
    rows = c.fetchall()
    conn.close()

    result = []
    for row in rows:
        result.append({
            "date": row[0],
            "avg_db": row[1],
            "max_db": row[2],
            "count": row[3]
        })

    return jsonify(result)

# -------------------------
# UI page
# -------------------------
@app.route('/')
def home():
    return render_template("index.html")


@app.route('/history')
def history():
    return render_template("history.html")
# -------------------------
# Start server
# -------------------------

@app.route('/recent')
def recent():
    conn = sqlite3.connect('noise_data.db')
    c = conn.cursor()
    c.execute('''
        SELECT timestamp, db_value 
        FROM readings 
        ORDER BY timestamp DESC 
        LIMIT 30
    ''')
    rows = c.fetchall()
    conn.close()

    result = []
    for row in reversed(rows):
        result.append({
            "time": row[0],
            "db": row[1]
        })
    return jsonify(result)
app.run(host='0.0.0.0', port=5000, debug=True)