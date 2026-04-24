from flask import Flask, request, jsonify, session, render_template
import sqlite3

app = Flask(__name__)
app.secret_key = "secret123"  # change later

DB = "solarserve.db"


# ---------- HOME ----------
@app.route("/")
def home():
    return render_template("index.html")


# ---------- DB INIT ----------
def init_db():
    conn = sqlite3.connect(DB)
    cur = conn.cursor()

    # BOOKINGS TABLE
    cur.execute("""
    CREATE TABLE IF NOT EXISTS bookings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        phone TEXT,
        service TEXT,
        date TEXT,
        status TEXT,
        amount INTEGER
    )
    """)

    # REVIEWS TABLE
    cur.execute("""
    CREATE TABLE IF NOT EXISTS reviews (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        booking_id TEXT,
        technician TEXT,
        service TEXT,
        rating INTEGER,
        comment TEXT,
        created_at TEXT
    )
    """)

    conn.commit()
    conn.close()


init_db()


# ---------- AUTH ----------
@app.route("/login", methods=["POST"])
def login():
    data = request.json
    if data["email"] == "admin@solarserve.in" and data["password"] == "password":
        session["user"] = "admin"
        return jsonify({"success": True})
    return jsonify({"success": False}), 401


@app.route("/logout")
def logout():
    session.clear()
    return jsonify({"success": True})


# ---------- BOOKINGS ----------
@app.route("/bookings", methods=["GET"])
def get_bookings():
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute("SELECT * FROM bookings ORDER BY id DESC")
    rows = cur.fetchall()
    conn.close()

    data = []
    for r in rows:
        data.append({
            "id": r[0],
            "name": r[1],
            "phone": r[2],
            "service": r[3],
            "date": r[4],
            "status": r[5],
            "amount": r[6]
        })

    return jsonify(data)


@app.route("/bookings", methods=["POST"])
def add_booking():
    data = request.json

    conn = sqlite3.connect(DB)
    cur = conn.cursor()

    cur.execute("""
    INSERT INTO bookings (name, phone, service, date, status, amount)
    VALUES (?, ?, ?, ?, ?, ?)
    """, (
        data["name"],
        data["phone"],
        data["service"],
        data["date"],
        "pending",
        data.get("amount", 0)
    ))

    conn.commit()
    conn.close()

    return jsonify({"success": True})


@app.route("/bookings/<int:id>", methods=["PUT"])
def update_booking(id):
    data = request.json

    conn = sqlite3.connect(DB)
    cur = conn.cursor()

    cur.execute("UPDATE bookings SET status=? WHERE id=?", (data["status"], id))

    conn.commit()
    conn.close()

    return jsonify({"success": True})


# ---------- REVIEWS ----------
@app.route("/reviews", methods=["POST"])
def add_review():
    data = request.json

    conn = sqlite3.connect(DB)
    cur = conn.cursor()

    cur.execute("""
    INSERT INTO reviews (name, booking_id, technician, service, rating, comment, created_at)
    VALUES (?, ?, ?, ?, ?, ?, datetime('now'))
    """, (
        data["name"],
        data.get("booking_id", ""),
        data.get("technician", ""),
        data.get("service", ""),
        data.get("rating", 0),
        data.get("comment", "")
    ))

    conn.commit()
    conn.close()

    return jsonify({"success": True})


@app.route("/reviews", methods=["GET"])
def get_reviews():
    conn = sqlite3.connect(DB)
    cur = conn.cursor()

    cur.execute("SELECT * FROM reviews ORDER BY id DESC")
    rows = cur.fetchall()
    conn.close()

    data = []
    for r in rows:
        data.append({
            "id": r[0],
            "name": r[1],
            "booking_id": r[2],
            "technician": r[3],
            "service": r[4],
            "rating": r[5],
            "comment": r[6],
            "created_at": r[7]
        })

    return jsonify(data)


# ---------- DASHBOARD ----------
@app.route("/stats")
def stats():
    conn = sqlite3.connect(DB)
    cur = conn.cursor()

    cur.execute("SELECT COUNT(*) FROM bookings")
    total = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM bookings WHERE status='completed'")
    completed = cur.fetchone()[0]

    cur.execute("SELECT SUM(amount) FROM bookings")
    revenue = cur.fetchone()[0] or 0

    conn.close()

    return jsonify({
        "total": total,
        "completed": completed,
        "revenue": revenue
    })


# ---------- RUN ----------
if __name__ == "__main__":
    app.run()