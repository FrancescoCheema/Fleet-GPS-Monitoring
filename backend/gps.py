import os
import sqlite3
import requests
import time
import threading
import random
from flask import Flask, request, jsonify, Response
from dotenv import load_dotenv
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST, Counter, Gauge
from functools import wraps

#load environment variables from .env
load_dotenv()

#MapTiler key used by the tile proxy
MAPTILER_KEY = os.getenv("MAPTILER_KEY")
if not MAPTILER_KEY:
    raise RuntimeError("MAPTILER_KEY not set")

API_KEY = os.environ.get("API_KEY")

if not API_KEY:
    raise RuntimeError("API_KEY not set")

def require_api_key(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        provided_key = request.headers.get("X-API-Key")

        if provided_key != API_KEY:
            return jsonify({"error": "Unathorized"}), 401
        
        return func(*args, **kwargs)
    
    return wrapper

app = Flask(__name__)

ingest_requests_total = Counter(
    "gps_ingest_requests_total",
    "Total number of GPS ingest requests"
)

positions_inserted_total = Counter(
    "gps_positions_inserted_total",
    "Total number of GPS positions inserted"
)

latest_requests_total = Counter(
    "gps_latest_requests_total",
    "Total number of latest position requests"
)

active_vehicles = Gauge(
    "gps_active_vehicles",
    "Number of active vehicles returned by latest endpoint"
)

#SQLite database path
DB_PATH = os.getenv("DB_PATH", "fleet.db")


#create a database connection
def get_db():
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        return conn
    except Exception as e:
        print(f"Database connection failed: {e}")
        return None


#Create tables if they don't already exist
def init_db():
    conn = get_db()

    if conn is None:
        raise RuntimeError("Database initialization failed")

    try:
        cursor = conn.cursor()

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS POSITIONS (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            car_id TEXT NOT NULL,
            lat REAL NOT NULL,
            lon REAL NOT NULL,
            speed REAL NOT NULL,
            ts REAL NOT NULL
        )
        """)

        conn.commit()

    finally:
        conn.close()


#Insert GPS position into the database
def insert_position(car_id, lat, lon, speed):
    conn = get_db()

    if conn is None:
        raise RuntimeError("Database connection failed")

    try:
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO POSITIONS
            (car_id, lat, lon, speed, ts)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                car_id,
                lat,
                lon,
                speed,
                time.time()
            )
        )

        conn.commit()

    finally:
        conn.close()


#fleet simulation for tracking movements
def simulate_fleet():
    vehicles = {
        "car1": {"lat": 49.2827, "lon": -123.1207},
        "car2": {"lat": 49.2463, "lon": -123.1162},
        "car3": {"lat": 49.1913, "lon": -122.8490},
    }

    while True:

        for car_id, vehicle in vehicles.items():

            vehicle["lat"] += random.uniform(-0.001, 0.001)
            vehicle["lon"] += random.uniform(-0.001, 0.001)

            speed = random.randint(20, 80)

            try:
                insert_position(
                    car_id,
                    round(vehicle["lat"], 6),
                    round(vehicle["lon"], 6),
                    speed
                )
            except Exception as e:
                print(f"Simulator error: {e}")

        time.sleep(10)


#receiving gps updates from vehicles
@app.route("/ingest", methods=["POST"])
@require_api_key #require api key to access ingest
def ingest():
    ingest_requests_total.inc()

    data = request.get_json()

    if not data:
        return jsonify({"error": "Invalid JSON"}), 400

    try:
        car_id = str(data["car_id"])
        lat = float(data["lat"])
        lon = float(data["lon"])
        speed = float(data["speed"])

    except (KeyError, TypeError, ValueError):
        return jsonify({
            "error": "car_id, lat, lon and speed are required"
        }), 400

    if not (-90 <= lat <= 90):
        return jsonify({"error": "lat out of range"}), 400

    if not (-180 <= lon <= 180):
        return jsonify({"error": "lon out of range"}), 400

    if not (0 <= speed <= 200):
        return jsonify({"error": "speed out of range"}), 400

    try:
        insert_position(car_id, lat, lon, speed)
        positions_inserted_total.inc()

        return jsonify({
            "status": "ok"
        }), 200

    except Exception as e:
        print(f"Internal error: {e}")

        return jsonify({
            "error": "Internal server error"
        }), 500


#return the latest position for each vehicle
@app.route("/latest", methods=["GET"])
def latest_rows():
    latest_requests_total.inc()

    conn = get_db()

    if conn is None:
        return jsonify({
            "error": "database connection failed"
        }), 500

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
        ON p.car_id = m.car_id
        AND p.ts = m.max_ts
        ORDER BY p.ts DESC
        """)

        data = [dict(row) for row in cursor.fetchall()]
        active_vehicles.set(len(data))

        return jsonify(data), 200

    except Exception as e:
        print(f"Internal error: {e}")

        return jsonify({
            "error": "Internal server error"
        }), 500

    finally:
        conn.close()


#Simple landing endpoint
@app.route("/")
def index():
    return {
        "service": "gps-backend",
        "status": "running"
    }


#for Kubernetes readiness and liveness probes
@app.route("/health")
def health():
    return {"status": "ok"}, 200

#generate prometheus metrics
@app.route("/metrics")
def prometheus_metrics():
    return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)

#Proxy map tiles so the API key stays on the server
@app.route("/tiles/<int:z>/<int:x>/<int:y>.png")
def tiles(z, x, y):

    tile_url = (
        f"https://api.maptiler.com/maps/streets-v2/"
        f"{z}/{x}/{y}.png?key={MAPTILER_KEY}"
    )

    r = requests.get(tile_url, stream=True)

    if r.status_code != 200:
        return Response(
            f"Upstream error {r.status_code}",
            status=502
        )

    return Response(
        r.content,
        content_type="image/png"
    )


init_db()

#enabling fleet simulation for gps tracking
if os.getenv("ENABLE_SIMULATOR", "true").lower() == "true":
    simulator_thread = threading.Thread(
        target=simulate_fleet,
        daemon=True
    )
    simulator_thread.start()


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False
    )