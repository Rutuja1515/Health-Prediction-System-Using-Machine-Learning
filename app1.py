from flask import Flask, render_template, request, redirect
import sqlite3
import pickle
from datetime import datetime
import re

app = Flask(__name__)

model = pickle.load(open("model.pkl", "rb"))

# Create Database
def init_db():
    conn = sqlite3.connect("patients.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS patients(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        fullname TEXT,
        dob TEXT,
        email TEXT,
        glucose REAL,
        haemoglobin REAL,
        cholesterol REAL,
        remarks TEXT
    )
    """)

    conn.commit()
    conn.close()

init_db()


def predict_health(glucose, haemoglobin, cholesterol):

    result = model.predict(
        [[glucose, haemoglobin, cholesterol]]
    )

    return result[0]


@app.route('/')
def index1():

    conn = sqlite3.connect("patients.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM patients")

    patients = cursor.fetchall()

    conn.close()

    return render_template("index1.html", patients=patients)


@app.route('/add', methods=['GET', 'POST'])
def add():

    if request.method == "POST":

        fullname = request.form['fullname']
        dob = request.form['dob']
        email = request.form['email']
        glucose = request.form['glucose']
        haemoglobin = request.form['haemoglobin']
        cholesterol = request.form['cholesterol']

        # Email Validation
        email_pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'

        if not re.match(email_pattern, email):
            return "Invalid Email"

        # DOB Validation
        dob_date = datetime.strptime(dob, "%Y-%m-%d")

        if dob_date.date() > datetime.today().date():
            return "DOB cannot be future date"

        # Numeric Validation
        glucose = float(glucose)
        haemoglobin = float(haemoglobin)
        cholesterol = float(cholesterol)

        remarks = predict_health(
            glucose,
            haemoglobin,
            cholesterol
        )

        conn = sqlite3.connect("patients.db")
        cursor = conn.cursor()

        cursor.execute("""
        INSERT INTO patients
        (
            fullname,
            dob,
            email,
            glucose,
            haemoglobin,
            cholesterol,
            remarks
        )
        VALUES (?,?,?,?,?,?,?)
        """,
        (
            fullname,
            dob,
            email,
            glucose,
            haemoglobin,
            cholesterol,
            remarks
        ))

        conn.commit()
        conn.close()

        return redirect('/')

    return render_template("add_patient.html")


@app.route('/delete/<int:id>')
def delete(id):

    conn = sqlite3.connect("patients.db")
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM patients WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect('/')


@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit(id):

    conn = sqlite3.connect("patients.db")
    cursor = conn.cursor()

    if request.method == "POST":

        fullname = request.form['fullname']
        dob = request.form['dob']
        email = request.form['email']
        glucose = float(request.form['glucose'])
        haemoglobin = float(request.form['haemoglobin'])
        cholesterol = float(request.form['cholesterol'])

        remarks = predict_health(
            glucose,
            haemoglobin,
            cholesterol
        )

        cursor.execute("""
        UPDATE patients
        SET
        fullname=?,
        dob=?,
        email=?,
        glucose=?,
        haemoglobin=?,
        cholesterol=?,
        remarks=?
        WHERE id=?
        """,
        (
            fullname,
            dob,
            email,
            glucose,
            haemoglobin,
            cholesterol,
            remarks,
            id
        ))

        conn.commit()

        return redirect('/')

    cursor.execute(
        "SELECT * FROM patients WHERE id=?",
        (id,)
    )

    patient = cursor.fetchone()

    conn.close()

    return render_template(
        "edit_patient.html",
        patient=patient
    )


if __name__ == "__main__":
    app.run(debug=True)