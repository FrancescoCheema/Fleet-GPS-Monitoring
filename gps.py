import sqlite3
import json
from flask import Flask, request, jsonify
import time

app = Flask(__name__)

#connection set up to database
def get_db():
    try:
        conn = sqlite3.connect("data/fleet.db")
        print("Connected successfully to database.")
        conn.row_factory = sqlite3.Row
        return conn

    except Exception as e:
        print(f"Connection to database failed: {e}")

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
    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("""
        SELECT p.car_id, p.lat, p.lon, p.speed, p.ts
        FROM POSITIONS p
        JOIN (
            SELECT car_id, MAX(ts) AS max_ts
            FROM POSITIONS
            GROUP BY car_id
        ) m ON p.car_id = m.car_id AND p.ts = m.max_ts
        ORDER BY p.ts DESC;")
        print("Selection successful..""")

        data = [dict(row) for row in cursor.fetchall()]
        return jsonify(data), 200

    except Exception as e:
        conn.rollback()
        return jsonify({"error": "db error: " + str(e)})
    finally:
        conn.close()
    
if __name__ == "__main__":
    app.run(debug=True)