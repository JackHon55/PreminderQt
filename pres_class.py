import time
from math import floor
from typing import List, Any

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QTableWidgetItem


class Pres:
    def __init__(self):
        self.name: str = ""
        self.current: int = 0
        self.max: int = 0
        self.takenTime: int = 0
        self.dose: int = 0
        self.repeats: int = 0

    @property
    def taken(self) -> bool:
        return self.takenTime != 0

    @taken.setter
    def taken(self, value: bool):
        self.takenTime = floor(time.time() * 1000) if value else 0

    @classmethod
    def from_dict(cls, data: dict):
        p = cls()

        p.name = data.get("name", "")
        p.current = data.get("current", 0)
        p.max = data.get("max", 0)
        lastTime = data.get("takenTime", 0)
        nowTime = floor(time.time() * 1000)
        if (nowTime - lastTime) >= 18 * 60 * 60 * 1000:
            p.takenTime = 0
        else:
            p.takenTime = lastTime
        p.dose = data.get("dose", 0)
        p.repeats = data.get("repeats", 0)

        return p

    def to_dict(self):
        return {
            "name": self.name,
            "current": self.current,
            "max": self.max,
            "dose": self.dose,
            "repeats": self.repeats,
            "takenTime": self.takenTime
        }

    @staticmethod
    def make_item(value, align_flag=Qt.AlignmentFlag.AlignLeft.AlignVCenter):
        item = QTableWidgetItem()
        item.setData(Qt.ItemDataRole.DisplayRole, value)
        item.setTextAlignment(align_flag)
        return item

    @property
    def table_items(self) -> List[QTableWidgetItem]:
        return [
            self.make_item(self.name),
            self.make_item(f"{self.current}/{self.max}", Qt.AlignmentFlag.AlignCenter),
            self.make_item(self.taken),
            self.make_item(self.dose, Qt.AlignmentFlag.AlignCenter),
            self.make_item(self.repeats, Qt.AlignmentFlag.AlignCenter),
        ]

    @table_items.setter
    def table_items(self, value: List[Any]):
        self.name = value[0]
        try:
            self.current, self.max = map(int, value[1].split("/"))
        except:
            pass
        self.taken = value[2]
        self.dose = value[3]
        self.repeats = value[4]

    def __eq__(self, other):
        return all([
            self.name == other.name,
            self.current == other.current,
            self.max == other.max,
            self.takenTime == other.takenTime,
            self.dose == other.dose,
            self.repeats == other.repeats
        ])

    def __ge__(self, other):
        return all([
            self.name == other.name,
            self.current + self.dose == other.current,
            self.max == other.max,
            self.takenTime > other.takenTime,
            self.dose == other.dose,
            self.repeats == other.repeats
        ])
