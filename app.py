from flask import Flask, request, jsonify
import sqlite3
from models import create_tables
from utils import equal_split, exact_split, percent_split

app = Flask(__name__)
create_tables()

def get_db():
    return sqlite3.connect("database.db")

@app.route("/users", methods=["POST"])
def create_user():
    data = request.json
    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO users (name, email) VALUES (?, ?)",
        (data["name"], data["email"])
    )
    conn.commit()
    conn.close()
    return jsonify({"message": "User created"})

@app.route("/groups", methods=["POST"])
def create_group():
    data = request.json
    conn = get_db()
    cur = conn.cursor()
    cur.execute("INSERT INTO groups (name) VALUES (?)", (data["name"],))
    group_id = cur.lastrowid

    for user_id in data["members"]:
        cur.execute(
            "INSERT INTO group_members VALUES (?, ?)",
            (group_id, user_id)
        )

    conn.commit()
    conn.close()
    return jsonify({"message": "Group created", "group_id": group_id})

@app.route("/expenses", methods=["POST"])
def add_expense():
    data = request.json

    if data["split_type"] == "EQUAL":
        splits = equal_split(data["amount"], data["users"])
    elif data["split_type"] == "EXACT":
        splits = exact_split(data["splits"])
    else:
        splits = percent_split(data["amount"], data["splits"])

    conn = get_db()
    cur = conn.cursor()

    for user, amt in splits.items():
        if user != data["paid_by"]:
            cur.execute(
                "INSERT INTO balances VALUES (?, ?, ?)",
                (user, data["paid_by"], amt)
            )

    conn.commit()
    conn.close()
    return jsonify({"message": "Expense added"})

@app.route("/balances/<int:user_id>")
def get_balance(user_id):
    conn = get_db()
    cur = conn.cursor()

    cur.execute(
        "SELECT to_user, amount FROM balances WHERE from_user=?",
        (user_id,)
    )
    owes = cur.fetchall()

    cur.execute(
        "SELECT from_user, amount FROM balances WHERE to_user=?",
        (user_id,)
    )
    owed = cur.fetchall()

    conn.close()
    return jsonify({
        "you_owe": owes,
        "others_owe_you": owed})

@app.route("/")
def home():
    return {"status": "Expense Sharing Backend is running"}


# 🔴 THIS IS REQUIRED
if __name__ == "__main__":
    app.run(debug=True)
