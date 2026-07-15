from dotenv import load_dotenv
load_dotenv()
import anthropic
import json
import re
from datetime import datetime


client = anthropic.Anthropic()

def extract_leave_details(user_message: str) -> dict:
    prompt = f"""
You are a leave request assistant. Extract leave details from the user's message.

Return ONLY a JSON object with these exact fields:
{{
    "employee_name": "name if mentioned, otherwise Unknown",
    "leave_type": "annual/medical/emergency/unpaid",
    "start_date": "YYYY-MM-DD format",
    "end_date": "YYYY-MM-DD format",
    "duration_days": number of working days,
    "reason": "reason if mentioned, otherwise Not specified"
}}

Today's date is {datetime.now().strftime("%Y-%m-%d")}.
If any detail is missing or unclear, make a reasonable assumption.
Return ONLY the JSON, no explanation.

User message: {user_message}
"""

    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=500,
        messages=[
            {"role": "user", "content": prompt}
        ]
    )

    raw = response.content[0].text.strip()

    # Clean up in case Claude wraps in markdown
    raw = re.sub(r"```json|```", "", raw).strip()

    result = json.loads(raw)
    return result


def generate_confirmation(details: dict, request_id: int) -> str:
    prompt = f"""
You are a friendly HR assistant. Generate a warm, brief confirmation message for this leave request.

Leave details:
- Request ID: {request_id}
- Employee: {details['employee_name']}
- Leave Type: {details['leave_type']}
- From: {details['start_date']}
- To: {details['end_date']}
- Duration: {details['duration_days']} days
- Reason: {details['reason']}

Keep it under 4 sentences. Mention the request ID so they can track it.
"""

    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=200,
        messages=[
            {"role": "user", "content": prompt}
        ]
    )

    return response.content[0].text.strip()

def generate_email_content(email_type: str, leave: dict, manager: dict) -> tuple:
    """Generate email subject and body using Claude."""

    if email_type == "new_request":
        prompt = f"""
You are an HR system assistant. Write a professional email to a manager 
notifying them of a new leave request.

Manager name: {manager['name']}
Employee name: {leave['employee_name']}
Employee ID: {leave['employee_id']}
Department: {leave['department']}
Leave type: {leave['leave_type']}
Start date: {leave['start_date']}
End date: {leave['end_date']}
Duration: {leave['duration_days']} days
Reason: {leave['reason']}
Request ID: {leave['id']}

Write a clear, professional email. Keep it under 150 words.
End with: "Please log in to the Leave Agent system to approve or reject this request."

Return ONLY in this format:
SUBJECT: <subject line>
BODY: <email body>
"""

    elif email_type == "approved":
        prompt = f"""
You are an HR system assistant. Write a warm approval email to an employee.

Employee name: {leave['employee_name']}
Leave type: {leave['leave_type']}
Start date: {leave['start_date']}
End date: {leave['end_date']}
Duration: {leave['duration_days']} days
Approved by: {manager['name']}
Request ID: {leave['id']}

Write a warm, professional approval email. Keep it under 100 words.

Return ONLY in this format:
SUBJECT: <subject line>
BODY: <email body>
"""

    else:  # rejected
        prompt = f"""
You are an HR system assistant. Write a professional rejection email to an employee.

Employee name: {leave['employee_name']}
Leave type: {leave['leave_type']}
Start date: {leave['start_date']}
End date: {leave['end_date']}
Duration: {leave['duration_days']} days
Rejected by: {manager['name']}
Request ID: {leave['id']}

Write a professional, empathetic rejection email. Keep it under 100 words.
Encourage them to discuss with their manager if needed.

Return ONLY in this format:
SUBJECT: <subject line>
BODY: <email body>
"""

    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=300,
        messages=[{"role": "user", "content": prompt}]
    )

    raw = response.content[0].text.strip()

    # Parse subject and body
    lines = raw.split("\n")
    subject = ""
    body_lines = []
    in_body = False

    for line in lines:
        if line.startswith("SUBJECT:"):
            subject = line.replace("SUBJECT:", "").strip()
        elif line.startswith("BODY:"):
            in_body = True
            first = line.replace("BODY:", "").strip()
            if first:
                body_lines.append(first)
        elif in_body:
            body_lines.append(line)

    body = "\n".join(body_lines).strip()
    return subject, body