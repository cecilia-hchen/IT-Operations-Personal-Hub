from datetime import date

UPCOMING_DAYS = 3

def get_deadline_status(task):
    """Determine the deadline status of a task."""
    
    if task["status"] == "Completed":
        return "Completed"

    if not task["due_date"]:
        return "No Deadline"
        
    due_date = date.fromisoformat(task["due_date"])
    today = date.today()

    days_remaining = (due_date - today).days

    if days_remaining < 0:
        return "Overdue"
    
    elif days_remaining == 0:
        return "Due Today"
    
    elif days_remaining <= UPCOMING_DAYS:
        return "Upcoming"

    else:
        return "Scheduled"

def get_task_summary(tasks):
    """Generate a summary of task deadline statuses."""

    summary = {
        "total": len(tasks),
        "open": 0,
        "completed": 0,
        "overdue": 0,
        "due_today": 0,
        "upcoming": 0,
    }

    for task in tasks:

        deadline_status = get_deadline_status(task)

        # Count task status
        if task["status"] == "Completed":
            summary["completed"] += 1

        elif task["status"] == "Open":
            summary["open"] += 1

        # Count deadline status
        if deadline_status == "Overdue":
            summary["overdue"] += 1

        elif deadline_status == "Due Today":
            summary["due_today"] += 1

        elif deadline_status == "Upcoming":
            summary["upcoming"] += 1

    return summary