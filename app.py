import sys, json

from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication, QMainWindow, QPushButton, \
    QVBoxLayout, QWidget, QHBoxLayout, QDialog

from auth_manager import AuthManager, DriveService, DriveListWorker, DriveSendWorker
from drive_preview import DrivePreview
from med_table import MedTable
from paths import PREMINDER_FILE, resource_path
from pres_class import Pres
from status_indicator import StatusIndicator

MED_COL_NAME = ["Name", "Current", "Take", "Dose", "Rpts."]

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Preminder")
        self.med_data = None
        self.med_json = ""
        self.drive_data = None
        self.editing_row = -1
        self.auth = AuthManager()
        self.drive = None
        self.worker = None
        self.sender = None

        try:
            with open(PREMINDER_FILE, 'r') as med_file:
                self.med_json = json.load(med_file)
                self.med_data = [Pres.from_dict(item) for item in self.med_json]
        except json.JSONDecodeError:
            print("Error: Failed to decode the local save file.")

        self.MT = MedTable(self, MED_COL_NAME)
        self.med_table = self.MT.med_table
        self.MT.load_data(self.med_data)

        status_bar = QHBoxLayout()
        self.SI = StatusIndicator()
        self.SI.text_clicked.connect(self.show_drive)
        self.login_button = QPushButton("Login")
        self.login_button.clicked.connect(self.on_login_click)
        self.add_button = QPushButton("Add")
        self.add_button.clicked.connect(self.MT.add_med)
        status_bar.addWidget(self.SI.indicator)
        status_bar.addWidget(self.SI.status_text)
        status_bar.addStretch()
        status_bar.addWidget(self.login_button)
        status_bar.addWidget(self.add_button)

        central = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(5, 5, 5, 5)
        layout.addWidget(self.med_table)
        layout.addLayout(status_bar)
        central.setLayout(layout)
        self.setCentralWidget(central)
        self.setMinimumSize(480, 100 + 20 * len(self.med_data))
        self.SI.status = "warning"
        self.login_google(False)

    def on_login_click(self):
        if self.login_button.text() == "Login":
            self.login_google()
        else:
            self.logout_google()

    def login_google(self, doPrompt = True):
        xcred = self.auth.get_valid_credentials(doPrompt)
        if xcred:
            self.SI.clear_lock()
            self.login_button.setText("Sign out")
            self.drive = DriveService(xcred)
            self.worker = DriveListWorker(self.drive)
            self.sender = DriveSendWorker(self.drive)
            self.worker.finished.connect(self.on_file_loaded)
            self.worker.error.connect(self.on_error)
            self.sender.error.connect(self.on_error)
            self.worker.start()

            self.sender.finished.connect(self.sender.deleteLater)
            self.sender.finished.connect(QApplication.instance().quit)
        else:
            self.SI.status = "login"

    def logout_google(self):
        self.auth.logout()
        self.login_button.setText("Login")
        self.drive = None
        self.worker = None

    def on_file_loaded(self, data):
        if not data:
            return
        self.drive_data = [Pres.from_dict(item) for item in data]
        isEqual = all([i == j for i, j in zip(self.drive_data, self.med_data)])
        isGreater = all([i >= j for i, j in zip(self.drive_data, self.med_data)])
        if isGreater:
            self.set_drive_to_local(True)
        else:
            self.SI.status = "" if isEqual else "bad"

    def on_error(self, xerr):
        self.SI.status = "error"
        print(xerr)

    def show_drive(self):
        if self.drive_data is None:
            return
        res = DrivePreview(self.drive_data)
        if res.exec() == QDialog.DialogCode.Accepted:
            self.set_drive_to_local()

    def set_drive_to_local(self, isAuto = False):
        self.med_table.clearContents()
        self.MT.load_data(self.drive_data)
        self.MT.save_data()
        self.SI.status = "auto" if isAuto else ""

    def closeEvent(self, event):
        if not self.MT.edited or self.SI.login_lock:
            event.accept()
            QApplication.instance().quit()
            return
        if not self.sender.isRunning():
            self.sender.start()
        self.hide()
        event.accept()


app = QApplication(sys.argv)
app.setQuitOnLastWindowClosed(False)
app.setWindowIcon(QIcon(resource_path('pill.ico')))

window = MainWindow()
window.resize(480,300)
window.show()

sys.exit(app.exec())