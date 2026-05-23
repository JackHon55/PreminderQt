# token_store.py
import json

from paths import TOKEN_FILE


class TokenStore:
    @staticmethod
    def save(creds):
        data = {
            "token": creds.token,
            "refresh_token": creds.refresh_token,
            "token_uri": creds.token_uri,
            "client_id": creds.client_id,
            "client_secret": creds.client_secret,
            "scopes": creds.scopes,
        }
        TOKEN_FILE.write_text(json.dumps(data))

    @staticmethod
    def load():
        if not TOKEN_FILE.exists():
            return None
        return json.loads(TOKEN_FILE.read_text())

    @staticmethod
    def logout():
        if TOKEN_FILE.exists():
            TOKEN_FILE.unlink()  # deletes file