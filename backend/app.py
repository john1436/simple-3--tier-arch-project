from flask import Flask, request, jsonify
from flask_cors import CORS
import psycopg2
import os
import time

app = Flask(__name__)
CORS(app)

def get_db():
    return psycopg2.connect(
        host=os.getenv("DB_HOST"),
        database=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    )

# 🔥 CREATE TABLE ON STARTUP
def init_db():
    while True:
        try:
            conn = get_db()
            cur = conn.cursor()
            cur.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id SERIAL PRIMARY KEY,
                    name TEXT
                );
            """)
            conn.commit()
            cur.close()
            conn.close()
            print("✅ Database initialized")
            break
        except Exception as e:
            print("⏳ Waiting for DB...", e)
            time.sleep(2)

init_db()

@app.route("/submit", methods=["POST"])
def submit():
    name = request.json["name"]
    conn = get_db()
    cur = conn.cursor()
    cur.execute("INSERT INTO users (name) VALUES (%s);", (name,))
    conn.commit()
    cur.close()
    conn.close()
    return jsonify({"status": "saved"})

@app.route("/fetch", methods=["GET"])
def fetch():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT name FROM users;")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return jsonify([r[0] for r in rows])

app.run(host="0.0.0.0", port=5000)

