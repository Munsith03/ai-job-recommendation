from flask import Flask, render_template, request
from job_recommender import recommend_jobs
import PyPDF2
import sqlite3
import os

app = Flask(__name__)
app.config["UPLOAD_FOLDER"] = "uploads"

# Ensure upload folder exists
os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

# Connect to database
conn = sqlite3.connect("history.db", check_same_thread=False)
cursor = conn.cursor()

# Create history table
cursor.execute("""
CREATE TABLE IF NOT EXISTS history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    skills TEXT,
    recommended_job_role TEXT,
    match_percentage REAL,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
)
""")
conn.commit()

@app.route("/", methods=["GET", "POST"])
def index():
    recommendations_list = []

    if request.method == "POST":
        user_skills = ""

        # Resume upload handling
        if "resume" in request.files and request.files["resume"].filename != "":
            file = request.files["resume"]
            if file.filename.lower().endswith(".pdf"):
                pdf_reader = PyPDF2.PdfReader(file)
                text = ""
                for page in pdf_reader.pages:
                    if page.extract_text():
                        text += page.extract_text()
                user_skills = text.lower().strip()

        # Manual skills input fallback
        if not user_skills:
            user_skills = request.form.get("skills", "").lower().strip()

        # Generate recommendations
        if user_skills:
            recommendations = recommend_jobs(user_skills)
            if recommendations is not None:
                recommendations_list = recommendations[
                    ["job_role", "match_percentage"]
                ].to_dict(orient="records")

                # Save to database
                for job in recommendations_list:
                    cursor.execute(
                        "INSERT INTO history (skills, recommended_job_role, match_percentage) VALUES (?, ?, ?)",
                        (user_skills, job["job_role"], job["match_percentage"])
                    )
                conn.commit()

    return render_template("index.html", recommendations=recommendations_list)


@app.route("/history")
def show_history():
    cursor.execute("""
        SELECT skills, recommended_job_role, match_percentage, timestamp
        FROM history
        ORDER BY id DESC
    """)
    rows = cursor.fetchall()
    return render_template("history.html", rows=rows)


# 🔥 DEPLOYMENT-READY RUN CONFIG
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))

    print(f"Starting Flask server on port {port}...")
    app.run(host="0.0.0.0", port=port)
