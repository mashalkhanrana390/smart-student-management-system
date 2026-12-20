# Smart Student Management System

**Developed by Mashal Khan**

A Python + Streamlit + SQLite application for managing students, subjects, attendance, results and reports.

## Features
- Student registration, search, update and delete
- Subject management
- Daily attendance recording and editing
- Marks entry and grade calculation
- Dashboard statistics and attendance chart
- CSV and multi-sheet Excel exports
- Local SQLite database created automatically

## Requirements
- Python 3.10 or newer
- Packages in `requirements.txt`

## Run on Windows

```cmd
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python -m streamlit run main.py
```

The database `student_management.db` is created automatically in the project folder.

## Notes
- This is a local learning project. It does not yet include secure admin authentication or deployment.
- GPA scales differ between universities. Configure the official university grade-point scale before relying on GPA calculations.
- Back up `student_management.db` regularly.
