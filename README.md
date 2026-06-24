# Bowen University Iwo CBT System - Offline Version
## Designed & Developed by: Ayanlowo Olatunji Ayobami
### Contact: +2347038193753

A complete Computer-Based Testing (CBT) system that runs offline on Windows, Mac, or Linux. No internet connection or Python installation required!

## 📦 Two Ways to Use

### Option 1: Python Version (For Developers)
If you have Python installed:
```bash
# Install dependencies
pip install -r requirements.txt

# Run the application
python main.py
```

### Option 2: Standalone Executable (For End Users)
Download the pre-built executable from the `dist` folder and run it directly on your computer.

## 🚀 Quick Start

1. **Run the Application**
   - Double-click `BowenUniversityCBT.exe` (Windows) or run `BowenUniversityCBT` (Mac/Linux)
   - A browser window will open automatically

2. **Create Teacher Account**
   - Click "Register here"
   - Select "Teacher" role
   - Fill in your details

3. **Create an Exam**
   - Click "Create New Exam"
   - Add questions with 4 options each
   - Set correct answers

4. **Students Take Exams**
   - Create student accounts
   - Take available exams
   - View results immediately

## ✨ Features

### For Teachers
- ✅ Create and manage exams
- ✅ Add multiple choice questions
- ✅ Set exam duration and marks
- ✅ View student results
- ✅ Activate/deactivate exams

### For Students
- ✅ View available exams
- ✅ Take exams with countdown timer
- ✅ Navigate between questions
- ✅ Auto-save answers
- ✅ View results & answer review

## 📁 Project Structure

```
Bowen-University-Iwo-CBT-Offline/
├── main.py                 # Main application file
├── models.py               # Database models
├── requirements.txt         # Python dependencies
├── BowenUniversityCBT.spec # PyInstaller configuration
├── templates/              # HTML templates
├── static/                 # CSS and JavaScript
└── README.md
```

## 🔧 Building Standalone Executable

To create a standalone .exe file:

```bash
# Install dependencies
pip install -r requirements.txt

# Build executable
pyinstaller BowenUniversityCBT.spec

# Find executable in dist/ folder
```

## 💾 Data Storage

All data is stored locally in `bowen_university_cbt.db` (SQLite database). No internet connection required!

## ⚠️ Important Notes

- The application runs on `http://127.0.0.1:5000`
- Only one user can access at a time on the same computer
- Data persists between sessions
- To reset, delete the `bowen_university_cbt.db` file

## 🖥️ System Requirements

- Windows 7/8/10/11, macOS, or Linux
- No additional software required (if using .exe)

---

**Bowen University Iwo** - Empowering Education with Technology
