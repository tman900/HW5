from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
)


class GraphWindow(QDialog):
    def __init__(self, main_window):
        super().__init__(main_window)
        self.main_window = main_window

        self.setWindowTitle("Temperature Graphs")
        self.resize(640, 400)

        self.body_selector = QComboBox()
        self.body_selector.addItems(["Left body", "Right body"])

        self.plot_button = QPushButton("Plot")
        self.clear_button = QPushButton("Clear")
        self.export_button = QPushButton("Export CSV")

        controls = QHBoxLayout()
        controls.addWidget(QLabel("Body"))
        controls.addWidget(self.body_selector)
        controls.addWidget(self.plot_button)
        controls.addWidget(self.clear_button)
        controls.addStretch()
        controls.addWidget(self.export_button)

        self.graph_area = QLabel("Temperature (°C) over time (s)")
        self.graph_area.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.graph_area.setMinimumHeight(250)
        self.graph_area.setStyleSheet(
            "background-color: #F3F6FA; color: #34495E; "
            "border: 1px solid #CCD6E0; border-radius: 8px;"
        )

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.addLayout(controls)
        layout.addWidget(self.graph_area, 1)