from flask import Flask, render_template, request, redirect, session, flash
import sqlite3
import os
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "secret123"
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'

def db():
    db_path = os.path.join(os.path.dirname(__file__), "placement.db")
    return sqlite3.connect(db_path)


def init_db():
    con = db()
    cur = con.cursor()
    cur.execute("CREATE TABLE IF NOT EXISTS students(id INTEGER PRIMARY KEY, name TEXT, email TEXT UNIQUE, password TEXT)")
    cur.execute("CREATE TABLE IF NOT EXISTS jobs(id INTEGER PRIMARY KEY, title TEXT, company TEXT)")
    cur.execute(
        "CREATE TABLE IF NOT EXISTS applications(id INTEGER PRIMARY KEY, student_id INTEGER, job_id INTEGER, status TEXT DEFAULT 'Pending')"
    )
    con.commit()
    con.close()


init_db()


@app.route('/')
def home():
    return render_template("index.html")


@app.route('/register', methods=['GET', 'POST'])
def register():
    message = ""
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        password_hash = generate_password_hash(password)
        con = db()
        cur = con.cursor()
        try:
            cur.execute(
                "INSERT INTO students(name, email, password) VALUES (?, ?, ?)",
                (name, email, password_hash),
            )
            con.commit()
            message = "Registration successful. Please log in."
        except sqlite3.IntegrityError:
            message = "A user with that email already exists."
        finally:
            con.close()
    return render_template("register.html", message=message)


@app.route('/login', methods=['GET', 'POST'])
def login():
    message = ""
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        con = db()
        cur = con.cursor()
        cur.execute("SELECT * FROM students WHERE email=?", (email,))
        user = cur.fetchone()
        con.close()
        if user and check_password_hash(user[3], password):
            session['user_id'] = user[0]
            session['user'] = user[1]
            return redirect('/student_dashboard')
        message = "Invalid email or password."
    return render_template("login.html", action='/login', message=message, title='Student Login')


@app.route('/student_dashboard')
def student_dashboard():
    if 'user_id' not in session:
        return redirect('/login')
    student_id = session['user_id']
    con = db()
    cur = con.cursor()
    cur.execute("SELECT job_id FROM applications WHERE student_id = ?", (student_id,))
    applied_jobs = {row[0] for row in cur.fetchall()}
    cur.execute("SELECT * FROM jobs")
    jobs = cur.fetchall()
    con.close()
    return render_template(
        "student_dashboard.html",
        jobs=jobs,
        user=session.get('user'),
        applied_jobs=applied_jobs,
    )


@app.route('/apply/<int:job_id>', methods=['POST'])
def apply_job(job_id):
    if 'user_id' not in session:
        return redirect('/login')
    student_id = session['user_id']
    con = db()
    cur = con.cursor()
    cur.execute("SELECT * FROM applications WHERE student_id=? AND job_id=?", (student_id, job_id))
    already = cur.fetchone()
    if already:
        flash("You have already applied to this job.")
        con.close()
        return redirect('/student_dashboard')
    cur.execute("INSERT INTO applications(student_id, job_id) VALUES (?, ?)", (student_id, job_id))
    con.commit()
    con.close()
    flash("Your application has been submitted.")
    return redirect('/student_dashboard')


@app.route('/my_applications')
def my_applications():
    if 'user_id' not in session:
        return redirect('/login')
    student_id = session['user_id']
    con = db()
    cur = con.cursor()
    cur.execute(
        """
        SELECT jobs.title, jobs.company, applications.status
        FROM applications
        JOIN jobs ON applications.job_id = jobs.id
        WHERE applications.student_id = ?
        """,
        (student_id,),
    )
    applications = cur.fetchall()
    con.close()
    return render_template("student_applications.html", applications=applications, user=session.get('user'))


@app.route('/admin', methods=['GET', 'POST'])
def admin():
    message = ""
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        if username == 'admin' and password == 'admin123':
            session['admin'] = 'admin'
            return redirect('/admin_dashboard')
        message = 'Invalid admin credentials.'
    return render_template("login.html", action='/admin', message=message, title='Admin Login', is_admin=True)


@app.route('/admin_dashboard', methods=['GET', 'POST'])
def admin_dashboard():
    if 'admin' not in session:
        return redirect('/admin')
    message = ""
    if request.method == 'POST':
        title = request.form['title']
        company = request.form['company']
        con = db()
        cur = con.cursor()
        cur.execute("INSERT INTO jobs(title, company) VALUES (?, ?)", (title, company))
        con.commit()
        con.close()
        message = "Job added successfully."
    con = db()
    cur = con.cursor()
    cur.execute("SELECT * FROM jobs")
    jobs = cur.fetchall()
    con.close()
    return render_template("admin_dashboard.html", jobs=jobs, message=message)


@app.route('/admin_applications')
def admin_applications():
    if 'admin' not in session:
        return redirect('/admin')
    con = db()
    cur = con.cursor()
    cur.execute(
        """
        SELECT applications.id, students.name, jobs.title, jobs.company, applications.status
        FROM applications
        JOIN students ON applications.student_id = students.id
        JOIN jobs ON applications.job_id = jobs.id
        """
    )
    applications = cur.fetchall()
    con.close()
    return render_template("admin_applications.html", applications=applications)


@app.route('/update_application/<int:app_id>', methods=['POST'])
def update_application(app_id):
    if 'admin' not in session:
        return redirect('/admin')
    status = request.form.get('status', 'Pending')
    con = db()
    cur = con.cursor()
    cur.execute("UPDATE applications SET status = ? WHERE id = ?", (status, app_id))
    con.commit()
    con.close()
    flash("Application status updated.")
    return redirect('/admin_applications')


@app.route('/logout')
def logout():
    session.pop('user_id', None)
    session.pop('user', None)
    session.pop('admin', None)
    return redirect('/')


if __name__ == '__main__':
    app.run(debug=True)
