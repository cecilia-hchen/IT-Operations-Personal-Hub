from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QFormLayout,
    QLabel,
    QLineEdit,
    QTextEdit,
    QComboBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QAbstractItemView,
    QMessageBox,
)

from it_operations_hub.services.knowledge_service import (
    create_article,
    get_article,
    update_article,
    delete_article,
    search_articles,
)


class KnowledgePage(QWidget):

    def __init__(self):
        super().__init__()

        self.selected_article_id = None

        self.setup_ui()
        self.load_articles()

    def setup_ui(self):
        """Build the knowledge base interface."""

        layout = QVBoxLayout(self)

        # Page heading
        heading = QLabel("Knowledge Base")
        heading.setStyleSheet(
            "font-size: 24px; font-weight: bold;"
        )

        layout.addWidget(heading)

        subtitle = QLabel(
            "Create, manage and search IT "
            "troubleshooting articles."
        )

        layout.addWidget(subtitle)

        # Article form
        form_layout = QFormLayout()

        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText(
            "Enter article title"
        )

        self.category_input = QComboBox()

        self.category_input.addItems([
            "Networking",
            "Endpoint Management",
            "Identity & Access",
            "Cloud",
            "Cybersecurity",
            "Hardware",
            "Software",
            "Other",
        ])

        self.content_input = QTextEdit()

        self.content_input.setPlaceholderText(
            "Enter troubleshooting steps or solutions..."
        )

        self.content_input.setMinimumHeight(120)

        form_layout.addRow(
            "Title:", self.title_input
        )

        form_layout.addRow(
            "Category:", self.category_input
        )

        form_layout.addRow(
            "Content:", self.content_input
        )

        layout.addLayout(form_layout)

        # Action buttons
        button_layout = QHBoxLayout()

        self.add_button = QPushButton("Add Article")
        self.update_button = QPushButton("Update Article")
        self.delete_button = QPushButton("Delete Article")
        self.clear_button = QPushButton("Clear Form")

        self.update_button.setEnabled(False)
        self.delete_button.setEnabled(False)

        button_layout.addWidget(self.add_button)
        button_layout.addWidget(self.update_button)
        button_layout.addWidget(self.delete_button)
        button_layout.addWidget(self.clear_button)

        layout.addLayout(button_layout)

        # Search input
        self.search_input = QLineEdit()

        self.search_input.setPlaceholderText(
            "Search by title, category or content..."
        )

        layout.addWidget(self.search_input)

        # Article table
        self.article_table = QTableWidget()

        self.article_table.setColumnCount(4)

        self.article_table.setHorizontalHeaderLabels([
            "ID",
            "Title",
            "Category",
            "Updated At (UTC)",
        ])

        self.article_table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )

        self.article_table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )

        self.article_table.setSelectionMode(
            QAbstractItemView.SelectionMode.SingleSelection
        )

        header = self.article_table.horizontalHeader()

        header.setSectionResizeMode(
            0, QHeaderView.ResizeMode.ResizeToContents
        )

        header.setSectionResizeMode(
            1, QHeaderView.ResizeMode.Stretch
        )

        header.setSectionResizeMode(
            2, QHeaderView.ResizeMode.ResizeToContents
        )

        header.setSectionResizeMode(
            3, QHeaderView.ResizeMode.ResizeToContents
        )

        layout.addWidget(self.article_table, 1)

        # Article counter
        self.count_label = QLabel("Total articles: 0")

        layout.addWidget(self.count_label)

        # Connect signals to methods
        self.add_button.clicked.connect(
            self.add_article
        )

        self.update_button.clicked.connect(
            self.edit_article
        )

        self.delete_button.clicked.connect(
            self.remove_article
        )

        self.clear_button.clicked.connect(
            self.clear_form
        )

        self.search_input.textChanged.connect(
            self.load_articles
        )

        self.article_table.cellClicked.connect(
            self.select_article
        )

    def load_articles(self):
        """Load articles matching the search keyword."""

        keyword = self.search_input.text()

        articles = search_articles(keyword)

        self.clear_form()

        self.article_table.setRowCount(len(articles))

        for row, article in enumerate(articles):

            values = [
                article["id"],
                article["title"],
                article["category"],
                article["updated_at"],
            ]

            for column, value in enumerate(values):

                item = QTableWidgetItem(str(value))

                self.article_table.setItem(
                    row, column, item
                )

        self.count_label.setText(
            f"Matching articles: {len(articles)}"
        )

    def get_form_data(self):
        """Retrieve values from the article form."""

        return (
            self.title_input.text().strip(),
            self.category_input.currentText(),
            self.content_input.toPlainText().strip(),
        )

    def add_article(self):
        """Create an article using the form values."""

        try:
            title, category, content = self.get_form_data()

            create_article(title, category, content)

            self.load_articles()

            QMessageBox.information(
                self,
                "Success",
                "Article created successfully.",
            )

        except ValueError as error:

            QMessageBox.warning(
                self,
                "Invalid Input",
                str(error),
            )

    def select_article(self, row, column):
        """Load a selected article into the form."""

        id_item = self.article_table.item(row, 0)

        if id_item is None:
            return

        article_id = int(id_item.text())

        article = get_article(article_id)

        if article is None:
            return

        self.selected_article_id = article_id

        self.title_input.setText(article["title"])

        self.category_input.setCurrentText(
            article["category"]
        )

        self.content_input.setPlainText(
            article["content"]
        )

        self.update_button.setEnabled(True)
        self.delete_button.setEnabled(True)
        self.add_button.setEnabled(False)

    def edit_article(self):
        """Update the selected article."""

        if self.selected_article_id is None:
            return

        try:
            title, category, content = self.get_form_data()

            success = update_article(
                self.selected_article_id,
                title,
                category,
                content,
            )

            self.load_articles()

            if success:
                QMessageBox.information(
                    self,
                    "Success",
                    "Article updated successfully.",
                )
            else:
                QMessageBox.warning(
                    self,
                    "Not Found",
                    "Article no longer exists.",
                )

        except ValueError as error:

            QMessageBox.warning(
                self,
                "Invalid Input",
                str(error),
            )

    def remove_article(self):
        """Delete the selected article after confirmation."""

        if self.selected_article_id is None:
            return

        answer = QMessageBox.question(
            self,
            "Confirm Deletion",
            "Are you sure you want to delete this article?",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )

        if answer == QMessageBox.StandardButton.Yes:

            success = delete_article(
                self.selected_article_id
            )

            self.load_articles()

            if not success:
                QMessageBox.warning(
                    self,
                    "Not Found",
                    "Article no longer exists.",
                )

    def clear_form(self):
        """Reset the form and selected article."""

        self.selected_article_id = None

        self.title_input.clear()
        self.content_input.clear()
        self.category_input.setCurrentIndex(0)

        self.article_table.clearSelection()

        self.add_button.setEnabled(True)
        self.update_button.setEnabled(False)
        self.delete_button.setEnabled(False)