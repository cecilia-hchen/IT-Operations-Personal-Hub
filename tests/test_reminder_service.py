import unittest

from datetime import date, timedelta

from it_operations_hub.services.reminder_service import(
    get_deadline_status,
    get_task_summary,
)

class TestReminderService(unittest.TestCase):

    def make_task(self, days = None, status = "Open"):

        due_date = None

        if days is not None:
            due_date = (date.today() + timedelta(days=days)).isoformat()
        return {
            "status": status,
            "due_date": due_date,
        }

    def test_overdue(self):
        task = self.make_task(-1)
        self.assertEqual(get_deadline_status(task), "Overdue")

    def test_due_today(self):
        task = self.make_task(0)
        self.assertEqual(get_deadline_status(task), "Due Today")

    def test_upcoming(self):
        task = self.make_task(3)
        self.assertEqual(get_deadline_status(task), "Upcoming")

    def test_scheduled(self):
        task = self.make_task(4)
        self.assertEqual(get_deadline_status(task), "Scheduled")

    def test_no_deadline(self):
        task = self.make_task()
        self.assertEqual(get_deadline_status(task), "No Deadline")

    def test_completed(self):
        task = self.make_task(-1, "Completed")
        self.assertEqual(get_deadline_status(task), "Completed")

    def test_task_summary(self):
        tasks = [
            self.make_task(-1),  # Overdue
            self.make_task(0),   # Due Today
            self.make_task(3),   # Upcoming
            self.make_task(4),   # Scheduled
            self.make_task(),    # No Deadline
            self.make_task(-1, "Completed"),  # Completed
        ]

        summary = get_task_summary(tasks)

        self.assertEqual(summary["total"], 6)
        self.assertEqual(summary["open"], 5)  # All except the completed one
        self.assertEqual(summary["completed"], 1)
        self.assertEqual(summary["overdue"], 1)
        self.assertEqual(summary["due_today"], 1)
        self.assertEqual(summary["upcoming"], 1)

if __name__ == "__main__":
    unittest.main()