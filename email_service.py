from dotenv import load_dotenv
load_dotenv()

import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from agent import generate_email_content

MAILTRAP_HOST = os.getenv("MAILTRAP_HOST")
MAILTRAP_PORT = int(os.getenv("MAILTRAP_PORT", 2525))
MAILTRAP_USER = os.getenv("MAILTRAP_USER")
MAILTRAP_PASS = os.getenv("MAILTRAP_PASS")


def send_email(to_email: str, subject: str, body_text: str, body_html: str = None):
    """Send email via Mailtrap SMTP with HTML support."""
    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = "leave-agent@company.com"
    msg["To"] = to_email

    # Plain text version
    part_text = MIMEText(body_text, "plain")
    msg.attach(part_text)

    # HTML version (if provided)
    if body_html:
        part_html = MIMEText(body_html, "html")
        msg.attach(part_html)

    with smtplib.SMTP(MAILTRAP_HOST, MAILTRAP_PORT) as server:
        server.login(MAILTRAP_USER, MAILTRAP_PASS)
        server.sendmail("leave-agent@company.com", to_email, msg.as_string())


def notify_manager_new_request(leave: dict, manager: dict):
    """Email manager when employee submits a leave request."""
    subject, body = generate_email_content(
        email_type="new_request",
        leave=leave,
        manager=manager
    )

    base_url = os.getenv("APP_BASE_URL", "http://127.0.0.1:8080")
    token = leave.get("approval_token", "")
    approve_url = f"{base_url}/approve-via-email/{token}"
    reject_url = f"{base_url}/reject-via-email/{token}"

    # Plain text version
    body_text = body + f"""

─────────────────────────────
ONE-CLICK ACTIONS:

✅ APPROVE: {approve_url}

❌ REJECT:  {reject_url}
─────────────────────────────
"""

    # HTML version with buttons
    body_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
    <style>
        body {{ font-family: Arial, sans-serif; background: #f5f5f5; padding: 20px; }}
        .container {{ background: white; max-width: 560px; margin: 0 auto;
                      border-radius: 8px; overflow: hidden;
                      box-shadow: 0 2px 8px rgba(0,0,0,0.1); }}
        .header {{ background: #1a1a2e; color: white; padding: 24px 32px; }}
        .header h2 {{ margin: 0; font-size: 1.2rem; }}
        .body {{ padding: 32px; color: #333; }}
        .body p {{ line-height: 1.7; }}
        table {{ width: 100%; border-collapse: collapse; margin: 20px 0; }}
        td {{ padding: 10px 14px; border-bottom: 1px solid #eee; font-size: 14px; }}
        td:first-child {{ color: #666; width: 40%; }}
        td:last-child {{ font-weight: 500; }}
        .actions {{ display: flex; gap: 16px; margin-top: 28px; }}
        .btn {{ display: inline-block; padding: 12px 28px; border-radius: 6px;
                text-decoration: none; font-weight: bold; font-size: 15px;
                text-align: center; }}
        .btn-approve {{ background: #2e7d32; color: white; }}
        .btn-reject {{ background: #c62828; color: white; }}
        .footer {{ background: #f9f9f9; padding: 16px 32px;
                   font-size: 12px; color: #999; border-top: 1px solid #eee; }}
    </style>
    </head>
    <body>
    <div class="container">
        <div class="header">
            <h2>🗓️ New Leave Request — Action Required</h2>
        </div>
        <div class="body">
            <p>Dear <strong>{manager['name']}</strong>,</p>
            <p>A leave request has been submitted and requires your approval.</p>

            <table>
                <tr><td>Employee</td><td>{leave['employee_name']} (ID: {leave['employee_id']})</td></tr>
                <tr><td>Department</td><td>{leave['department']}</td></tr>
                <tr><td>Leave Type</td><td>{leave['leave_type'].capitalize()}</td></tr>
                <tr><td>Start Date</td><td>{leave['start_date']}</td></tr>
                <tr><td>End Date</td><td>{leave['end_date']}</td></tr>
                <tr><td>Duration</td><td>{leave['duration_days']} day(s)</td></tr>
                <tr><td>Reason</td><td>{leave['reason']}</td></tr>
                <tr><td>Request ID</td><td>#{leave['id']}</td></tr>
            </table>

            <div class="actions">
                <a href="{approve_url}" class="btn btn-approve">✅ Approve</a>
                <a href="{reject_url}" class="btn btn-reject">❌ Reject</a>
            </div>
        </div>
        <div class="footer">
            Leave Agent System · Automated notification · Do not reply
        </div>
    </div>
    </body>
    </html>
    """

    send_email(
        to_email=manager["email"],
        subject=subject,
        body_text=body_text,
        body_html=body_html
    )


def notify_employee_decision(leave: dict, status: str, manager: dict):
    """Email employee when manager approves or rejects their request."""
    email_type = "approved" if status == "approved" else "rejected"
    subject, body = generate_email_content(
        email_type=email_type,
        leave=leave,
        manager=manager
    )

    # Generate HTML for employee email
    status_color = "#2e7d32" if status == "approved" else "#c62828"
    status_icon = "✅" if status == "approved" else "❌"
    status_text = "Approved" if status == "approved" else "Rejected"

    body_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
    <style>
        body {{ font-family: Arial, sans-serif; background: #f5f5f5; padding: 20px; }}
        .container {{ background: white; max-width: 560px; margin: 0 auto;
                      border-radius: 8px; overflow: hidden;
                      box-shadow: 0 2px 8px rgba(0,0,0,0.1); }}
        .header {{ background: {status_color}; color: white; padding: 24px 32px; }}
        .header h2 {{ margin: 0; font-size: 1.2rem; }}
        .body {{ padding: 32px; color: #333; }}
        .body p {{ line-height: 1.7; }}
        table {{ width: 100%; border-collapse: collapse; margin: 20px 0; }}
        td {{ padding: 10px 14px; border-bottom: 1px solid #eee; font-size: 14px; }}
        td:first-child {{ color: #666; width: 40%; }}
        td:last-child {{ font-weight: 500; }}
        .status-badge {{ display: inline-block; background: {status_color};
                         color: white; padding: 6px 16px; border-radius: 4px;
                         font-weight: bold; margin: 16px 0; }}
        .footer {{ background: #f9f9f9; padding: 16px 32px;
                   font-size: 12px; color: #999; border-top: 1px solid #eee; }}
    </style>
    </head>
    <body>
    <div class="container">
        <div class="header">
            <h2>{status_icon} Leave Request {status_text}</h2>
        </div>
        <div class="body">
            <p>Dear <strong>{leave['employee_name']}</strong>,</p>
            <p>{body}</p>

            <div class="status-badge">{status_icon} {status_text}</div>

            <table>
                <tr><td>Request ID</td><td>#{leave['id']}</td></tr>
                <tr><td>Leave Type</td><td>{leave['leave_type'].capitalize()}</td></tr>
                <tr><td>Start Date</td><td>{leave['start_date']}</td></tr>
                <tr><td>End Date</td><td>{leave['end_date']}</td></tr>
                <tr><td>Duration</td><td>{leave['duration_days']} day(s)</td></tr>
                <tr><td>Actioned by</td><td>{manager['name']}</td></tr>
            </table>

            <p>If you have any questions, please contact your manager directly.</p>
        </div>
        <div class="footer">
            Leave Agent System · Automated notification · Do not reply
        </div>
    </div>
    </body>
    </html>
    """

    # For demo: send to Mailtrap inbox using employee ID as identifier
    employee_email = os.getenv(
        "DEMO_EMPLOYEE_EMAIL",
        "employee@demo.com"
    )
    send_email(
        to_email=employee_email,
        subject=subject,
        body_text=body,
        body_html=body_html
    )