from dotenv import load_dotenv
load_dotenv()

import secrets
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi.responses import HTMLResponse
from database import (
    init_db,
    get_employee_by_id,
    get_manager_by_department,
    get_all_departments,
    save_leave_request,
    get_all_requests,
    get_pending_requests,
    get_request_by_id,
    get_request_by_token,
    update_request_status
)
from agent import extract_leave_details, generate_confirmation
from email_service import notify_manager_new_request, notify_employee_decision

# Initialise database on startup
init_db()

app = FastAPI(title="Leave Agent API")

# ── Request models ──────────────────────────────────────────
class EmployeeLogin(BaseModel):
    employee_id: int

class LeaveMessage(BaseModel):
    message: str
    employee_id: int

class ApprovalAction(BaseModel):
    manager_note: str = ""

# ── Routes ──────────────────────────────────────────────────

@app.get("/")
def root():
    return {"status": "Leave Agent API is running"}


@app.post("/login")
def login(data: EmployeeLogin):
    """Look up employee by ID and return their profile + role."""
    employee = get_employee_by_id(data.employee_id)
    if not employee:
        raise HTTPException(
            status_code=404,
            detail=f"Employee ID {data.employee_id} not found."
        )
    # Only look up manager for employees, not managers themselves
    manager = None
    if employee["role"] == "employee":
        manager = get_manager_by_department(employee["department"])

    return {
        "success": True,
        "employee": employee,
        "assigned_manager": manager
    }


@app.get("/departments")
def departments():
    """Return all available departments."""
    try:
        dept_list = get_all_departments()
        return {"departments": dept_list}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/submit-leave")
def submit_leave(request: LeaveMessage):
    """
    Receive natural language message,
    look up employee by ID,
    extract details via Claude,
    route to correct manager,
    save to database.
    """
    try:
        # Step 1: Look up employee by ID
        employee = get_employee_by_id(request.employee_id)
        if not employee:
            raise HTTPException(
                status_code=404,
                detail=f"Employee ID {request.employee_id} not found."
            )

        # Step 2: Look up manager by department
        manager = get_manager_by_department(employee["department"])
        if not manager:
            raise HTTPException(
                status_code=404,
                detail=f"No manager found for department: {employee['department']}"
            )

        # Step 3: Claude extracts leave details
        details = extract_leave_details(request.message)

        # Step 4: Override name with database value — never trust user input
        details["employee_name"] = employee["name"]

        # Step 5: Generate secure approval token
        approval_token = secrets.token_urlsafe(32)

        # Step 6: Save to database
        request_id = save_leave_request(
            employee_id=employee["employee_id"],
            employee_name=employee["name"],
            department=employee["department"],
            manager_name=manager["name"],
            leave_type=details["leave_type"],
            start_date=details["start_date"],
            end_date=details["end_date"],
            duration_days=details["duration_days"],
            reason=details["reason"],
            approval_token=approval_token
        )

        # Step 7: Claude generates friendly confirmation
        confirmation = generate_confirmation(details, request_id)

        # Step 8: Email manager about new request
        leave_record = {
            "id": request_id,
            "employee_id": employee["employee_id"],
            "employee_name": employee["name"],
            "department": employee["department"],
            "leave_type": details["leave_type"],
            "start_date": details["start_date"],
            "end_date": details["end_date"],
            "duration_days": details["duration_days"],
            "reason": details["reason"],
            "approval_token": approval_token
        }
        try:
            notify_manager_new_request(leave_record, manager)
        except Exception as email_err:
            print(f"Email warning: {email_err}")

        return {
            "success": True,
            "request_id": request_id,
            "extracted_details": details,
            "assigned_manager": manager,
            "confirmation_message": confirmation
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/all-requests")
def all_requests():
    """Return all leave requests."""
    try:
        rows = get_all_requests()
        return {"requests": _format_rows(rows)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/pending-requests")
def pending_requests():
    """Return only pending leave requests."""
    try:
        rows = get_pending_requests()
        return {"requests": _format_rows(rows)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/approve/{request_id}")
def approve_request(request_id: int, action: ApprovalAction):
    """Approve a leave request."""
    try:
        leave = get_request_by_id(request_id)
        if not leave:
            raise HTTPException(status_code=404, detail="Request not found.")
        if leave["status"] != "pending":
            raise HTTPException(
                status_code=400,
                detail=f"Request already {leave['status']}."
            )
        update_request_status(request_id, "approved")

        # Email employee about approval
        manager_info = get_manager_by_department(leave["department"])
        try:
            notify_employee_decision(leave, "approved", manager_info)
        except Exception as email_err:
            print(f"Email warning: {email_err}")

        return {
            "success": True,
            "request_id": request_id,
            "status": "approved",
            "employee_name": leave["employee_name"]
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/reject/{request_id}")
def reject_request(request_id: int, action: ApprovalAction):
    """Reject a leave request."""
    try:
        leave = get_request_by_id(request_id)
        if not leave:
            raise HTTPException(status_code=404, detail="Request not found.")
        if leave["status"] != "pending":
            raise HTTPException(
                status_code=400,
                detail=f"Request already {leave['status']}."
            )
        update_request_status(request_id, "rejected")

        # Email employee about rejection
        manager_info = get_manager_by_department(leave["department"])
        try:
            notify_employee_decision(leave, "rejected", manager_info)
        except Exception as email_err:
            print(f"Email warning: {email_err}")

        return {
            "success": True,
            "request_id": request_id,
            "status": "rejected",
            "employee_name": leave["employee_name"]
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/approve-via-email/{token}", response_class=HTMLResponse)
def approve_via_email(token: str):
    """One-click approval from email link."""
    leave = get_request_by_token(token)
    if not leave:
        return HTMLResponse(content=_result_page(
            "❌ Invalid Link",
            "This approval link is invalid or has already been used.",
            "error"
        ))
    if leave["status"] != "pending":
        return HTMLResponse(content=_result_page(
            f"⚠️ Already {leave['status'].capitalize()}",
            f"This request has already been {leave['status']}.",
            "warning"
        ))

    update_request_status(leave["id"], "approved")
    manager_info = get_manager_by_department(leave["department"])

    try:
        notify_employee_decision(leave, "approved", manager_info)
    except Exception as e:
        print(f"Email warning: {e}")

    return HTMLResponse(content=_result_page(
        "✅ Request Approved",
        f"{leave['employee_name']}'s {leave['leave_type']} leave "
        f"from {leave['start_date']} to {leave['end_date']} "
        f"has been approved. {leave['employee_name']} has been notified.",
        "success"
    ))


@app.get("/reject-via-email/{token}", response_class=HTMLResponse)
def reject_via_email(token: str):
    """One-click rejection from email link."""
    leave = get_request_by_token(token)
    if not leave:
        return HTMLResponse(content=_result_page(
            "❌ Invalid Link",
            "This rejection link is invalid or has already been used.",
            "error"
        ))
    if leave["status"] != "pending":
        return HTMLResponse(content=_result_page(
            f"⚠️ Already {leave['status'].capitalize()}",
            f"This request has already been {leave['status']}.",
            "warning"
        ))

    update_request_status(leave["id"], "rejected")
    manager_info = get_manager_by_department(leave["department"])

    try:
        notify_employee_decision(leave, "rejected", manager_info)
    except Exception as e:
        print(f"Email warning: {e}")

    return HTMLResponse(content=_result_page(
        "❌ Request Rejected",
        f"{leave['employee_name']}'s {leave['leave_type']} leave "
        f"from {leave['start_date']} to {leave['end_date']} "
        f"has been rejected. {leave['employee_name']} has been notified.",
        "error"
    ))


def _result_page(title: str, message: str, status: str) -> str:
    """Generate a simple HTML result page for email link actions."""
    colors = {
        "success": "#2e7d32",
        "error":   "#c62828",
        "warning": "#f57f17"
    }
    color = colors.get(status, "#333")
    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>{title}</title>
        <style>
            body {{
                font-family: Arial, sans-serif;
                display: flex;
                justify-content: center;
                align-items: center;
                min-height: 100vh;
                margin: 0;
                background: #f5f5f5;
            }}
            .card {{
                background: white;
                padding: 3rem;
                border-radius: 8px;
                box-shadow: 0 2px 12px rgba(0,0,0,0.1);
                max-width: 480px;
                text-align: center;
            }}
            h1 {{ color: {color}; font-size: 1.8rem; margin-bottom: 1rem; }}
            p {{ color: #555; line-height: 1.6; font-size: 1rem; }}
            .badge {{
                display: inline-block;
                background: {color};
                color: white;
                padding: 4px 12px;
                border-radius: 4px;
                font-size: 0.8rem;
                margin-top: 1.5rem;
            }}
        </style>
    </head>
    <body>
        <div class="card">
            <h1>{title}</h1>
            <p>{message}</p>
            <div class="badge">Leave Agent System</div>
        </div>
    </body>
    </html>
    """

# ── Helper ──────────────────────────────────────────────────
def _format_rows(rows):
    result = []
    for row in rows:
        result.append({
            "id": row[0],
            "employee_id": row[1],
            "employee_name": row[2],
            "department": row[3],
            "manager_name": row[4],
            "leave_type": row[5],
            "start_date": row[6],
            "end_date": row[7],
            "duration_days": row[8],
            "reason": row[9],
            "status": row[10],
            "submitted_at": row[11]
        })
    return result