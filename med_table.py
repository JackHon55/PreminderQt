import json
from datetime import datetime
from typing import List

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor
from PySide6.QtWidgets import QTableWidget, QMenu, QPushButton, QWidget, QCheckBox, QHBoxLayout

from paths import PREMINDER_FILE
from pres_class import Pres


class MedTable:
    def __init__(self, parent: QWidget, col_names, preview:bool=False):
        self.col_names = col_names
        self.main = parent
        self.preview = preview
        self.editing_row = -1
        self.edited = False
        self.med_table = QTableWidget()
        self.med_table.setColumnCount(len(self.col_names) + 1)
        self.med_table.setHorizontalHeaderLabels(self.col_names + [""])
        self.med_table.horizontalHeader().setSectionsClickable(False)

        self.med_table.setColumnWidth(0, 150)  # Name
        self.med_table.setColumnWidth(1, 80)  # Current
        self.med_table.setColumnWidth(2, 50)  # Taken
        self.med_table.setColumnWidth(3, 60)  # Dose
        self.med_table.setColumnWidth(4, 60)  # Repeats
        self.med_table.setColumnWidth(5, 60)  # Edit

        self.med_table.verticalHeader().setVisible(False)
        self.med_table.setStyleSheet("""
            QTableWidget {
                font-size: 11pt;
                outline: 0;
            }

            QHeaderView::section {
                font-size: 12pt;
                font-weight: bold;
                padding: 6px;
            }
        """)

        self.med_table.setEditTriggers(QTableWidget.EditTrigger.DoubleClicked)
        self.med_table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.med_table.customContextMenuRequested.connect(self.more_actions_menu)
        self.med_table.setShowGrid(False)

    def make_edit_button(self, row, iPres: Pres) -> QWidget:
        pWidget = QWidget()
        btn_edit = QPushButton()
        btn_edit.setText("Edit")
        btn_edit.setProperty("Pres", iPres)
        btn_edit.clicked.connect(lambda: self.on_edit_clicked(row, btn_edit))
        pLayout = QHBoxLayout(pWidget)
        pLayout.addWidget(btn_edit)
        pLayout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        pLayout.setContentsMargins(2, 2, 2, 2)
        pWidget.setLayout(pLayout)

        return pWidget

    def make_take_button(self, row, iPres: Pres) -> QWidget:
        pWidget = QWidget()
        btn_edit = QCheckBox()
        btn_edit.setChecked(iPres.taken)
        btn_edit.setEnabled(not iPres.taken)
        btn_edit.clicked.connect(lambda: self.on_take_clicked(row, iPres, btn_edit))
        btn_edit.setStyleSheet("""
            QCheckBox[type="edit"] {
                background-color: #4A7D78;
            }
        """)

        btn_edit.setToolTip(f"{datetime.fromtimestamp(iPres.takenTime/1000).strftime("%Y-%m-%d %H:%M:%S")}")

        pLayout = QHBoxLayout(pWidget)
        pLayout.addWidget(btn_edit)
        pLayout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        pLayout.setContentsMargins(2, 2, 2, 2)
        pWidget.setLayout(pLayout)

        return pWidget

    def on_take_clicked(self, row, iPres: Pres, xbut: QCheckBox):
        if xbut.isChecked():
            self.take_med(row, iPres)
            xbut.setToolTip(f"{datetime.fromtimestamp(iPres.takenTime/1000).strftime("%Y-%m-%d %H:%M:%S")}")
        else:
            self.untick_take(xbut)
            xbut.setToolTip("Not taken")

    def take_med(self, row, iPres: Pres):
        iPres.current -= iPres.dose
        iPres.taken = True
        self.update_row(row, iPres)
        self.save_data()

    def untick_take(self, xbut):
        xbut.setEnabled(False)
        xbut.setProperty("type", "")
        xbut.style().unpolish(xbut)
        xbut.style().polish(xbut)
        xbut.update()

    def more_actions_menu(self, pos):
        xrow = self.med_table.currentRow()
        xPres = self.get_pres(xrow)
        menu = QMenu()

        repeatAction = menu.addAction("Apply Repeat")
        deleteAction = menu.addAction("Delete Med")
        if xPres.repeats == 0:
            repeatAction.setEnabled(False)
        if self.editing_row == -1 or self.editing_row != xrow:
            deleteAction.setEnabled(False)

        action = menu.exec(self.main.mapToGlobal(pos))
        if action == repeatAction:
            self.apply_repeat(xrow)
        elif action == deleteAction:
            self.delete_med(xrow)
        else:
            return

    def apply_repeat(self, xrow):
        xPres = self.get_pres(xrow)

        xPres.repeats -= 1
        xPres.current += xPres.max
        self.update_row(xrow, xPres)
        self.save_data()

    def delete_med(self, xrow):
        self.editing_row = -1
        self.med_table.removeRow(xrow)
        self.save_data()

    def get_pres(self, xrow) -> Pres:
        xcell = self.med_table.cellWidget(xrow, self.med_table.columnCount() - 1)
        xbut = xcell.findChild(QPushButton)
        return xbut.property("Pres")

    def update_row(self, row, iPres: Pres):
        for y, xitem in enumerate(iPres.table_items):
            if self.col_names[y] == "Take":
                self.med_table.setCellWidget(row, y, self.make_take_button(row, iPres))
                continue
            self.med_table.setItem(row, y, xitem)
            self.set_row_editable(row, False)

    def set_row_editable(self, row, editable: bool):
        for col in range(self.med_table.columnCount()):
            item = self.med_table.item(row, col)
            if not item or self.col_names[col] == "Taken":
                continue

            if editable:
                item.setFlags(Qt.ItemFlag.ItemIsEnabled |
                              Qt.ItemFlag.ItemIsSelectable |
                              Qt.ItemFlag.ItemIsEditable)
            else:
                item.setFlags(Qt.ItemFlag.ItemIsEnabled |
                              Qt.ItemFlag.ItemIsSelectable)

    def on_edit_clicked(self, row, xbut: QPushButton):
        if self.editing_row != -1 and self.editing_row != row:
            return
        if xbut.text() == "Edit":
            self.edit_start(row, xbut)
        else:
            self.edit_end(row, xbut)

    def edit_start(self, row, xbut: QPushButton):
        xbut.setText("Save")
        iPres: Pres = xbut.property("Pres")
        self.editing_row = row
        self.set_row_editable(row, True)
        for xcol in range(self.med_table.columnCount() - 1):
            xitem = self.med_table.item(row, xcol)
            if not xitem:
                xwid = self.med_table.cellWidget(row, xcol)
                xbut = xwid.findChild(QCheckBox)
                xbut.setProperty("type", "edit" if iPres.taken else "")
                xbut.setEnabled(iPres.taken)
                xbut.style().unpolish(xbut)
                xbut.style().polish(xbut)
                xbut.update()
                continue
            xitem.setBackground(QColor("#4A7D78"))

    def edit_end(self, row, xbut: QPushButton):
        xbut.setText("Edit")
        iPres: Pres = xbut.property("Pres")
        self.editing_row = -1
        self.set_row_editable(row, False)
        update_list = []
        for xcol in range(self.med_table.columnCount() - 1):
            xitem = self.med_table.item(row, xcol)
            if not xitem:
                xwid = self.med_table.cellWidget(row, xcol)
                xbut = xwid.findChild(QCheckBox)
                xbut.setProperty("type", "")
                xbut.style().unpolish(xbut)
                xbut.style().polish(xbut)
                xbut.update()
                update_list.append(xbut.isChecked())
                continue
            xitem.setBackground(Qt.BrushStyle.NoBrush)
            update_list.append(xitem.data(Qt.ItemDataRole.DisplayRole))
        iPres.table_items = update_list
        self.update_row(row, iPres)
        self.save_data()

    def add_med(self):
        self.med_table.insertRow(self.med_table.rowCount())
        xrow = self.med_table.rowCount() - 1
        xPres = Pres()
        self.update_row(xrow, xPres)
        self.med_table.setCellWidget(xrow, len(self.col_names), self.make_edit_button(xrow, xPres))

    def load_data(self, xdata: List[Pres]):
        self.med_table.setRowCount(len(xdata))
        for x, iPres in enumerate(xdata):
            self.update_row(x, iPres)
            if self.preview:
                continue
            self.med_table.setCellWidget(x, len(self.col_names), self.make_edit_button(x, iPres))

    def save_data(self):
        data = []
        self.edited = True
        self.main.SI.status = ""
        for x in range(self.med_table.rowCount()):
            if self.med_table.item(x, 0).text() == "":
                continue
            data.append(self.get_pres(x).to_dict())

        json_data = json.dumps(data, indent=4)
        try:
            with open(PREMINDER_FILE, 'w') as med_file:
                med_file.write(json_data)
        except:
            print("Error: Failed to write the local save file.")