from flask import Flask, request, jsonify
from flask_cors import CORS
from psycopg2 import errors
from database import get_connection

app = Flask(__name__)
CORS(app)

@app.post("/queues")
def create_queue():
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    timeout = data.get("visibility_timeout", 30)

    if not name:
        return jsonify(error="name is required"), 400
    if not isinstance(timeout, int) or timeout < 0:
        return jsonify(error="visibility_timeout must be a non-negative integer"), 400

    conn = get_connection()
    try:
        with conn, conn.cursor() as cur:
            cur.execute(
                """INSERT INTO queues (name, visibility_timeout)
                   VALUES (%s, %s)
                   RETURNING id, name, visibility_timeout, created_at""",
                (name, timeout),
            )
            row = cur.fetchone()
    except errors.UniqueViolation:
        return jsonify(error="queue already exists"), 409
    finally:
        conn.close()

    return jsonify(id=row[0], name=row[1], visibility_timeout=row[2],
                   created_at=row[3].isoformat()), 201

@app.get("/queues")
def list_queues():
    conn = get_connection()
    try:
        with conn, conn.cursor() as cur:
            cur.execute("SELECT id, name, visibility_timeout FROM queues ORDER BY id")
            rows = cur.fetchall()
    finally:
        conn.close()
    return jsonify([{"id": r[0], "name": r[1], "visibility_timeout": r[2]} for r in rows])

@app.post("/queues/<name>/messages")
def send_message(name):
    data = request.get_json(silent=True) or {}
    body = data.get("body")

    if not isinstance(body, str) or not body.strip():
        return jsonify(error="body must be a non-empty string"), 400

    conn = get_connection()
    try:
        with conn, conn.cursor() as cur:
            cur.execute("SELECT id FROM queues WHERE name = %s", (name,))
            q = cur.fetchone()
            if q is None:
                return jsonify(error="queue not found"), 404

            cur.execute(
                """INSERT INTO messages (queue_id, body)
                   VALUES (%s, %s)
                   RETURNING id, created_at""",
                (q[0], body),
            )
            row = cur.fetchone()
    finally:
        conn.close()

    return jsonify(id=row[0], created_at=row[1].isoformat()), 201

if __name__ == "__main__":
    app.run(debug=True)