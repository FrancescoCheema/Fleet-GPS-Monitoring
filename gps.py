import sqlite3
from flask import Flask, request, jsonify

@app.route('/ingest', methods=["POST"])
def extract_values():
    conn = sqlite3.connect('db.py')
