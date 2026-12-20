from flask import Flask, jsonify
from database import get_connection

app = Flask(__name__)

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})

@app.route("/health/db", methods=["GET"])
def db_health():
    conn = get_connection()
    conn.close()
    return jsonify({"database": "connected"})

if __name__ == "__main__":
    app.run(debug=True)