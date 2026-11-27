from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPainter, QPixmap
from PySide6.QtWidgets import QDialog, QLabel, QVBoxLayout
from matplotlib.pyplot import title


class AboutWindow(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("About · Heat Transfer Simulator")
        self.resize(460, 370)

        github_url = "https://github.com/tman900/HW5"

        title = QLabel("Heat Transfer Simulator")
        title.setStyleSheet("font-size: 24px; font-weight: bold; color: #F2F5F8;")

        illustration = QLabel()
        illustration.setPixmap(self.create_illustration())
        illustration.setAlignment(Qt.AlignmentFlag.AlignCenter)

        description = QLabel(
            "Explore how two bodies exchange heat and approach "
            "thermal equilibrium."
        )
        description.setWordWrap(True)

        course = QLabel("Mechatronics Programming · Afeka")
        course.setStyleSheet("color: #516479;")

        github_link = QLabel(f'<a href="{github_url}">View project on GitHub ↗</a>')
        github_link.setOpenExternalLinks(True)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(14)
        layout.addWidget(title)
        layout.addWidget(illustration)
        layout.addWidget(description)
        layout.addWidget(course)
        layout.addWidget(github_link)
        layout.addStretch()

    def create_illustration(self):
        image = QPixmap(400, 150)
        image.fill(QColor("#304558"))

        painter = QPainter(image)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#E46A43"))
        painter.drawRoundedRect(30, 35, 125, 80, 12, 12)
        painter.setBrush(QColor("#A0CCF3"))
        painter.drawRoundedRect(245, 35, 125, 80, 12, 12)

        font = painter.font()
        font.setPointSize(15)
        font.setBold(True)
        painter.setFont(font)
        painter.setPen(QColor("#FFFFFF"))
        painter.drawText(30, 35, 125, 80, Qt.AlignmentFlag.AlignCenter, "HOT")
        painter.drawText(245, 35, 125, 80, Qt.AlignmentFlag.AlignCenter, "COLD")
        painter.drawText(155, 35, 90, 80, Qt.AlignmentFlag.AlignCenter, "→")

        painter.end()
        return image