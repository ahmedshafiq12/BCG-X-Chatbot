"""Web version of the chatbot. Run `python app.py`, then open http://127.0.0.1:5000."""

from pathlib import Path

from flask import Flask, jsonify, render_template, request, send_from_directory

from chatbot import COMPANIES, QUERIES, simple_chatbot

LOGO = "01-bcgx-logo-color-positive-RGB-small.webp"

app = Flask(__name__)


@app.get("/")
def index():
    return render_template("index.html", queries=QUERIES, companies=COMPANIES)


@app.get("/logo")
def logo():
    return send_from_directory(Path(app.root_path) / "imgs", LOGO)


@app.post("/ask")
def ask():
    payload = request.get_json(silent=True)
    query = payload.get("query") if isinstance(payload, dict) else None
    if not isinstance(query, str) or not query.strip():
        return jsonify(error="Send JSON with a non-empty 'query' string."), 400
    return jsonify(answer=simple_chatbot(query))


if __name__ == "__main__":
    app.run()
