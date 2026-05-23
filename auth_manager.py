# auth_manager.py
import json
import os
import tempfile

from google_auth_oauthlib.flow import InstalledAppFlow
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from PySide6.QtCore import QThread, Signal
from googleapiclient.http import MediaIoBaseDownload, MediaFileUpload
import io

from paths import resource_path
from token_store import TokenStore

SCOPES = ["https://www.googleapis.com/auth/drive"]

class AuthManager:
    def __init__(self):
        self.creds = None

    def load_credentials(self):
        data = TokenStore.load()
        if not data:
            return None

        self.creds = Credentials.from_authorized_user_info(data, SCOPES)
        return self.creds

    def login(self):
        flow = InstalledAppFlow.from_client_secrets_file(
            resource_path("client_secret.json"),
            SCOPES
        )

        self.creds = flow.run_local_server(port=0)
        TokenStore.save(self.creds)
        return self.creds

    def logout(self):
        self.creds = None
        TokenStore.logout()

    def get_valid_credentials(self, doPrompt = True):
        if not self.creds:
            self.load_credentials()

        if not self.creds and not doPrompt:
            return self.creds
        elif not self.creds:
            return self.login()

        if self.creds.expired and self.creds.refresh_token:
            try:
                self.creds.refresh(Request())
                TokenStore.save(self.creds)
            except:
                if doPrompt:
                    return self.login()

        return self.creds


class DriveService:
    def __init__(self, creds):
        self.service = build("drive", "v3", credentials=creds)

    def find_file_by_name(self, filename):
        results = self.service.files().list(
            q=f"name = '{filename}' and trashed = false",
            fields="files(id, name)",
            pageSize=1
        ).execute()

        files = results.get("files", [])
        return files[0] if files else None

    def download_file(self, file_id, destination_path):
        request = self.service.files().get_media(fileId=file_id)

        fh = io.FileIO(destination_path, "wb")
        downloader = MediaIoBaseDownload(fh, request)

        done = False
        while not done:
            status, done = downloader.next_chunk()

        fh.close()
        return destination_path

    def update_file(self, file_id, metadata):
        return self.service.files().update(
            fileId=file_id,
            media_body=metadata,
            fields="id, name"
        ).execute()

    def create_file(self, filename, metadata):
        file_metadata = {
            "name": filename
        }

        return self.service.files().create(
            body=file_metadata,
            media_body=metadata,
            fields="id, name"
        ).execute()


class DriveListWorker(QThread):
    finished = Signal(object)
    error = Signal(str)

    def __init__(self, drive_service):
        super().__init__()
        self.drive_service = drive_service

    def run(self):
        try:
            file = self.drive_service.find_file_by_name("preminder.json")

            if not file:
                self.finished.emit(None)
                return

            # temp file path
            tmp_path = os.path.join(tempfile.gettempdir(), "preminder.json")

            self.drive_service.download_file(file["id"], tmp_path)

            # read JSON
            with open(tmp_path, "r", encoding="utf-8") as f:
                data = json.load(f)

            self.finished.emit(data)

        except Exception as e:
            self.error.emit(str(e))

class DriveSendWorker(QThread):
    finished = Signal()
    error = Signal(str)

    def __init__(self, drive_service):
        super().__init__()
        self.drive_service: DriveService = drive_service

    def run(self):
        try:
            print("Attempt upload to drive")
            file = self.drive_service.find_file_by_name("preminder.json")

            meta = MediaFileUpload(
                "preminder.json",
                mimetype="application/json",
                resumable=True
            )

            if not file:
                self.drive_service.create_file("preminder.json", meta)
            else:
                self.drive_service.update_file(file["id"], meta)

            self.finished.emit()

        except Exception as e:
            self.error.emit(str(e))