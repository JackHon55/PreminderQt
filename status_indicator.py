from PySide6.QtCore import Signal, QObject
from PySide6.QtWidgets import QPushButton, QLabel


class StatusIndicator(QObject):
    text_clicked = Signal()

    def __init__(self):
        super().__init__()
        self.login_lock = False
        self.indicator = QPushButton()
        self.indicator.setFixedSize(15, 15)
        self.indicator.setStyleSheet("""
            QPushButton {
                background-color: #3ba55d;
                border: none;
                border-radius: 7px;
            }

            QPushButton[status="bad"] {
                background-color: #FF2B00;
            }

            QPushButton[status="error"] {
                background-color: #FF2B00;
            }
            
            QPushButton[status="login"] {
                background-color: #FF2B00;
            }

            QPushButton[status="warning"] {
                background-color: #FFA100;
            }
        """)
        self.status_text = QLabel("Everything is up to date")
        self.status_dict = {
            "": "Everything is up to date",
            "auto": "Auto updated from Google Drive",
            "login": "Not logged in to Google Drive",
            "error": "Unable to connect to Google Drive",
            "bad": "<u>Google Drive file out of sync</u>",
            "warning": "Connecting to Google Drive"
        }
        self.status_text.mousePressEvent = self.status_clicked

    @property
    def status(self):
        if self.indicator.property("status") == "":
            return "Good"
        return self.indicator.property("status")

    @status.setter
    def status(self, value: str = ""):
        if self.login_lock:
            return
        self.indicator.setProperty("status", value)
        self.indicator.style().unpolish(self.indicator)
        self.indicator.style().polish(self.indicator)
        self.indicator.update()
        self.status_text.setText(self.status_dict[value])
        self.login_lock = value == "login"

    def status_clicked(self, event):
        if self.indicator.property("status") == "bad":
            self.text_clicked.emit()

    def clear_lock(self):
        self.login_lock = False