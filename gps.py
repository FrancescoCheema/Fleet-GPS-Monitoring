import sqlite3
import json
from flask import Flask, request, jsonify

app = Flask(__name__)

@app.route('/ingest', methods=["POST"])
def ingest():
    try:
        conn = sqlite3.connect('data/fleet.db')
        print("Connected successfully to database.")
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM POSITIONS")
        data = cursor.fetchall()
        return json.dumps(data)

    
    except Exception as e:
        print(f"Connection to database failed: {e}")