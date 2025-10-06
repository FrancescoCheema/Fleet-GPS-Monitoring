from flask import Flask, request

app = Flask(_name_)
app.config["DEBUG"] = True
app.config["APPLICATION_ROOT"] = "/"

@app.route('/', methods=["GET", "POST"])
async def main():
    if request.method == "POST":
        "Get car fleet data from API"
        