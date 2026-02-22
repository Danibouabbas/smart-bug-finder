from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash
)
import mysql.connector
import json
import datetime

from config import SECRET_KEY
from ai import predict as ai_predict

app = Flask(__name__)
app.secret_key = SECRET_KEY


# ======================================================
# DATABASE
# ======================================================

def get_db_connection():
    return mysql.connector.connect(
        host="127.0.0.1",
        user="root",
        password="",  # change if needed
        database="code_analysis_db",
        port=4306
    )


# ======================================================
# AUTH
# ======================================================

def is_logged_in():
    return session.get("logged_in", False)


@app.route("/", methods=["GET", "POST"])
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip()
        if not email:
            flash("Enter your email")
            return render_template("login.html")

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT user_id,email FROM users WHERE email=%s", (email,))
        user = cursor.fetchone()
        cursor.close()
        conn.close()

        if not user:
            flash("User not found. Please sign up.")
            return render_template("login.html")

        session["logged_in"] = True
        session["user_id"] = user["user_id"]
        session["user_email"] = user["email"]
        return redirect(url_for("dashboard"))

    return render_template("login.html")


@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        first = request.form.get("first_name")
        last = request.form.get("last_name")
        email = request.form.get("email")

        if not first or not last or not email:
            flash("Fill all fields")
            return render_template("signup.html")

        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO users (first_name,last_name,email,password_hash) VALUES (%s,%s,%s,%s)",
                (first, last, email, "offline")
            )
            conn.commit()
        except Exception:
            flash("Email already exists")
            return render_template("signup.html")
        finally:
            cursor.close()
            conn.close()

        flash("Account created. Login now.")
        return redirect(url_for("login"))

    return render_template("signup.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# ======================================================
# DASHBOARD
# ======================================================

@app.route("/dashboard")
def dashboard():
    if not is_logged_in():
        return redirect(url_for("login"))

    return render_template(
        "dashboard.html",
        user=session.get("user_email"),
        latest_report=session.get("latest_report"),
        flow_log=session.get("flow_log", [])
    )


# ======================================================
# ANALYZE CODE (SAVE TO DB)
# ======================================================

@app.route("/analyze_code", methods=["POST"])
def analyze_code():
    if not is_logged_in():
        return redirect(url_for("login"))

    code = request.form.get("code", "").strip()
    if not code:
        flash("Paste code first")
        return redirect(url_for("dashboard"))

    report = ai_predict.analyze_code(code)

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO scans (user_id,input_code,report_id,status,metrics)
        VALUES (%s,%s,%s,%s,%s)
    """, (
        session["user_id"],
        code,
        report["reportId"],
        report["status"],
        json.dumps(report)
    ))
    conn.commit()
    cursor.close()
    conn.close()

    session["latest_report"] = report

    now = datetime.datetime.now().strftime("%H:%M:%S")
    session["flow_log"] = [
        f"[{now}] Code received",
        f"[{now}] AI model executed (DS3)",
        f"[{now}] Report stored in DB (DS2)",
        f"[{now}] Analysis complete"
    ]

    session["ds1"] = session.get("ds1", 0) + 1
    session["ds2"] = session.get("ds2", 0) + 1
    session["ds3"] = 3

    return redirect(url_for("dashboard"))


# ======================================================
# REQUEST LATEST REPORT (FROM DB)
# ======================================================

@app.route("/latest_report")
def latest_report():
    if not is_logged_in():
        return redirect(url_for("login"))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT metrics FROM scans
        WHERE user_id=%s
        ORDER BY scan_date DESC
        LIMIT 1
    """, (session["user_id"],))
    row = cursor.fetchone()
    cursor.close()
    conn.close()

    if not row:
        flash("No reports found")
        return redirect(url_for("dashboard"))

    session["latest_report"] = json.loads(row["metrics"])
    return redirect(url_for("dashboard"))


# ======================================================
# CLOSE REPORT
# ======================================================

@app.route("/close_report")
def close_report():
    session.pop("latest_report", None)
    session.pop("flow_log", None)
    return redirect(url_for("dashboard"))


# ======================================================
# GLOBALS
# ======================================================

@app.context_processor
def inject_globals():
    return {
        "DS1": session.get("ds1", 0),
        "DS2": session.get("ds2", 0),
        "DS3": session.get("ds3", 0),
    }


if __name__ == "__main__":
    app.run(debug=True)
