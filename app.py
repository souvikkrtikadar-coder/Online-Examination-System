from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_mysqldb import MySQL

app = Flask(__name__)
app.secret_key = "secret123"

# ---------------- MYSQL CONFIG ----------------
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'        # Change if needed
app.config['MYSQL_PASSWORD'] = ''        # Add password if set
app.config['MYSQL_DB'] = 'online_exam'

mysql = MySQL(app)

# ---------------- HOME ----------------
@app.route('/')
def home():
    return render_template('index.html')

# ---------------- REGISTER ----------------
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm = request.form.get('confirm')
        role = request.form.get('role')  # student or teacher

        if password != confirm:
            flash("❌ Passwords do not match!", "danger")
            return redirect(url_for('register'))

        try:
            cur = mysql.connection.cursor()
            cur.execute("INSERT INTO users (username, email, password, role) VALUES (%s, %s, %s, %s)",
                        (username, email, password, role))
            mysql.connection.commit()
            cur.close()
            flash("✅ Registration successful! Please login.", "success")
            return redirect(url_for('login'))
        except Exception as e:
            flash(f"⚠ Error: {str(e)}", "danger")
            return redirect(url_for('register'))

    return render_template('register.html')

# ---------------- LOGIN ----------------
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        cur = mysql.connection.cursor()
        cur.execute("SELECT * FROM users WHERE username=%s AND password=%s", (username, password))
        user = cur.fetchone()
        cur.close()

        if user:
            session['username'] = user[1]
            session['role'] = user[4]
            flash(f"✅ Welcome {username}!", "success")

            if session['role'] == 'teacher':
                return redirect(url_for('teacher_dashboard'))
            else:
                return redirect(url_for('student_dashboard'))
        else:
            flash("❌ Invalid username or password!", "danger")

    return render_template('login.html')

# ---------------- LOGOUT ----------------
@app.route('/logout')
def logout():
    session.clear()
    flash("✅ You have been logged out.", "info")
    return redirect(url_for('home'))

# ---------------- TEACHER DASHBOARD ----------------
@app.route('/teacher_dashboard')
def teacher_dashboard():
    if 'username' not in session or session['role'] != 'teacher':
        flash("⚠ Access denied!", "danger")
        return redirect(url_for('login'))

    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM questions")
    questions = cur.fetchall()
    cur.close()

    return render_template('teacher_dashboard.html', questions=questions)

# ---------------- ADD QUESTION ----------------
@app.route('/add_question', methods=['GET', 'POST'])
def add_question():
    if 'username' not in session or session['role'] != 'teacher':
        flash("⚠ Only teachers can add questions!", "danger")
        return redirect(url_for('login'))

    if request.method == 'POST':
        question = request.form.get('question')
        option1 = request.form.get('option1')
        option2 = request.form.get('option2')
        option3 = request.form.get('option3')
        option4 = request.form.get('option4')
        answer = request.form.get('answer')

        cur = mysql.connection.cursor()
        cur.execute("""
            INSERT INTO questions (question, option1, option2, option3, option4, answer)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (question, option1, option2, option3, option4, answer))
        mysql.connection.commit()
        cur.close()

        flash("✅ Question added successfully!", "success")
        return redirect(url_for('teacher_dashboard'))

    return render_template('add_question.html')

# ---------------- STUDENT DASHBOARD ----------------
@app.route('/student_dashboard', methods=['GET', 'POST'])
def student_dashboard():
    # Example questions data — replace with DB fetch if needed
    questions = [
        ["What is the capital of France?", "Paris", "London", "Berlin", "Madrid"],
        ["Which language is used for web apps?", "Python", "Java", "C++", "PHP"],
        ["What does HTML stand for?", "Hyper Text Markup Language", "Home Tool Markup Language", "Hyperlinks and Text Markup Language", "Hyper Text Makeup Language"]
    ]

    if request.method == 'POST':
        # Get user answers safely
        answers = []
        for i in range(len(questions)):
            ans = request.form.get(f'q{i+1}')
            answers.append(ans)
        
        # You can now check answers or store results
        score = 0
        correct_answers = ["Paris", "Python", "Hyper Text Markup Language"]
        for i in range(len(correct_answers)):
            if answers[i] == correct_answers[i]:
                score += 1
        
        return render_template('result.html', score=score, total=len(questions))
    
    # Always return template with 'questions'
    return render_template('student_dashboard.html', questions=questions)



# ---------------- ABOUT ----------------
@app.route('/about')
def about():
    return render_template('about.html')

# ---------------- CONTACT ----------------
@app.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        message = request.form.get('message')

        print(f"📩 Message from {name} ({email}): {message}")
        flash("✅ Message sent successfully!", "success")
        return redirect(url_for('contact'))

    return render_template('contact.html')

# ---------------- RUN APP ----------------
if __name__ == '__main__':
    app.run(debug=True,port=5055)