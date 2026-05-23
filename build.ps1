pyinstaller `
  --noconfirm `
  --clean `
  --onedir `
  --windowed `
  --icon pill.ico `
  --exclude-module PySide6.Qt3D `
--exclude-module PySide6.QtQuick `
--exclude-module PySide6.QtQml `
--exclude-module PySide6.QtSql `
  --add-data "pill.ico;." `
  --add-data "client_secret.json;." `
  app.py