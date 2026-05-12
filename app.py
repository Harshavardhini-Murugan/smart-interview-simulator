from flask import Flask, render_template, request
import random
import sqlite3

app = Flask(__name__)

# -----------------------------
# QUESTIONS DATABASE (in-memory)
# -----------------------------
questions = [
    "Tell me about yourself.",
    "Why should we hire you?",
    "What are your strengths?",
    "Describe a challenge you faced.",
    "Where do you see yourself in 5 years?",
    "Why do you want this job?",
    "What motivates you?",
    "How do you handle pressure?"
]

# -----------------------------
# INIT SQLITE DATABASE
# -----------------------------
def init_db():
    conn = sqlite3.connect("interview.db")
    c = conn.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            question TEXT,
            answer TEXT,
            score INTEGER
        )
    """)

    conn.commit()
    conn.close()

init_db()

# -----------------------------
# HOME PAGE
# -----------------------------
@app.route('/')
def home():
    return render_template("dashboard.html")

# -----------------------------
# INTERVIEW PAGE
# -----------------------------
@app.route('/interview')
def interview():
    question = random.choice(questions)
    return render_template("interview.html", question=question)

# -----------------------------
# SUBMIT ANSWER + SCORE + SAVE
# -----------------------------
@app.route('/submit', methods=['POST'])
def submit():

    answer = request.form['answer']
    question = random.choice(questions)

    # simple AI-like scoring logic
    positive_words = [
        "team", "leader", "skills", "experience",
        "hardworking", "creative", "learn", "responsible"
    ]

    score = 5

    for word in positive_words:
        if word in answer.lower():
            score += 1

    if score > 10:
        score = 10

    if score >= 9:
        feedback = "Excellent answer! Very professional."
    elif score >= 7:
        feedback = "Good answer, but can be improved."
    else:
        feedback = "Try adding more detail and keywords."

    # SAVE TO DATABASE
    conn = sqlite3.connect("interview.db")
    c = conn.cursor()

    c.execute(
        "INSERT INTO results (question, answer, score) VALUES (?, ?, ?)",
        (question, answer, score)
    )

    conn.commit()
    conn.close()

    return render_template(
        "result.html",
        score=score,
        feedback=feedback
    )

# -----------------------------
# HISTORY PAGE
# -----------------------------
@app.route('/history')
def history():

    conn = sqlite3.connect("interview.db")
    c = conn.cursor()

    c.execute("SELECT * FROM results")
    data = c.fetchall()

    # analytics
    total = len(data)
    avg = 0

    if total > 0:
        avg = sum([row[3] for row in data]) / total

    conn.close()

    return render_template("history.html", data=data, total=total, avg=round(avg, 2))
# -----------------------------
# RUN APP
# -----------------------------
if __name__ == "__main__":
    import os
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)