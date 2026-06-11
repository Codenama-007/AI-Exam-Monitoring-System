📁 Project Structure
Exam-Monitoring-System/
│
├── Models/
│   └── yolov8n.pt
│
├── app.py
│
├── dashboard.py
│
├── report.py
│
├── exam_monitor.db
│
├── requirements.txt
│
└── README.md
📄 app.py

This is your main AI system.

Responsibilities:

Webcam input
YOLO detection
DeepSORT tracking
MediaPipe head analysis
Phone detection
Score calculation
SQLite logging

Run with:

python app.py
📄 dashboard.py

This is your Streamlit dashboard.

Responsibilities:

Read SQLite database
Show suspicious events
Show student summary
Show risk levels
Auto refresh

Run with:

streamlit run dashboard.py
📄 report.py

This is your report generator.

Responsibilities:

Read database
Count incidents
Calculate highest scores
Generate final exam summary

Run with:

python report.py
📄 exam_monitor.db

SQLite database created automatically.

Contains:

suspicious_events
id	student_id	timestamp	score	event_type

Example:

| 1 | 3 | 2026-06-11 14:33 | 0.87 | Suspicious Behaviour |

🚀 Workflow During Demo
Terminal 1

Run AI system:

python app.py
Terminal 2

Run dashboard:

streamlit run dashboard.py
During exam
Student looks suspicious
        ↓
Score increases
        ↓
Logged in SQLite
        ↓
Appears on Dashboard
After exam

Generate report:

python report.py

Output:

===== EXAM REPORT =====

Student 1
Incidents: 4
Highest Score: 0.81
Risk Level: HIGH

Student 2
Incidents: 1
Highest Score: 0.62
Risk Level: MEDIUM
🎯 MVP Checklist

Before adding anything else, make sure these work:

 YOLO detects people
 DeepSORT assigns IDs
 Scores change over time
 SQLite logs events
 Streamlit reads database
 Report generates summary

If all six work, you already have a complete end-to-end AI exam monitoring prototype. The next upgrade would be exporting the report to PDF rather than printing it to the terminal.