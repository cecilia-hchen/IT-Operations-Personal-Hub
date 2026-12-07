from PySide6.QtCore import QDate

from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QFormLayout,
    QLabel,
    QLineEdit,
    QTextEdit,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QMessageBox,
    QHeaderView,
    QComboBox,
    QDateEdit,
    QCheckBox,
)

from it_operations_hub.services.task_service import (
    create_task,
    get_all_tasks,
    update_task_status,
    delete_task,
)

from it_operations_hub.services.reminder_service import (
    get_deadline_status,
    get_task_summary,
)

from PySide6.QtGui import QColor

DEADLINE_COLORS = {
    "Overdue": "#EF5350",
    "Due Today": "#FFA726",
    "Upcoming": "#FFD54F",
    "Scheduled": "#90CAF9",
    "Completed": "#66BB6A",
    "No Deadline": "#BDBDBD",
}

class TaskPage(QWidget):
    def __init__(self):
        super().__init__()

        layout = QVBoxLayout(self)

        # Page title
        title = QLabel("Task Manager")
        title.setStyleSheet(
            "font-size: 24px; font-weight: bold;"
        )
        layout.addWidget(title)

                # Dashboard
        dashboard_layout = QHBoxLayout()

        self.summary_labels = {}

        dashboard_items = [
            ("total", "Total Tasks", "#BDBDBD"),
            ("open", "Open", "#90CAF9"),
            ("completed", "Completed", "#66BB6A"),
            ("overdue", "Overdue", "#EF5350"),
            ("due_today", "Due Today", "#FFA726"),
            ("upcoming", "Upcoming", "#FFD54F"),
        ]

        for key, name, color in dashboard_items:

            label = QLabel(f"{name}\n0")

            label.setStyleSheet(
                f"""
                QLabel {{
                    background-color: #252525;
                    color: {color};
                    font-size: 18px;
                    font-weight: bold;
                    padding: 15px;
                    border-radius: 8px;
                }}
                """
            )

            self.summary_labels[key] = label
            dashboard_layout.addWidget(label)

        layout.addLayout(dashboard_layout)

        # Task creation form
        form = QFormLayout()

        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText("Enter task title")

        self.description_input = QTextEdit()
        self.description_input.setPlaceholderText(
            "Enter task description (optional)"
        )
        self.description_input.setMaximumHeight(80)

        self.priority_input = QComboBox()
        self.priority_input.addItems(
            ["Low", "Medium", "High"]
        )
        self.priority_input.setCurrentText("Medium")

        self.due_date_checkbox = QCheckBox("Set due date")

        self.due_date_input = QDateEdit()
        self.due_date_input.setCalendarPopup(True)
        self.due_date_input.setDate(QDate.currentDate())
        self.due_date_input.setDisplayFormat("yyyy-MM-dd")
        self.due_date_input.setEnabled(False)

        self.due_date_checkbox.toggled.connect(
            self.due_date_input.setEnabled
        )

        date_layout = QHBoxLayout()
        date_layout.addWidget(self.due_date_checkbox)
        date_layout.addWidget(self.due_date_input)

        form.addRow("Title:", self.title_input)
        form.addRow("Description:", self.description_input)
        form.addRow("Priority:", self.priority_input)
        form.addRow("Due Date:", date_layout)

        layout.addLayout(form)

        add_button = QPushButton("Add Task")
        add_button.clicked.connect(self.add_task)
        layout.addWidget(add_button)

        # Task table
        self.table = QTableWidget()
        self.table.setColumnCount(7)

        self.table.setHorizontalHeaderLabels(
            [
                "ID",
                "Title",
                "Description",
                "Priority",
                "Status",
                "Due Date",
                "Deadline Status",
            ]
        )

        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        self.table.horizontalHeader().setSectionResizeMode(
            0, QHeaderView.ResizeMode.ResizeToContents
        )

        self.table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )

        self.table.setSelectionMode(
            QTableWidget.SelectionMode.SingleSelection
        )

        self.table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )

        self.table.verticalHeader().setVisible(False)
        self.table.setAlternatingRowColors(True)

        layout.addWidget(self.table)

        # Action buttons
        actions = QHBoxLayout()

        complete_button = QPushButton("Mark Completed")
        complete_button.clicked.connect(self.complete_task)

        delete_button = QPushButton("Delete Task")
        delete_button.clicked.connect(self.remove_task)

        actions.addWidget(complete_button)
        actions.addWidget(delete_button)

        layout.addLayout(actions)

        self.load_tasks()

    def load_tasks(self):
        tasks = get_all_tasks()
        self.table.setRowCount(len(tasks))

        for row, task in enumerate(tasks):

            deadline_status = get_deadline_status(task)

            values = [
                task["id"],
                task["title"],
                task["description"] or "",
                task["priority"],
                task["status"],
                task["due_date"] or "",
                deadline_status,
            ]

            for column, value in enumerate(values):

                item = QTableWidgetItem(str(value))

                if column == 6:
                    color = DEADLINE_COLORS.get(
                        deadline_status, "#BDBDBD"
                    )
                    item.setForeground(QColor(color))

                self.table.setItem(row, column, item)
                
        self.update_dashboard(tasks)

    def update_dashboard(self, tasks):

        summary = get_task_summary(tasks)

        names = {
            "total": "Total Tasks",
            "open": "Open",
            "completed": "Completed",
            "overdue": "Overdue",
            "due_today": "Due Today",
            "upcoming": "Upcoming",
        }

        for key, label in self.summary_labels.items():

            label.setText(
                f"{names[key]}\n{summary[key]}"
            )

    def add_task(self):
        title = self.title_input.text().strip()

        description = (
            self.description_input.toPlainText().strip()
        )

        priority = self.priority_input.currentText()

        due_date = None

        if self.due_date_checkbox.isChecked():
            due_date = self.due_date_input.date().toString(
                "yyyy-MM-dd"
            )

        if not title:
            QMessageBox.warning(
                self,
                "Validation",
                "Please enter a task title.",
            )
            return

        create_task(
            title=title,
            description=description,
            priority=priority,
            due_date=due_date,
        )

        # Reset the form
        self.title_input.clear()
        self.description_input.clear()
        self.priority_input.setCurrentText("Medium")
        self.due_date_checkbox.setChecked(False)
        self.due_date_input.setDate(QDate.currentDate())

        self.load_tasks()

    def get_selected_task_id(self):
        row = self.table.currentRow()

        if row < 0 or not self.table.selectedItems():
            QMessageBox.warning(
                self,
                "Selection",
                "Please select a task.",
            )
            return None

        item = self.table.item(row, 0)

        return int(item.text())

    def complete_task(self):
        task_id = self.get_selected_task_id()

        if task_id is None:
            return

        update_task_status(task_id, "Completed")

        self.load_tasks()

    def remove_task(self):
        task_id = self.get_selected_task_id()

        if task_id is None:
            return

        answer = QMessageBox.question(
            self,
            "Confirm Delete",
            "Are you sure you want to delete this task?",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )

        if answer == QMessageBox.StandardButton.Yes:
            delete_task(task_id)
            self.load_tasks()