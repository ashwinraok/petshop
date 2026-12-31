import os
from flask import Flask, request, jsonify
import mysql.connector

app = Flask(__name__)

@app.route("/")
def health():
    return "Backend is running!"

@app.route("/contact", methods=["POST"])
def contact():
    data = request.get_json(silent=True) or {}
    values = [str(data.get(k, "")).strip() for k in ("name", "number", "email", "message")]
    if not all(values):
        return jsonify(error="All fields are required"), 400
    db = mysql.connector.connect(
        host="mysql-service", user="petshop",
        password=os.environ["DB_PASSWORD"], database="appdb")
    try:
        cursor = db.cursor()
        cursor.execute("INSERT INTO messages (name, number, email, message) "
                       "VALUES (%s, %s, %s, %s)", values)
        db.commit()
    finally:
        db.close()
    return jsonify(status="success")
