import sys

from PySide6.QtCore import Qt, QSignalBlocker, QTimer
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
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
from Body import Body
from Graphs import GraphWindow


class HeatTransfer(QWidget):
    def __init__(self):
        super().__init__()

        self.i_heat = 1.23
        self.time_step = 0.1
        self.stop_temperature_difference = 0.1

        self.time_history = []
        self.body1_temp_history = []
        self.body2_temp_history = []

        self.timer = QTimer(self)
        self.timer.setInterval(round(self.time_step * 1000))
        self.timer.timeout.connect(self.timer_method)

        self.setupUI()

        self.about_window = AboutWindow(self)
        self.graph_window = GraphWindow(self)

        self.start_stop_button.toggled.connect(self.start_stop_button_method)
        self.about_button.clicked.connect(self.about_window.show)
        self.graphs_button.clicked.connect(self.graph_window.show)

    def setupUI(self):
        self.setWindowTitle("Heat Transfer Simulator")
        self.resize(720, 360)

        left_box = QGroupBox("Left body")
        left_layout = QFormLayout(left_box)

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

        right_box = QGroupBox("Right body")
        right_layout = QFormLayout(right_box)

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
        bodies_layout.addWidget(left_box, 1)
        bodies_layout.addWidget(right_box, 1)

        self.conductivity = self.create_number_input(
            10000, self.i_heat, " W/°C"
        )
        self.auto_stop = QCheckBox(
            f"Stop when temperatures are within "
            f"{self.stop_temperature_difference:g} °C"
        )

        settings_layout = QFormLayout()
        settings_layout.addRow("Thermal conductance", self.conductivity)
        settings_layout.addRow(self.auto_stop)

        self.start_stop_button = QPushButton("Start")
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
        slider.setTracking(True)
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
        fraction = max(0.0, min(1.0, temperature / 200.0))
        red = round(255 * fraction)
        text_color = "white" if red < 237 else "black"

        label.setText(f"{temperature:.2f} °C")
        label.setStyleSheet(
            f"background-color: rgb({red}, 0, 0);"
            f"color: {text_color};"
            "border-radius: 10px;"
            "font-size: 28px;"
            "font-weight: bold;"
        )

    def start_stop_button_method(self, running):
        self.start_stop_button.setText("Stop" if running else "Start")

        inputs = (
            self.left_mass,
            self.right_mass,
            self.left_specific_heat,
            self.right_specific_heat,
            self.left_temperature_slider,
            self.right_temperature_slider,
        )
        for field in inputs:
            field.setDisabled(running)

        if not running:
            self.timer.stop()
            return

        self.left_body = Body(
            self.left_mass.value(),
            self.left_specific_heat.value(),
            self.left_temperature_slider.value(),
        )
        self.right_body = Body(
            self.right_mass.value(),
            self.right_specific_heat.value(),
            self.right_temperature_slider.value(),
        )

        self.time_history = [0.0]
        self.body1_temp_history = [self.left_body.temperature]
        self.body2_temp_history = [self.right_body.temperature]
        self.update_simulation_display()

        if self.should_auto_stop():
            self.start_stop_button.setChecked(False)
            return

        self.timer.start()

    def timer_method(self):
        temperature_difference = (
            self.left_body.temperature - self.right_body.temperature
        )
        conductance = self.conductivity.value()
        heat_transferred = conductance * temperature_difference * self.time_step

        left_capacity = self.left_body.mass * self.left_body.specific_heat
        right_capacity = self.right_body.mass * self.right_body.specific_heat

        heat_at_equilibrium = temperature_difference / (
            1 / left_capacity + 1 / right_capacity
        )
        if abs(heat_transferred) > abs(heat_at_equilibrium):
            heat_transferred = heat_at_equilibrium

        self.left_body.add_heat(-heat_transferred)
        self.right_body.add_heat(heat_transferred)

        elapsed_time = len(self.time_history) * self.time_step
        self.time_history.append(elapsed_time)
        self.body1_temp_history.append(self.left_body.temperature)
        self.body2_temp_history.append(self.right_body.temperature)
        self.update_simulation_display()

        if self.should_auto_stop():
            self.start_stop_button.setChecked(False)

    def should_auto_stop(self):
        difference = abs(
            self.left_body.temperature - self.right_body.temperature
        )
        return (
            self.auto_stop.isChecked()
            and difference <= self.stop_temperature_difference
        )

    def update_simulation_display(self):
        left_temperature = self.left_body.temperature
        right_temperature = self.right_body.temperature

        with QSignalBlocker(self.left_temperature_slider):
            self.left_temperature_slider.setValue(round(left_temperature))

        with QSignalBlocker(self.right_temperature_slider):
            self.right_temperature_slider.setValue(round(right_temperature))

        self.update_temperature_display(
            self.left_temperature_label, left_temperature
        )
        self.update_temperature_display(
            self.right_temperature_label, right_temperature
        )


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = HeatTransfer()
    window.show()
    sys.exit(app.exec())