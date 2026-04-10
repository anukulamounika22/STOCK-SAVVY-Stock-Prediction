import os
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, flash, session
import pandas as pd
from werkzeug.utils import secure_filename
from sklearn.linear_model import LinearRegression

app = Flask(__name__)
app.secret_key = "secret123"

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

data_file = None


# ---------------- DATABASE CONNECTION ----------------

def get_db_connection():
    conn = sqlite3.connect("users.db")
    conn.row_factory = sqlite3.Row
    return conn


# ---------------- DATABASE TABLES ----------------

def init_db():

    conn = get_db_connection()
    cursor = conn.cursor()

    # Users table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT
    )
    """)

    # Uploaded datasets table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS datasets(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        filename TEXT,
        upload_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    conn.commit()
    conn.close()

init_db()


# ---------------- HOME ----------------

@app.route("/")
def home():
    return render_template("home.html")


# ---------------- LOGIN ----------------

@app.route("/login", methods=["GET","POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE username=? AND password=?",
            (username,password)
        )

        user = cursor.fetchone()
        conn.close()

        if user:
            session["user"] = username
            return redirect(url_for("upload"))
        else:
            flash("Invalid username or password")

    return render_template("login.html")


# ---------------- SIGNUP ----------------

@app.route("/signup", methods=["GET","POST"])
def signup():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        conn = get_db_connection()
        cursor = conn.cursor()

        try:
            cursor.execute(
                "INSERT INTO users(username,password) VALUES (?,?)",
                (username,password)
            )
            conn.commit()
            flash("Signup successful! Please login.")
            return redirect(url_for("login"))

        except:
            flash("User already exists!")

        conn.close()

    return render_template("signup.html")


# ---------------- UPLOAD DATASET ----------------

@app.route("/upload", methods=["GET","POST"])
def upload():

    global data_file
    table = None

    if request.method == "POST":

        file = request.files["file"]

        if file:

            filename = secure_filename(file.filename)
            filepath = os.path.join(UPLOAD_FOLDER, filename)
            file.save(filepath)

            data_file = filepath

            # store filename in database
            conn = get_db_connection()
            cursor = conn.cursor()

            cursor.execute(
                "INSERT INTO datasets(filename) VALUES (?)",
                (filename,)
            )

            conn.commit()
            conn.close()

            df = pd.read_csv(filepath)
            table = df.head().to_html(classes="table table-bordered")

            flash("Dataset uploaded successfully")

    return render_template("upload.html", table=table)


# ---------------- TRAIN MODEL ----------------

@app.route("/train")
def train():

    global data_file

    if not data_file:
        flash("Upload dataset first")
        return redirect(url_for("upload"))

    df = pd.read_csv(data_file)

    X = df[['Open']]
    y = df['Close']

    model = LinearRegression()
    model.fit(X,y)

    score = model.score(X,y)

    return render_template("result.html", accuracy=score)


# ---------------- INDEX ----------------

@app.route("/index")
def index():
    return render_template("index.html")


# ---------------- LOGOUT ----------------

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

#-----------------CHAT ------------------
@app.route("/chat")
def chat():
    return render_template("chat.html")


if __name__ == "__main__":
    app.run(debug=True)