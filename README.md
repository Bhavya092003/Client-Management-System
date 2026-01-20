📊 Creator Deal & Profit Management Platform

A full-stack business operations platform built to manage creator partnerships, track deal pipelines, and evaluate profit-sharing opportunities through a structured, data-driven workflow.

The application helps organize creator profiles, monitor deal progress, store communication notes, and calculate projected revenue using a custom financial model — all within a clean, Kanban-style interface.

🚀 Features

Creator & Deal Management
Maintain detailed profiles for creators and business deals with status tracking.

Kanban-Style Workflow Board
Drag-and-drop interface for visualizing and updating deal progress in real time.

Profit Potential Calculator
Dynamic revenue and percentage-based profit estimation tool.

Notes & Activity Tracking
Log outreach efforts, communication history, and deal updates.

Relational Database Design
Structured SQLite schema for creators, deals, notes, and status history.

Secure Authentication
Session-based login system with protected routes.

Responsive UI
Built with Bootstrap for cross-device compatibility.

🛠 Tech Stack
Layer	Technologies
Backend	Python, Flask
Database	SQLite
Frontend	HTML, CSS, JavaScript, Bootstrap
Version Control	Git, GitHub
📁 Project Structure
project-root/
│
├── app.py
├── templates/
├── static/
├── instance/        # (Ignored in Git - contains database)
├── .gitignore
└── README.md

⚙️ Installation & Setup
1. Clone the repository
git clone https://github.com/yourusername/your-repo-name.git
cd your-repo-name

2. Create a virtual environment (optional but recommended)
python -m venv venv
venv\Scripts\activate   # Windows

3. Install dependencies
pip install flask

4. Run the application
python app.py

5. Open in browser
http://127.0.0.1:5000/

📊 Use Case

This platform is ideal for:

Managing creator or influencer partnerships

Tracking brand collaborations

Organizing outreach pipelines

Evaluating profit-sharing opportunities

Handling structured business workflows

🔒 Security & Data Handling

Database files are stored in the instance/ folder

The folder is excluded via .gitignore

Session-based authentication protects sensitive routes

🧠 Future Enhancements

Advanced analytics dashboard

Multi-user role system

API integrations

Cloud deployment

Automated reporting tools

👨‍💻 Author

Bhavya Singh
