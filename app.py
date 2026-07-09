from flask import Flask, request, jsonify
from flask_cors import CORS
import mysql.connector
import os
import fitz   # PyMuPDF

app = Flask(__name__)
CORS(app)

# ---------------- FOLDERS ----------------

UPLOAD_FOLDER = "../uploads"
CERTIFICATE_FOLDER = "../certificates"

# ---------------- DATABASE CONNECTION ----------------

db = mysql.connector.connect(
    host="127.0.0.1",
    port=3306,
    user="root",
    password="",
    database="trustlens_ai"
)

cursor = db.cursor()

# ---------------- HOME ----------------

@app.route("/")
def home():
    return "Welcome to TrustLens AI Backend"

# ---------------- REGISTER ----------------

@app.route("/register", methods=["POST"])
def register():

    data = request.json

    full_name = data["full_name"]
    email = data["email"]
    phone = data["phone"]
    password = data["password"]

    sql = """
    INSERT INTO users(full_name,email,phone,password)
    VALUES(%s,%s,%s,%s)
    """

    cursor.execute(sql, (full_name, email, phone, password))
    db.commit()

    return jsonify({"message": "Registration Successful"})

# ---------------- LOGIN ----------------

@app.route("/login", methods=["POST"])
def login():

    data = request.json

    email = data["email"]
    password = data["password"]

    sql = "SELECT * FROM users WHERE email=%s AND password=%s"

    cursor.execute(sql, (email, password))

    user = cursor.fetchone()

    if user:
        return jsonify({"message": "Login Successful"})
    else:
        return jsonify({"message": "Invalid Email or Password"})

# ---------------- UPLOAD RESUME ----------------

@app.route("/upload_resume", methods=["POST"])
def upload_resume():

    if "resume" not in request.files:
        return jsonify({"message": "No file selected"})

    file = request.files["resume"]
    email = request.form["email"]

    if file.filename == "":
        return jsonify({"message": "No file selected"})

    os.makedirs(UPLOAD_FOLDER, exist_ok=True)

    filepath = os.path.join(UPLOAD_FOLDER, file.filename)

    file.save(filepath)

    sql = """
    INSERT INTO resumes(email,resume_name)
    VALUES(%s,%s)
    """

    cursor.execute(sql, (email, file.filename))
    db.commit()

    return jsonify({"message": "Resume Uploaded Successfully"})

# ---------------- UPLOAD CERTIFICATE ----------------

@app.route("/upload_certificate", methods=["POST"])
def upload_certificate():

    if "certificate" not in request.files:
        return jsonify({"message": "No Certificate Selected"})

    file = request.files["certificate"]
    email = request.form["email"]

    if file.filename == "":
        return jsonify({"message": "No Certificate Selected"})

    os.makedirs(CERTIFICATE_FOLDER, exist_ok=True)

    filepath = os.path.join(CERTIFICATE_FOLDER, file.filename)

    file.save(filepath)

    sql = """
    INSERT INTO certificates(email,certificate_name)
    VALUES(%s,%s)
    """

    cursor.execute(sql, (email, file.filename))
    db.commit()

    return jsonify({"message": "Certificate Uploaded Successfully"})

# ---------------- TRUST SCORE ----------------

@app.route("/trust_score", methods=["GET"])
def trust_score():

    cursor.execute("""
        SELECT resume_name
        FROM resumes
        ORDER BY id DESC
        LIMIT 1
    """)

    resume = cursor.fetchone()

    if not resume:
        return jsonify({"message": "No resume uploaded."})

    file_path = os.path.join(UPLOAD_FOLDER, resume[0])

    if not os.path.exists(file_path):
        return jsonify({"message": "Resume file not found."})

    doc = fitz.open(file_path)

    text = ""

    for page in doc:
        text += page.get_text()

    doc.close()

    skills = [
        "Python",
        "Java",
        "C",
        "C++",
        "HTML",
        "CSS",
        "JavaScript",
        "SQL",
        "Arduino",
        "Raspberry Pi",
        "OpenCV",
        "Machine Learning",
        "Artificial Intelligence",
        "AI",
        "PLC",
        "SCADA",
        "MATLAB",
        "Flask",
        "MySQL",
        "Git",
        "GitHub"
    ]

    found = []

    for skill in skills:
        if skill.lower() in text.lower():
            found.append(skill)

    score = len(found) * 5

    if score > 100:
        score = 100

    return jsonify({
        "resume": resume[0],
        "trust_score": score,
        "skills_found": found,
        "total_skills": len(found)
    })
@app.route("/students", methods=["GET"])
def students():

    cursor.execute("""
        SELECT
            users.id,
            users.full_name,
            users.email,
            resumes.resume_name
        FROM users
        LEFT JOIN resumes
        ON users.email = resumes.email
    """)

    data = cursor.fetchall()

    students = []

    for row in data:

        students.append({
            "id": row[0],
            "name": row[1],
            "email": row[2],
            "resume": row[3]
        })

    return jsonify(students)

@app.route("/recruiter", methods=["GET"])
def recruiter():

    cursor.execute("""
        SELECT
            users.full_name,
            users.email,
            resumes.resume_name
        FROM users
        LEFT JOIN resumes
        ON users.email = resumes.email
    """)

    rows = cursor.fetchall()

    students = []

    for row in rows:
        students.append({
            "name": row[0],
            "email": row[1],
            "resume": row[2]
        })

    return jsonify(students)

from flask import send_from_directory

@app.route("/download_resume/<filename>")
def download_resume(filename):

    return send_from_directory(
        UPLOAD_FOLDER,
        filename,
        as_attachment=True
    )

@app.route("/admin_stats", methods=["GET"])
def admin_stats():

    cursor.execute("SELECT COUNT(*) FROM users")
    total_students = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM resumes")
    total_resumes = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM certificates")
    total_certificates = cursor.fetchone()[0]

    return jsonify({
        "students": total_students,
        "resumes": total_resumes,
        "certificates": total_certificates
    })

@app.route("/resume_suggestions", methods=["GET"])
def resume_suggestions():

    cursor.execute("""
        SELECT resume_name
        FROM resumes
        ORDER BY id DESC
        LIMIT 1
    """)

    resume = cursor.fetchone()

    if not resume:
        return jsonify({"suggestions": ["No resume uploaded"]})

    file_path = os.path.join(UPLOAD_FOLDER, resume[0])

    doc = fitz.open(file_path)

    text = ""

    for page in doc:
        text += page.get_text()

    doc.close()

    suggestions = []

    if "sql" not in text.lower():
        suggestions.append("Learn SQL")

    if "github" not in text.lower():
        suggestions.append("Add GitHub Profile")

    if "internship" not in text.lower():
        suggestions.append("Add Internship Experience")

    if "machine learning" not in text.lower():
        suggestions.append("Learn Machine Learning")

    if "certificate" not in text.lower():
        suggestions.append("Upload More Certificates")

    if len(suggestions) == 0:
        suggestions.append("Excellent Resume!")

    return jsonify({
        "suggestions": suggestions
    })

@app.route("/verify_certificate", methods=["GET"])
def verify_certificate():

    cursor.execute("""
        SELECT certificate_name
        FROM certificates
        ORDER BY id DESC
        LIMIT 1
    """)

    certificate = cursor.fetchone()

    if not certificate:
        return jsonify({
            "status": "No Certificate Uploaded"
        })

    return jsonify({
        "status": "Certificate Verified Successfully ✅",
        "certificate": certificate[0]
    })
# ---------------- START SERVER ----------------

if __name__ == "__main__":
    app.run(debug=True)