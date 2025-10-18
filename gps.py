import sqlite3
import json
from flask import Flask, request
app = Flask(__name__)

def connect_to_db():
    conn = sqlite3.connect('fleet.db')
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/ingest', methods=["POST"])
def index():
    conn = connect_to_db()