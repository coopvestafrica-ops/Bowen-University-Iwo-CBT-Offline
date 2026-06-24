"""
Bowen University Iwo CBT System - Offline Desktop Version
========================================================
Designed & Developed by: Ayanlowo Olatunji Ayobami
Contact: +2347038193753
"""

from flask import Flask, render_template, redirect, url_for, request, flash, jsonify, session
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from flask_bcrypt import Bcrypt
from models import db, User, Exam, Question, ExamAttempt, Answer
from datetime import datetime, timedelta
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'bowen-university-cbt-secret-key-2024'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///bowen_university_cbt.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize extensions
db.init_app(app)
bcrypt = Bcrypt(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Create tables
with app.app_context():
    db.create_all()

# ==================== AUTH ROUTES ====================

@app.route('/')
def home():
    if current_user.is_authenticated:
        if current_user.role == 'teacher':
            return redirect(url_for('teacher_dashboard'))
        return redirect(url_for('student_dashboard'))
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        role = request.form.get('role', 'student')
        
        if User.query.filter_by(username=username).first():
            flash('Username already exists!', 'danger')
            return redirect(url_for('register'))
        
        if User.query.filter_by(email=email).first():
            flash('Email already exists!', 'danger')
            return redirect(url_for('register'))
        
        hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
        new_user = User(username=username, email=email, password_hash=hashed_password, role=role)
        db.session.add(new_user)
        db.session.commit()
        
        flash('Account created successfully! Please login.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = User.query.filter_by(username=username).first()
        
        if user and bcrypt.check_password_hash(user.password_hash, password):
            login_user(user)
            flash('Welcome back!', 'success')
            
            if user.role == 'teacher':
                return redirect(url_for('teacher_dashboard'))
            return redirect(url_for('student_dashboard'))
        
        flash('Invalid username or password!', 'danger')
    
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))

# ==================== TEACHER ROUTES ====================

@app.route('/teacher/dashboard')
@login_required
def teacher_dashboard():
    if current_user.role != 'teacher':
        flash('Access denied!', 'danger')
        return redirect(url_for('student_dashboard'))
    
    exams = Exam.query.filter_by(created_by=current_user.id).all()
    return render_template('teacher_dashboard.html', exams=exams)

@app.route('/teacher/exam/create', methods=['GET', 'POST'])
@login_required
def create_exam():
    if current_user.role != 'teacher':
        flash('Access denied!', 'danger')
        return redirect(url_for('student_dashboard'))
    
    if request.method == 'POST':
        title = request.form.get('title')
        description = request.form.get('description')
        duration = int(request.form.get('duration', 30))
        
        new_exam = Exam(
            title=title,
            description=description,
            duration=duration,
            created_by=current_user.id
        )
        db.session.add(new_exam)
        db.session.commit()
        
        flash(f'Exam "{title}" created! Add questions now.', 'success')
        return redirect(url_for('manage_exam', exam_id=new_exam.id))
    
    return render_template('create_exam.html')

@app.route('/teacher/exam/<int:exam_id>/manage', methods=['GET', 'POST'])
@login_required
def manage_exam(exam_id):
    if current_user.role != 'teacher':
        flash('Access denied!', 'danger')
        return redirect(url_for('student_dashboard'))
    
    exam = Exam.query.get_or_404(exam_id)
    
    if exam.created_by != current_user.id:
        flash('Access denied!', 'danger')
        return redirect(url_for('teacher_dashboard'))
    
    if request.method == 'POST':
        action = request.form.get('action')
        
        if action == 'add_question':
            question_text = request.form.get('question_text')
            option_a = request.form.get('option_a')
            option_b = request.form.get('option_b')
            option_c = request.form.get('option_c')
            option_d = request.form.get('option_d')
            correct_option = request.form.get('correct_option')
            marks = int(request.form.get('marks', 1))
            
            new_question = Question(
                exam_id=exam_id,
                question_text=question_text,
                option_a=option_a,
                option_b=option_b,
                option_c=option_c,
                option_d=option_d,
                correct_option=correct_option,
                marks=marks
            )
            db.session.add(new_question)
            
            # Update total marks
            exam.total_marks += marks
            db.session.commit()
            
            flash('Question added!', 'success')
        
        elif action == 'delete_question':
            question_id = request.form.get('question_id')
            question = Question.query.get(question_id)
            if question and question.exam_id == exam_id:
                exam.total_marks -= question.marks
                db.session.delete(question)
                db.session.commit()
                flash('Question deleted!', 'success')
        
        elif action == 'toggle_status':
            exam.is_active = not exam.is_active
            db.session.commit()
            flash(f'Exam {"activated" if exam.is_active else "deactivated"}!', 'success')
    
    return render_template('manage_exam.html', exam=exam)

@app.route('/teacher/exam/<int:exam_id>/results')
@login_required
def exam_results(exam_id):
    if current_user.role != 'teacher':
        flash('Access denied!', 'danger')
        return redirect(url_for('student_dashboard'))
    
    exam = Exam.query.get_or_404(exam_id)
    
    if exam.created_by != current_user.id:
        flash('Access denied!', 'danger')
        return redirect(url_for('teacher_dashboard'))
    
    attempts = ExamAttempt.query.filter_by(exam_id=exam_id, is_completed=True).all()
    
    return render_template('exam_results.html', exam=exam, attempts=attempts)

@app.route('/teacher/delete-exam/<int:exam_id>', methods=['POST'])
@login_required
def delete_exam(exam_id):
    if current_user.role != 'teacher':
        flash('Access denied!', 'danger')
        return redirect(url_for('student_dashboard'))
    
    exam = Exam.query.get_or_404(exam_id)
    
    if exam.created_by != current_user.id:
        flash('Access denied!', 'danger')
        return redirect(url_for('teacher_dashboard'))
    
    db.session.delete(exam)
    db.session.commit()
    
    flash('Exam deleted!', 'success')
    return redirect(url_for('teacher_dashboard'))

# ==================== STUDENT ROUTES ====================

@app.route('/student/dashboard')
@login_required
def student_dashboard():
    if current_user.role == 'teacher':
        return redirect(url_for('teacher_dashboard'))
    
    exams = Exam.query.filter_by(is_active=True).all()
    
    # Get student's completed attempts
    completed_attempts = ExamAttempt.query.filter_by(
        student_id=current_user.id, 
        is_completed=True
    ).all()
    
    completed_exam_ids = [attempt.exam_id for attempt in completed_attempts]
    
    # Get in-progress attempts
    in_progress = ExamAttempt.query.filter_by(
        student_id=current_user.id,
        is_completed=False
    ).first()
    
    return render_template('student_dashboard.html', 
                         exams=exams, 
                         completed_exam_ids=completed_exam_ids,
                         in_progress=in_progress)

@app.route('/student/exam/<int:exam_id>')
@login_required
def exam_info(exam_id):
    if current_user.role == 'teacher':
        return redirect(url_for('teacher_dashboard'))
    
    exam = Exam.query.get_or_404(exam_id)
    
    # Check if already attempted
    existing_attempt = ExamAttempt.query.filter_by(
        exam_id=exam_id,
        student_id=current_user.id,
        is_completed=True
    ).first()
    
    # Check for in-progress attempt
    in_progress = ExamAttempt.query.filter_by(
        exam_id=exam_id,
        student_id=current_user.id,
        is_completed=False
    ).first()
    
    return render_template('exam_info.html', 
                         exam=exam, 
                         existing_attempt=existing_attempt,
                         in_progress=in_progress)

@app.route('/student/exam/<int:exam_id>/start', methods=['GET', 'POST'])
@login_required
def start_exam(exam_id):
    if current_user.role == 'teacher':
        return redirect(url_for('teacher_dashboard'))
    
    exam = Exam.query.get_or_404(exam_id)
    
    # Check for in-progress attempt
    in_progress = ExamAttempt.query.filter_by(
        exam_id=exam_id,
        student_id=current_user.id,
        is_completed=False
    ).first()
    
    if request.method == 'POST':
        if in_progress:
            # Resume existing attempt
            pass
        else:
            # Create new attempt
            in_progress = ExamAttempt(
                exam_id=exam_id,
                student_id=current_user.id,
                total_marks=exam.total_marks,
                started_at=datetime.utcnow()
            )
            db.session.add(in_progress)
            db.session.commit()
        
        session['attempt_id'] = in_progress.id
        session['exam_duration'] = exam.duration * 60  # Convert to seconds
        session['start_time'] = datetime.utcnow().timestamp()
        
        return redirect(url_for('take_exam', exam_id=exam_id))
    
    if in_progress:
        elapsed = (datetime.utcnow() - in_progress.started_at).total_seconds()
        remaining = (exam.duration * 60) - elapsed
        
        if remaining <= 0:
            # Time's up - auto submit
            return redirect(url_for('submit_exam', exam_id=exam_id))
        
        session['attempt_id'] = in_progress.id
        session['exam_duration'] = exam.duration * 60
        session['start_time'] = in_progress.started_at.timestamp()
        
        return redirect(url_for('take_exam', exam_id=exam_id))
    
    return render_template('start_exam.html', exam=exam)

@app.route('/student/exam/<int:exam_id>/take')
@login_required
def take_exam(exam_id):
    if current_user.role == 'teacher':
        return redirect(url_for('teacher_dashboard'))
    
    exam = Exam.query.get_or_404(exam_id)
    attempt_id = session.get('attempt_id')
    
    if not attempt_id:
        flash('Please start the exam first.', 'warning')
        return redirect(url_for('exam_info', exam_id=exam_id))
    
    attempt = ExamAttempt.query.get(attempt_id)
    
    if not attempt or attempt.student_id != current_user.id:
        flash('Invalid exam attempt.', 'danger')
        return redirect(url_for('student_dashboard'))
    
    if attempt.is_completed:
        flash('This exam has already been completed.', 'info')
        return redirect(url_for('exam_result', exam_id=exam_id))
    
    # Calculate remaining time
    start_time = session.get('start_time')
    elapsed = datetime.utcnow().timestamp() - start_time
    remaining = session['exam_duration'] - elapsed
    
    if remaining <= 0:
        return redirect(url_for('submit_exam', exam_id=exam_id))
    
    questions = Question.query.filter_by(exam_id=exam_id).all()
    answers = {answer.question_id: answer.selected_option for answer in attempt.answers}
    
    return render_template('take_exam.html', 
                         exam=exam, 
                         questions=questions, 
                         answers=answers,
                         remaining=int(remaining))

@app.route('/student/exam/<int:exam_id>/save-answer', methods=['POST'])
@login_required
def save_answer(exam_id):
    if current_user.role == 'teacher':
        return jsonify({'success': False})
    
    attempt_id = session.get('attempt_id')
    if not attempt_id:
        return jsonify({'success': False})
    
    data = request.get_json()
    question_id = data.get('question_id')
    selected_option = data.get('selected_option')
    
    attempt = ExamAttempt.query.get(attempt_id)
    if not attempt or attempt.is_completed:
        return jsonify({'success': False})
    
    # Find or create answer
    answer = Answer.query.filter_by(
        attempt_id=attempt_id,
        question_id=question_id
    ).first()
    
    if not answer:
        answer = Answer(
            attempt_id=attempt_id,
            question_id=question_id,
            selected_option=selected_option
        )
        db.session.add(answer)
    else:
        answer.selected_option = selected_option
    
    db.session.commit()
    
    return jsonify({'success': True})

@app.route('/student/exam/<int:exam_id>/submit', methods=['GET', 'POST'])
@login_required
def submit_exam(exam_id):
    if current_user.role == 'teacher':
        return redirect(url_for('teacher_dashboard'))
    
    attempt_id = session.get('attempt_id')
    if not attempt_id:
        flash('No active exam session.', 'danger')
        return redirect(url_for('student_dashboard'))
    
    attempt = ExamAttempt.query.get(attempt_id)
    if not attempt or attempt.student_id != current_user.id:
        flash('Invalid exam attempt.', 'danger')
        return redirect(url_for('student_dashboard'))
    
    if request.method == 'POST':
        # Grade the exam
        questions = Question.query.filter_by(exam_id=exam_id).all()
        score = 0
        
        for question in questions:
            answer = Answer.query.filter_by(
                attempt_id=attempt_id,
                question_id=question.id
            ).first()
            
            if answer and answer.selected_option == question.correct_option:
                score += question.marks
                if answer:
                    answer.is_correct = True
            elif answer:
                answer.is_correct = False
        
        attempt.score = score
        attempt.percentage = (score / attempt.total_marks * 100) if attempt.total_marks > 0 else 0
        attempt.is_completed = True
        attempt.submitted_at = datetime.utcnow()
        db.session.commit()
        
        # Clear session
        session.pop('attempt_id', None)
        session.pop('exam_duration', None)
        session.pop('start_time', None)
        
        flash('Exam submitted successfully!', 'success')
        return redirect(url_for('exam_result', exam_id=exam_id))
    
    return render_template('submit_exam.html', exam_id=exam_id)

@app.route('/student/exam/<int:exam_id>/result')
@login_required
def exam_result(exam_id):
    if current_user.role == 'teacher':
        return redirect(url_for('teacher_dashboard'))
    
    exam = Exam.query.get_or_404(exam_id)
    
    attempt = ExamAttempt.query.filter_by(
        exam_id=exam_id,
        student_id=current_user.id,
        is_completed=True
    ).order_by(ExamAttempt.submitted_at.desc()).first()
    
    if not attempt:
        flash('No results found for this exam.', 'warning')
        return redirect(url_for('student_dashboard'))
    
    # Get answers for review
    answers = Answer.query.filter_by(attempt_id=attempt.id).all()
    answers_dict = {answer.question_id: answer for answer in answers}
    
    return render_template('exam_result.html', 
                         exam=exam, 
                         attempt=attempt,
                         answers=answers_dict)

if __name__ == '__main__':
    import webbrowser
    import threading
    
    # Auto-open browser after 1 second
    def open_browser():
        import time
        time.sleep(1)
        webbrowser.open('http://127.0.0.1:5000')
    
    # Start browser in a separate thread
    threading.Thread(target=open_browser, daemon=True).start()
    
    print("\n" + "="*50)
    print("  Bowen University Iwo CBT System")
    print("  Offline Version - Starting...")
    print("="*50)
    print("\n  Server running at: http://127.0.0.1:5000")
    print("  Press Ctrl+C to stop the server")
    print("="*50 + "\n")
    
    app.run(debug=False, host='127.0.0.1', port=5000)
