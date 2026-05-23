from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QDialog, QVBoxLayout, QTableWidget, QPushButton

from med_table import MedTable

MED_COL_NAME = ["Name", "Current", "Take", "Dose", "Rpts."]

class DrivePreview(QDialog):
    def __init__(self, xdata):
        super().__init__()

        self.ddata = xdata
        self.DT = MedTable(self, MED_COL_NAME, True)
        self.drive_table = self.DT.med_table
        self.DT.load_data(self.ddata)

        self.drive_table.removeColumn(self.drive_table.columnCount()-1)
        self.drive_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.drive_table.setContextMenuPolicy(Qt.ContextMenuPolicy.NoContextMenu)

        layout = QVBoxLayout()
        layout.setContentsMargins(5, 5, 5, 5)
        layout.addWidget(self.drive_table)

        update_button = QPushButton("Update Local")
        layout.addWidget(update_button)
        update_button.clicked.connect(self.update_local)

        self.setLayout(layout)
        self.setWindowTitle("Google Drive Version -- Preview")
        self.setMinimumSize(420, 100 + 20 * len(self.ddata))

    def update_local(self):
        self.accept()