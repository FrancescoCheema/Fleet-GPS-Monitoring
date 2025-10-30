from flask import Flask, render_template, Response
import os, requests
from dotenv import load_dotenv
load_dotenv()

app = Flask(__name__)

MAPTILER_KEY = os.getenv("MAPTILER_KEY", "")

@app.route("/")
def index():
    # no key is sent to client this time!
    return render_template("map.html")

@app.route("/tiles/<int:z>/<int:x>/<int:y>.png")
def tiles(z, x, y):
    # Flask fetches the tile from MapTiler using the secret key
    tile_url = f"https://api.maptiler.com/maps/streets-v2/{z}/{x}/{y}.png?key={MAPTILER_KEY}"
    r = requests.get(tile_url, stream=True)
    return Response(r.content, content_type="image/png")
