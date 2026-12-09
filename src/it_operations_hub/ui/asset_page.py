from PySide6.QtCore import Qt
from PySide6.QtGui import QColor

from PySide6.QtWidgets import (
    QWidget,
    QLabel,
    QLineEdit,
    QTextEdit,
    QComboBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QHBoxLayout,
    QFormLayout,
    QGridLayout,
    QHeaderView,
    QAbstractItemView,
    QMessageBox,
    QFrame,
)

from it_operations_hub.services.asset_service import (
    ASSET_STATUSES,
    create_asset,
    get_asset,
    update_asset,
    delete_asset,
    search_assets,
    get_asset_summary,
)


STATUS_COLORS = {
    "Available": "#81C784",
    "Assigned": "#90CAF9",
    "Returned": "#FFB74D",
    "Refurbishing": "#CE93D8",
    "Retired": "#9E9E9E",
}


class AssetPage(QWidget):

    def __init__(self):
        super().__init__()

        self.selected_asset_id = None
        self.summary_labels = {}

        self.setup_ui()
        self.refresh_assets()

    def setup_ui(self):
        layout = QVBoxLayout(self)

        # Page heading
        heading = QLabel("Asset Management")
        heading.setStyleSheet(
            "font-size: 24px; font-weight: bold;"
        )

        subtitle = QLabel(
            "Track and manage IT assets "
            "throughout their lifecycle."
        )

        layout.addWidget(heading)
        layout.addWidget(subtitle)

        # Asset summary dashboard
        dashboard = QGridLayout()

        summary_items = [
            ("total", "Total Assets", "#CCCCCC"),
            ("available", "Available", "#81C784"),
            ("assigned", "Assigned", "#90CAF9"),
            ("returned", "Returned", "#FFB74D"),
            ("refurbishing", "Refurbishing", "#CE93D8"),
            ("retired", "Retired", "#9E9E9E"),
        ]

        for index, (key, title, color) in enumerate(
            summary_items
        ):
            card = QFrame()

            card.setStyleSheet(
                "QFrame {"
                "background-color: #262626;"
                "border-radius: 8px;"
                "}"
            )

            card_layout = QVBoxLayout(card)

            title_label = QLabel(title)
            value_label = QLabel("0")

            title_label.setStyleSheet(
                f"color: {color}; font-weight: bold;"
            )

            value_label.setStyleSheet(
                f"color: {color};"
                "font-size: 22px;"
                "font-weight: bold;"
            )

            card_layout.addWidget(title_label)
            card_layout.addWidget(value_label)

            self.summary_labels[key] = value_label

            dashboard.addWidget(
                card, index // 3, index % 3
            )

        layout.addLayout(dashboard)

        # Asset input form
        form = QFormLayout()

        self.asset_tag_input = QLineEdit()
        self.asset_tag_input.setPlaceholderText(
            "e.g. IT-0001"
        )

        self.device_type_input = QComboBox()
        self.device_type_input.addItems([
            "Laptop",
            "Desktop",
            "Monitor",
            "Mobile Device",
            "Docking Station",
            "Peripheral",
            "Other",
        ])

        self.model_input = QLineEdit()
        self.model_input.setPlaceholderText(
            "Enter device model"
        )

        self.serial_input = QLineEdit()
        self.serial_input.setPlaceholderText(
            "Enter serial number (optional)"
        )

        self.assigned_to_input = QLineEdit()
        self.assigned_to_input.setPlaceholderText(
            "Enter assigned user (optional)"
        )

        self.status_input = QComboBox()
        self.status_input.addItems(ASSET_STATUSES)

        self.notes_input = QTextEdit()
        self.notes_input.setPlaceholderText(
            "Enter asset notes (optional)"
        )
        self.notes_input.setMaximumHeight(70)

        form.addRow("Asset Tag:", self.asset_tag_input)
        form.addRow("Device Type:", self.device_type_input)
        form.addRow("Model:", self.model_input)
        form.addRow("Serial Number:", self.serial_input)
        form.addRow("Assigned To:", self.assigned_to_input)
        form.addRow("Status:", self.status_input)
        form.addRow("Notes:", self.notes_input)

        form.setFieldGrowthPolicy(
            QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow
        )

        layout.addLayout(form)

        # Action buttons
        button_layout = QHBoxLayout()

        self.add_button = QPushButton("Add Asset")
        self.update_button = QPushButton("Update Asset")
        self.delete_button = QPushButton("Delete Asset")
        self.clear_button = QPushButton("Clear Form")

        self.add_button.clicked.connect(self.add_asset)
        self.update_button.clicked.connect(self.edit_asset)
        self.delete_button.clicked.connect(self.remove_asset)
        self.clear_button.clicked.connect(self.clear_form)

        button_layout.addWidget(self.add_button)
        button_layout.addWidget(self.update_button)
        button_layout.addWidget(self.delete_button)
        button_layout.addWidget(self.clear_button)

        layout.addLayout(button_layout)

        # Search field
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText(
            "Search by asset tag, model, serial number, "
            "assigned user or status..."
        )

        self.search_input.textChanged.connect(
            self.on_search_changed
        )

        layout.addWidget(self.search_input)

        # Asset table
        self.table = QTableWidget()

        self.table.setColumnCount(8)

        self.table.setHorizontalHeaderLabels([
            "ID",
            "Asset Tag",
            "Device Type",
            "Model",
            "Serial Number",
            "Assigned To",
            "Status",
            "Updated At (UTC)",
        ])

        self.table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )

        self.table.setSelectionMode(
            QAbstractItemView.SelectionMode.SingleSelection
        )

        self.table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )

        self.table.setAlternatingRowColors(True)

        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        self.table.horizontalHeader().setSectionResizeMode(
            0, QHeaderView.ResizeMode.ResizeToContents
        )

        self.table.itemSelectionChanged.connect(
            self.load_selected_asset
        )

        layout.addWidget(self.table, 1)

        self.result_label = QLabel("Matching assets: 0")
        layout.addWidget(self.result_label)

        self.update_button.setEnabled(False)
        self.delete_button.setEnabled(False)

    def get_form_data(self):
        """Return asset information from the form."""

        return {
            "asset_tag": self.asset_tag_input.text(),
            "device_type": self.device_type_input.currentText(),
            "model": self.model_input.text(),
            "serial_number": self.serial_input.text(),
            "assigned_to": self.assigned_to_input.text(),
            "status": self.status_input.currentText(),
            "notes": self.notes_input.toPlainText(),
        }

    def refresh_summary(self):
        """Update dashboard counters."""

        summary = get_asset_summary()

        for key, label in self.summary_labels.items():
            label.setText(str(summary[key]))

    def refresh_assets(self):
        """Reload assets using the current search keyword."""

        keyword = self.search_input.text()
        assets = search_assets(keyword)

        self.table.blockSignals(True)

        try:
            self.table.clearSelection()
            self.table.setRowCount(len(assets))

            for row_index, asset in enumerate(assets):

                values = [
                    asset["id"],
                    asset["asset_tag"],
                    asset["device_type"],
                    asset["model"],
                    asset["serial_number"],
                    asset["assigned_to"],
                    asset["status"],
                    asset["updated_at"],
                ]

                for column_index, value in enumerate(values):

                    item = QTableWidgetItem(
                        str(value) if value is not None else ""
                    )

                    if column_index == 6:
                        color = STATUS_COLORS.get(
                            str(value), "#CCCCCC"
                        )

                        item.setForeground(QColor(color))

                    self.table.setItem(
                        row_index, column_index, item
                    )

        finally:
            self.table.blockSignals(False)

        self.result_label.setText(
            f"Matching assets: {len(assets)}"
        )

        self.refresh_summary()

    def on_search_changed(self, _text):
        """Refresh results when the search keyword changes."""

        self.clear_form()
        self.refresh_assets()

    def add_asset(self):
        """Create an asset from the form."""

        try:
            create_asset(**self.get_form_data())

        except ValueError as error:
            QMessageBox.warning(
                self,
                "Invalid Asset",
                str(error),
            )
            return

        self.clear_form()
        self.refresh_assets()

    def load_selected_asset(self):
        """Load the selected asset into the form."""

        selected_rows = (
            self.table.selectionModel().selectedRows()
        )

        if not selected_rows:
            self.clear_form()
            return

        row = selected_rows[0].row()

        id_item = self.table.item(row, 0)

        if id_item is None:
            return

        asset_id = int(id_item.text())
        asset = get_asset(asset_id)

        if asset is None:
            self.clear_form()
            return

        self.selected_asset_id = asset_id

        self.asset_tag_input.setText(
            asset["asset_tag"]
        )

        device_type = asset["device_type"]

        if self.device_type_input.findText(device_type) == -1:
            self.device_type_input.addItem(device_type)

        self.device_type_input.setCurrentText(device_type)

        self.model_input.setText(
            asset["model"]
        )

        self.serial_input.setText(
            asset["serial_number"] or ""
        )

        self.assigned_to_input.setText(
            asset["assigned_to"] or ""
        )

        self.status_input.setCurrentText(
            asset["status"]
        )

        self.notes_input.setPlainText(
            asset["notes"] or ""
        )

        self.add_button.setEnabled(False)
        self.update_button.setEnabled(True)
        self.delete_button.setEnabled(True)

    def edit_asset(self):
        """Update the currently selected asset."""

        if self.selected_asset_id is None:
            return

        try:
            updated = update_asset(
                self.selected_asset_id,
                **self.get_form_data(),
            )

        except ValueError as error:
            QMessageBox.warning(
                self,
                "Invalid Asset",
                str(error),
            )
            return

        if not updated:
            QMessageBox.warning(
                self,
                "Asset Not Found",
                "The selected asset no longer exists.",
            )

        self.clear_form()
        self.refresh_assets()

    def remove_asset(self):
        """Delete an asset after confirmation."""

        if self.selected_asset_id is None:
            return

        reply = QMessageBox.question(
            self,
            "Delete Asset",
            "Are you sure you want to delete this asset?",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )

        if reply == QMessageBox.StandardButton.Yes:

            deleted = delete_asset(self.selected_asset_id)

            if not deleted:
                QMessageBox.warning(
                    self,
                    "Asset Not Found",
                    "The selected asset no longer exists.",
                )

            self.clear_form()
            self.refresh_assets()

    def clear_form(self):
        """Reset the form to create mode."""

        self.selected_asset_id = None

        self.asset_tag_input.clear()
        self.device_type_input.setCurrentIndex(0)
        self.model_input.clear()
        self.serial_input.clear()
        self.assigned_to_input.clear()
        self.status_input.setCurrentText("Available")
        self.notes_input.clear()

        self.table.blockSignals(True)

        try:
            self.table.clearSelection()
        finally:
            self.table.blockSignals(False)

        self.add_button.setEnabled(True)
        self.update_button.setEnabled(False)
        self.delete_button.setEnabled(False)