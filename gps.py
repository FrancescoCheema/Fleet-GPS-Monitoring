import sqlite3
import json
from flask import Flask, request

app = Flask(__name__)

def get_db():
    try:
        conn = sqlite3.connect('data/fleet.db')
        print("Connected successfully to database.")
        conn.row_factory = sqlite3.Row
        return conn

    except Exception as e:
        print(f"Connection to database failed: {e}")

@app.route('/ingest', methods=["POST"])
def ingest():
    data = request.get_json()
    if not data:
        return jsonify({"error": "Invalid JSON"}), 400
    
    try:
        car_id = str(data["car_id"])
        lat = float(data["lat"])
        lon = float(data["lon"])
        speed = float(data["speed"])\
    except (KeyError, TypeError, ValueError):
        return jsonify({"error": "car_id, lat, lon, speed required and must be valid types"}), 400
        conn = get_db()
        cursor = conn.cursor()
        try:
            cursor.execute()
            conn.commit("INSERT INTO POSITIONS (car_id, lat, lon, speed, ts) VALUES ()")
            return {"message": "Data received and inserted successfully"}, 200
        except sqlite3.Error as e:
            conn.rollback()
            return {"error": str(e)}, 500
        finally:
            conn.close()
    return {"error": "Invalid JSON data"}, 400