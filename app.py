import os
import requests
from flask import Flask, render_template, Response
from dotenv import load_dotenv

# load .env
load_dotenv()

app = Flask(__name__)

# read the secret MapTiler key from environment
MAPTILER_KEY = os.getenv("MAPTILER_KEY")
if not MAPTILER_KEY:
    raise RuntimeError("MAPTILER_KEY not found in .env")

# main page that serves map.html
@app.route("/")
def index():
    return render_template("map.html")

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

# run server
if __name__ == "__main__":
    print("Starting Flask dev server on http://localhost:5000 ...")
    app.run(host="0.0.0.0", port=5000, debug=True)
