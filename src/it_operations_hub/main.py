import sys

from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QLabel,
    QPushButton,
    QStackedWidget,
)

from it_operations_hub.database.db import (
    initialize_database,
)

from it_operations_hub.ui.task_page import TaskPage
from it_operations_hub.ui.knowledge_page import KnowledgePage

# Day 5: Import Asset Management page
from it_operations_hub.ui.asset_page import AssetPage


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle(
            "IT Operations Personal Hub"
        )

        # Day 5: Increase window size
        self.resize(1280, 850)

        # Main container
        central_widget = QWidget()

        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout(central_widget)

        # Navigation sidebar
        sidebar = QWidget()

        sidebar.setFixedWidth(180)

        sidebar_layout = QVBoxLayout(sidebar)

        app_label = QLabel("IT Operations Hub")

        app_label.setStyleSheet(
            "font-size: 16px; font-weight: bold;"
        )

        sidebar_layout.addWidget(app_label)

        self.task_button = QPushButton("Task Manager")

        self.knowledge_button = QPushButton(
            "Knowledge Base"
        )

        # Day 5: Asset Management navigation button
        self.asset_button = QPushButton(
            "Asset Management"
        )

        sidebar_layout.addWidget(self.task_button)

        sidebar_layout.addWidget(
            self.knowledge_button
        )

        # Day 5: Add button to sidebar
        sidebar_layout.addWidget(self.asset_button)

        sidebar_layout.addStretch()

        # Page container
        self.pages = QStackedWidget()

        self.task_page = TaskPage()

        self.knowledge_page = KnowledgePage()

        # Day 5: Initialize Asset Management page
        self.asset_page = AssetPage()

        self.pages.addWidget(self.task_page)

        self.pages.addWidget(self.knowledge_page)

        # Day 5: Register Asset Management page
        self.pages.addWidget(self.asset_page)

        # Navigation signals
        self.task_button.clicked.connect(
            lambda: self.pages.setCurrentWidget(
                self.task_page
            )
        )

        self.knowledge_button.clicked.connect(
            lambda: self.pages.setCurrentWidget(
                self.knowledge_page
            )
        )

        # Day 5: Connect Asset Management navigation
        self.asset_button.clicked.connect(
            lambda: self.pages.setCurrentWidget(
                self.asset_page
            )
        )

        # Assemble main window
        main_layout.addWidget(sidebar)

        main_layout.addWidget(self.pages, 1)

        self.pages.setCurrentWidget(self.task_page)


def main():

    app = QApplication(sys.argv)

    initialize_database()

    window = MainWindow()

    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()