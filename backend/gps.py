import os
import sqlite3
import json
import requests
from flask import Flask, request, jsonify, render_template, Response
import time
from dotenv import load_dotenv

load_dotenv()

# read the secret MapTiler key from environment
MAPTILER_KEY = os.getenv("MAPTILER_KEY")
if not MAPTILER_KEY:
    raise RuntimeError("MAPTILER_KEY not found in .env")


app = Flask(__name__)


#connection set up to database
DB_PATH = os.getenv("DB_PATH", "fleet.db")

def get_db():
    try:
        conn = sqlite3.connect(DB_PATH)
        print(f"Connected successfully to database: {DB_PATH}")
        conn.row_factory = sqlite3.Row
        return conn

    except Exception as e:
        print(f"Connection to database failed: {e}")
        return None


#this route receives json from the client, and inserts values to the POSITIONS table
@app.route("/ingest", methods=["POST"])
def ingest():
    data = request.get_json()
    if not data:
        return jsonify({"error": "Invalid JSON"}), 400
    
    try:
        car_id = str(data["car_id"])
        lat = float(data["lat"])
        lon = float(data["lon"])
        speed = float(data["speed"])
    except (KeyError, TypeError, ValueError):
        return jsonify({"error": "car_id, lat, lon, speed required and must be valid types"}), 400
        
    if not (-90 <= lat <= 90):
        return jsonify({"error": "lat out of range"}), 400
    if not (-180 <= lon <= 180):
        return jsonify({"error": "lon out of range"}), 400
    if not (0 <= speed <= 200):
        return jsonify({"error": "speed out of range"}), 400
    
    ts = time.time()

    conn = get_db()
    try:
        cursor = conn.cursor()
        cursor.execute(
        "INSERT INTO POSITIONS (car_id, lat, lon, speed, ts) VALUES (?, ?, ?, ?, ?)",
        (car_id, lat, lon, speed, ts)
        )
        conn.commit()
        return jsonify({"status": "ok"}), 200
    
    except Exception as e:
        conn.rollback()
        return jsonify({"error":  "db error: " + str(e)}), 500
    
    finally:
        if conn:
            conn.close()

@app.route("/latest", methods=["GET"])
def latest_rows():
    conn = get_db()
    if conn is None:
        return jsonify({"error" : "database connection failed."}), 500
    try:
        cursor = conn.cursor()
        cursor.execute("""
        SELECT p.car_id, p.lat, p.lon, p.speed, p.ts
        FROM POSITIONS p
        JOIN (
            SELECT car_id, MAX(ts) AS max_ts
            FROM POSITIONS
            GROUP BY car_id
        ) m 
        ON p.car_id = m.car_id AND p.ts = m.max_ts
        ORDER BY p.ts DESC;
        """)
        data = [dict(row) for row in cursor.fetchall()]
        return jsonify(data), 200

    except Exception as e:
        conn.rollback()
        return jsonify({"error": "db error: " + str(e)})
    finally:
        conn.close()

# main page that serves map.html
@app.route("/")
def index():
    return {"service": "gps-backend", "status": "running"}

@app.route("/health")
def health():
    return {"status": "ok"}, 200

# browser never sees MAPTILER_KEY
@app.route("/tiles/<int:z>/<int:x>/<int:y>.png")
def tiles(z, x, y):
    tile_url = (
        f"https://api.maptiler.com/maps/streets-v2/{z}/{x}/{y}.png"
        f"?key={MAPTILER_KEY}"
    )

    r = requests.get(tile_url, stream=True)
    if r.status_code != 200:
        return Response(f"Upstream error {r.status_code}", status=502)

    return Response(r.content, content_type="image/png")

if __name__ == "__main__":
    get_db()
    app.run(host="0.0.0.0", port=5000, debug=True)