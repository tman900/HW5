import sys

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication,
    QDoubleSpinBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSlider,
    QVBoxLayout,
    QWidget,
)

from About import AboutWindow
from Graphs import GraphWindow


class HeatTransfer(QWidget):
    def __init__(self):
        super().__init__()
        self.setupUI()

        self.about_window = AboutWindow(self)
        self.graph_window = GraphWindow(self)

        self.about_button.clicked.connect(self.about_window.show)
        self.graphs_button.clicked.connect(self.graph_window.show)

    def setupUI(self):
        self.setWindowTitle("Heat Transfer Simulator")
        self.resize(720, 360)

        left_body = QGroupBox("Left body")
        left_layout = QFormLayout(left_body)

        self.left_mass = self.create_number_input(1000, 1, " kg")
        self.left_specific_heat = self.create_number_input(
            10000, 900, " J/(kg·°C)"
        )
        self.left_temperature_slider = self.create_temperature_slider(150)
        self.left_temperature_label = self.create_temperature_label()

        left_layout.addRow(self.left_temperature_label)
        left_layout.addRow("Temperature", self.left_temperature_slider)
        left_layout.addRow("Mass", self.left_mass)
        left_layout.addRow("Specific heat", self.left_specific_heat)

        right_body = QGroupBox("Right body")
        right_layout = QFormLayout(right_body)

        self.right_mass = self.create_number_input(1000, 1, " kg")
        self.right_specific_heat = self.create_number_input(
            10000, 900, " J/(kg·°C)"
        )
        self.right_temperature_slider = self.create_temperature_slider(30)
        self.right_temperature_label = self.create_temperature_label()

        right_layout.addRow(self.right_temperature_label)
        right_layout.addRow("Temperature", self.right_temperature_slider)
        right_layout.addRow("Mass", self.right_mass)
        right_layout.addRow("Specific heat", self.right_specific_heat)

        bodies_layout = QHBoxLayout()
        bodies_layout.addWidget(left_body, 1)
        bodies_layout.addWidget(right_body, 1)

        self.conductivity = self.create_number_input(10000, 200, " W/(m·°C)")
        settings_layout = QFormLayout()
        settings_layout.addRow("Thermal conductivity", self.conductivity)

        self.start_stop_button = QPushButton("Start / Stop")
        self.start_stop_button.setCheckable(True)

        self.about_button = QPushButton("About")
        self.graphs_button = QPushButton("Graphs")

        buttons_layout = QHBoxLayout()
        buttons_layout.addWidget(self.start_stop_button)
        buttons_layout.addStretch()
        buttons_layout.addWidget(self.about_button)
        buttons_layout.addWidget(self.graphs_button)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(18, 18, 18, 18)
        main_layout.setSpacing(14)
        main_layout.addLayout(bodies_layout)
        main_layout.addLayout(settings_layout)
        main_layout.addStretch()
        main_layout.addLayout(buttons_layout)

        self.left_temperature_slider.valueChanged.connect(
            self.left_temperature_changed
        )
        self.right_temperature_slider.valueChanged.connect(
            self.right_temperature_changed
        )

        self.left_temperature_changed(self.left_temperature_slider.value())
        self.right_temperature_changed(self.right_temperature_slider.value())

    def create_number_input(self, maximum, initial_value, suffix):
        field = QDoubleSpinBox()
        field.setRange(0.01, maximum)
        field.setValue(initial_value)
        field.setSuffix(suffix)
        return field

    def create_temperature_slider(self, initial_temperature):
        slider = QSlider(Qt.Orientation.Horizontal)
        slider.setRange(0, 200)
        slider.setValue(initial_temperature)
        return slider

    def create_temperature_label(self):
        label = QLabel()
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setMinimumHeight(100)
        return label

    def left_temperature_changed(self, temperature):
        self.update_temperature_display(self.left_temperature_label, temperature)

    def right_temperature_changed(self, temperature):
        self.update_temperature_display(self.right_temperature_label, temperature)

    def update_temperature_display(self, label, temperature):
        # Map 0–200 °C to a fraction between 0 and 1.
        fraction = temperature / 200

        red = round(255 * fraction)
        blue = round(255 * (1 - fraction))

        label.setText(f"{temperature:g} °C")
        label.setStyleSheet(
            f"background-color: rgb({red}, 0, {blue});"
            "color: white;"
            "border-radius: 10px;"
            "font-size: 28px;"
            "font-weight: bold;"
        )


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = HeatTransfer()
    window.show()
    sys.exit(app.exec())