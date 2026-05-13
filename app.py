from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "mysecretkey"


# ---------------- DB INIT ----------------
def init_db():
    conn = sqlite3.connect("notes.db")
    cursor = conn.cursor()

    # Users table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)

    # Notes table (linked to user)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            content TEXT NOT NULL,
            user_id INTEGER,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    """)

    conn.commit()
    conn.close()


# ---------------- REGISTER PAGE  ----------------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect("notes.db")
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO users (username, password) VALUES (?, ?)", (username, password)
        )

        conn.commit()
        conn.close()

        return redirect("/login")

    return render_template("register.html")


# ---------------- LOGIN PAGE ----------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect("notes.db")
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE username=? AND password=?", (username, password)
        )

        user = cursor.fetchone()
        conn.close()

        if user:
            session["user_id"] = user[0]
            session["username"] = user[1]

            return redirect("/")
        else:
            return "Invalid login"

    return render_template("login.html")


# ---------------- PROTECT HOME PAGE ----------------
@app.route("/")
def home():
    if "user_id" not in session:
        return redirect("/login")

    conn = sqlite3.connect("notes.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM notes WHERE user_id=?", (session["user_id"],))

    notes = cursor.fetchall()
    conn.close()

    return render_template("index.html", notes=notes)


# ---------------- ADD ----------------
@app.route("/add", methods=["POST"])
def add():
    if "user_id" not in session:
        return redirect("/login")

    note = request.form["note"]

    conn = sqlite3.connect("notes.db")
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO notes (content, user_id) VALUES (?, ?)", (note, session["user_id"])
    )

    conn.commit()
    conn.close()

    return redirect("/")


init_db()


# ---------------- EDIT PAGE ----------------
@app.route("/edit/<int:id>")
def edit_page(id):
    conn = sqlite3.connect("notes.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM notes WHERE id=?", (id,))
    note = cursor.fetchone()

    conn.close()

    return render_template("edit.html", note=note)


# ---------------- UPDATE ----------------
@app.route("/update/<int:id>", methods=["POST"])
def update(id):
    updated_note = request.form["note"]

    conn = sqlite3.connect("notes.db")
    cursor = conn.cursor()

    cursor.execute("UPDATE notes SET content=? WHERE id=?", (updated_note, id))

    conn.commit()
    conn.close()

    return redirect("/")


# ---------------- DELETE ----------------
@app.route("/delete/<int:id>")
def delete(id):
    conn = sqlite3.connect("notes.db")
    cursor = conn.cursor()

    cursor.execute("DELETE FROM notes WHERE id=?", (id,))

    conn.commit()
    conn.close()

    return redirect("/")


# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():
    session.pop("user_id", None)
    return redirect("/login")


# ---------------- CREATE NOTE PAGE ----------------
@app.route("/create")
def create_page():
    if "user_id" not in session:
        return redirect("/login")

    return render_template("create.html")


# ---------------- RUN APP ----------------
if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000, use_reloader=False)
