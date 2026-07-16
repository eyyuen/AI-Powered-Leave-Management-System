# AI-Powered Leave Management System

An intelligent leave request system built with FastAPI, Claude AI, and Streamlit.
Employees submit leave requests in natural language. 
Claude extracts the details, routes requests to the correct manager, and handles email notifications automatically.

## Demo
[Demo video link](https://youtu.be/NUB_nUSKYHw)

## Live Demo
- Application: https://leave-agent-streamlit.onrender.com
- API: https://leave-agent-api.onrender.com

> Note: Hosted on Render free tier. Services may take 30-60 seconds to wake up on first visit.

## Features

- **Natural language input** - type "I want annual leave from 20 to 22 July" and Claude extracts all details automatically
- **Role-based access** - employees see Apply Leave, managers see Dashboard
- **Smart routing** - requests automatically routed to the correct department manager
- **One-click email approval** - managers approve/reject directly from email
- **HTML email notifications** - Claude generates professional emails for all parties
- **Full audit trail** - all requests stored in SQLite with status tracking

## System Architecture
```
Employee (Streamlit UI)
↓
FastAPI Backend
↓
Claude AI (extracts details, generates emails)
↓
SQLite Database
↓
Mailtrap (email notifications)
↓
Manager (approves/rejects via email or dashboard)
↓
Employee (receives decision email)
```

## AI Components

- **Leave extraction** - Claude parses natural language into structured JSON
  (leave type, dates, duration, reason)
- **Confirmation messages** - Claude generates friendly HR-style confirmations
- **Email content** - Claude writes all notification and decision emails

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | Streamlit |
| Backend | FastAPI |
| AI | Anthropic Claude API (claude-sonnet-4-6) |
| Database | SQLite |
| Email | Mailtrap SMTP |
| Language | Python 3.9+ |

## Demo Accounts

| Employee ID | Name | Department | Role |
|-------------|------|------------|------|
| 1001 | Alex Chen | Engineering | Employee |
| 1002 | Peter Tan | Sales | Employee |
| 1003 | Amy Chua | Admin | Employee |
| 1004 | John Lee | Finance | Employee |
| 1005 | Siti Rahimah | HR | Employee |
| 2001 | Sarah Tan | Sales | Manager |
| 2002 | James Lim | Admin | Manager |
| 2003 | Priya Nair | Engineering | Manager |
| 2004 | Michael Wong | Finance | Manager |
| 2005 | Rachel Ng | HR | Manager |

## Getting Started

### Prerequisites
- Python 3.9+
- Anthropic API key - get one at [console.anthropic.com](https://console.anthropic.com)
- Mailtrap account (free) - sign up at [mailtrap.io](https://mailtrap.io)

### Installation

**1. Clone the repository**
```bash
git clone https://github.com/eyyuen/leave-agent.git
cd leave-agent
```

**2. Create virtual environment**
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate
```

**3. Install dependencies**
```bash
pip install -r requirements.txt
```

**4. Set up environment variables**
```bash
cp .env.example .env
```
Edit `.env` with your actual credentials:
```
ANTHROPIC_API_KEY=your_anthropic_api_key
MAILTRAP_HOST=sandbox.smtp.mailtrap.io
MAILTRAP_PORT=2525
MAILTRAP_USER=your_mailtrap_username
MAILTRAP_PASS=your_mailtrap_password
APP_BASE_URL=http://127.0.0.1:8080
DEMO_EMPLOYEE_EMAIL=employee@demo.com
```

**5. Run the application**

Terminal 1 — FastAPI backend:
```bash
uvicorn main:app --reload --port 8080
```

Terminal 2 — Streamlit frontend:
```bash
streamlit run streamlit_app.py
```

**6. Open in browser**
http://localhost:8501

### Email Setup (Mailtrap)
1. Sign up free at [mailtrap.io](https://mailtrap.io)
2. Go to **Sandboxes → Your Inbox → SMTP Settings**
3. Copy Host, Port, Username, Password into your `.env`
4. All emails will appear in your Mailtrap inbox

## Project Structure
```
leave-agent/
├── main.py            # FastAPI backend + all endpoints
├── database.py        # SQLite setup + all queries
├── agent.py           # Claude AI integration
├── email_service.py   # Mailtrap email notifications
├── streamlit_app.py   # Streamlit frontend
├── .env.example       # Environment variables template
├── requirements.txt   # Python dependencies
└── README.md
```

## Leave Request Flow
```
Employee logs in with Employee ID
↓
Types leave request in natural language
↓
Claude extracts: leave type, dates, duration, reason
↓
System looks up department → finds correct manager
↓
Leave request saved to database (status: pending)
↓
Manager receives HTML email with Approve/Reject buttons
↓
Manager clicks button → one-click approval/rejection
↓
Employee receives HTML email with decision
↓
Dashboard updates in real time
```

## Phase 2 Roadmap

- [ ] Microsoft Graph API — Outlook/Teams auto-reply
- [ ] Google Calendar integration
- [ ] Leave balance tracking
- [ ] Multi-level approval workflow
- [ ] Mobile-responsive UI

## 📄 License
MIT
