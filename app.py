from flask import Flask, render_template, request, redirect, url_for, session, jsonify
import sqlite3
import requests

app = Flask(__name__)
app.secret_key = "secret123"

# DB Setup
def init_db():
    conn = sqlite3.connect("users.db")
    cur = conn.cursor()
    cur.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, username TEXT, password TEXT)")
    conn.commit()
    conn.close()

init_db()

# INDEX PAGE
@app.route("/")
def index():
    return render_template("index.html")

# HOME (Protected)
@app.route("/home")
def home():
    if "user" not in session:
        return redirect(url_for("login"))
    return render_template("home.html", user=session["user"])

# REGISTER
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        user = request.form["username"]
        pwd = request.form["password"]

        conn = sqlite3.connect("users.db")
        cur = conn.cursor()
        cur.execute("INSERT INTO users (username, password) VALUES (?, ?)", (user, pwd))
        conn.commit()
        conn.close()

        return redirect(url_for("login"))

    return render_template("register.html")

# LOGIN
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = request.form["username"]
        pwd = request.form["password"]

        conn = sqlite3.connect("users.db")
        cur = conn.cursor()
        cur.execute("SELECT * FROM users WHERE username=? AND password=?", (user, pwd))
        data = cur.fetchone()
        conn.close()

        if data:
            session["user"] = user
            return redirect(url_for("home"))

    return render_template("login.html")

# LOGOUT
@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect(url_for("index"))

# WEBSITE STATUS CHECK API
@app.route("/check", methods=["POST"])
def check():
    url = request.json["url"]

    try:
        response = requests.get(url, timeout=5)
        return jsonify({"status": response.status_code})
    except:
        return jsonify({"status": "Error"})

if __name__ == "__main__":
    app.run(debug=True)