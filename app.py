import os, sqlite3, secrets, time
import smtplib
from email.message import EmailMessage
from flask import Flask, render_template, request, redirect, session
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "kunci-lokal-untuk-latihan")
DB = os.path.join(os.path.dirname(__file__), "users.db")

def kirim_email(tujuan, link):
    pengirim = os.environ.get("argatungoli9@gmail.com")
    sandi = os.environ.get("digitaldunia257@gmail.com")
    if not pengirim or not sandi:
        print(f"Link reset: {link}")
        return
    pesan = EmailMessage()
    pesan["Subject"] = "Reset Password"
    pesan["From"] = pengirim
    pesan["To"] = tujuan
    pesan.set_content(f"Klik link ini untuk reset sandi (berlaku 15 menit):\n{link}")
    try:
        with smtplib.SMTP("smtp.gmail.com", 587) as s:
            s.starttls()
            s.login(pengirim, sandi)
            s.send_message(pesan)
    except Exception as e:
        print("Gagal kirim email:", e)

def query(sql, data=(), semua=False):
    con = sqlite3.connect(DB)
    with con:
        cur = con.execute(sql, data)
        hasil = cur.fetchall() if semua else cur.fetchone()
    con.close()
    return hasil

query("""CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY, email TEXT UNIQUE,
    username TEXT UNIQUE, password TEXT)""")
query("""CREATE TABLE IF NOT EXISTS resets (
    token TEXT, email TEXT, expires REAL)""")
query("""CREATE TABLE IF NOT EXISTS todos (
    id INTEGER PRIMARY KEY, username TEXT,
    teks TEXT, selesai INTEGER)""")

@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = query("SELECT password FROM users WHERE username = ?",
                     (request.form["username"],))
        if user and check_password_hash(user[0], request.form["password"]):
            session["username"] = request.form["username"]
            return redirect("/dashboard")
        return "Username atau password salah"
    return render_template("index.html")

@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        if len(request.form["password"]) < 8:
            return "Password minimal 8 karakter"
        try:
            query("INSERT INTO users (email, username, password) VALUES (?, ?, ?)",
                  (request.form["email"], request.form["username"],
                   generate_password_hash(request.form["password"])))
        except sqlite3.IntegrityError:
            return "Email atau username sudah dipakai"
        return redirect("/")
    return render_template("signup.html")

@app.route("/forgot", methods=["GET", "POST"])
def forgot():
    if request.method == "POST":
        email = request.form["email"]
        if query("SELECT 1 FROM users WHERE email = ?", (email,)):
            token = secrets.token_urlsafe(16)
            query("INSERT INTO resets VALUES (?, ?, ?)",
                  (token, email, time.time() + 900))
            base = os.environ.get("BASE_URL", "http://127.0.0.1:5000")
            kirim_email(email, f"{base}/reset/{token}")
        return "Jika email terdaftar, link reset sudah dikirim."
    return render_template("forgot.html")

@app.route("/reset/<token>", methods=["GET", "POST"])
def reset(token):
    data = query("SELECT email, expires FROM resets WHERE token = ?", (token,))
    if not data or data[1] < time.time():
        return "Link tidak valid atau kedaluwarsa."
    if request.method == "POST":
        if len(request.form["password"]) < 8:
            return "Password minimal 8 karakter"
        query("UPDATE users SET password = ? WHERE email = ?",
              (generate_password_hash(request.form["password"]), data[0]))
        query("DELETE FROM resets WHERE token = ?", (token,))
        return redirect("/")
    return render_template("reset.html")

@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():
    if "username" not in session:
        return redirect("/")
    user = session["username"]
    if request.method == "POST":
        query("INSERT INTO todos (username, teks, selesai) VALUES (?, ?, 0)",
              (user, request.form["teks"]))
        return redirect("/dashboard")
    tugas = query("SELECT id, teks, selesai FROM todos WHERE username = ?",
                  (user,), semua=True)
    return render_template("dashboard.html", username=user, tugas=tugas)

@app.route("/selesai/<int:id>")
def selesai(id):
    if "username" not in session:
        return redirect("/")
    query("UPDATE todos SET selesai = 1 - selesai WHERE id = ? AND username = ?",
          (id, session["username"]))
    return redirect("/dashboard")

@app.route("/hapus/<int:id>")
def hapus(id):
    if "username" not in session:
        return redirect("/")
    query("DELETE FROM todos WHERE id = ? AND username = ?",
          (id, session["username"]))
    return redirect("/dashboard")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)