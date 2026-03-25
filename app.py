from flask import Flask
import subprocess
import sys
import os

app = Flask(__name__)

PYTHON = sys.executable
BASE_DIR = os.path.dirname(os.path.abspath(__file__))


@app.route("/")
def home():
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Object Detection Using Machine Learning</title>
        <style>
            body {
                margin: 0;
                height: 100vh;
                font-family: Arial;
                background: linear-gradient(135deg, #1d2671, #c33764);
                display: flex;
                align-items: center;
                justify-content: center;
                color: white;
            }
            .container {
                background: rgba(0,0,0,0.45);
                padding: 40px 60px;
                border-radius: 15px;
                text-align: center;
            }
            button {
                padding: 15px 40px;
                font-size: 20px;
                border-radius: 30px;
                border: none;
                background: linear-gradient(to right, #00c6ff, #0072ff);
                color: white;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>Object Detection Using Machine Learning</h1>
            <p>AI-Powered Vision Assistance for Visually Challenged</p>
            <a href="/run"><button>Run Application</button></a>
        </div>
    </body>
    </html>
    """


@app.route("/run")
def run_app():
    subprocess.Popen([PYTHON, os.path.join(BASE_DIR, "GUI_main.py")])
    return "<h2 style='text-align:center;'>Application Started</h2>"


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
