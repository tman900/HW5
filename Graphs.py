import csv

from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
)

from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure


class GraphWindow(QDialog):
    def __init__(self, main_window):
        super().__init__(main_window)
        self.main_window = main_window

        self.setWindowTitle("Heat Transfer | Temperature Graphs")
        self.resize(760, 480)

        self.body_selector = QComboBox()
        self.body_selector.addItems(["Left body", "Right body"])

        plot_button = QPushButton("Plot")
        clear_button = QPushButton("Clear")
        export_button = QPushButton("Export CSV")

        plot_button.clicked.connect(self.plot_temperature)
        clear_button.clicked.connect(self.clear_graph)
        export_button.clicked.connect(self.export_csv)

        controls = QHBoxLayout()
        controls.addWidget(QLabel("Body"))
        controls.addWidget(self.body_selector)
        controls.addWidget(plot_button)
        controls.addWidget(clear_button)
        controls.addStretch()
        controls.addWidget(export_button)

        figure = Figure(layout="constrained", facecolor="#F4F6FA")
        self.canvas = FigureCanvasQTAgg(figure)
        self.axes = figure.add_subplot(111)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)
        layout.addLayout(controls)
        layout.addWidget(self.canvas, 1)

        self.clear_graph()

    def clear_graph(self):
        self.axes.clear()
        self.axes.set_title("Temperature over time", loc="left", fontweight="bold")
        self.axes.set_xlabel("Time (s)")
        self.axes.set_ylabel("Temperature (°C)")
        self.axes.set_ylim(0, 200)
        self.axes.set_xlim(0, 0.1)
        self.last_plot_time = 0.0
        self.plotted_bodies = set()
        self.axes.set_facecolor("white")
        self.axes.set_axisbelow(True)
        self.axes.grid(True, color="#DCE3ED")
        self.axes.spines["top"].set_visible(False)
        self.axes.spines["right"].set_visible(False)
        self.canvas.draw_idle()

    def plot_temperature(self):
        times = self.main_window.time_history
        if not times:
            QMessageBox.information(self, "No data", "Start a simulation first.")
            return

        if self.body_selector.currentIndex() == 0:
            temperatures = self.main_window.body1_temp_history
            color = "#C43D36"
            line_style = "-"
        else:
            temperatures = self.main_window.body2_temp_history
            color = "#2368AC"
            line_style = "-"

        body_name = self.body_selector.currentText()
        label = body_name if body_name not in self.plotted_bodies else "_nolegend_"

        self.axes.plot(
            times,
            temperatures,
            label=label,
            color=color,
            linestyle=line_style,
            linewidth=2,
            marker="o" if len(times) == 1 else None,
        )

        self.plotted_bodies.add(body_name)
        self.axes.legend()
        self.last_plot_time = max(self.last_plot_time, times[-1])
        self.axes.set_xlim(0, max(0.1, self.last_plot_time * 1.05))
        self.canvas.draw_idle()

    def export_csv(self):
        if not self.main_window.time_history:
            QMessageBox.information(self, "No data", "Start a simulation first.")
            return

        filename, _ = QFileDialog.getSaveFileName(
            self,
            "Export simulation",
            "temperatures.csv",
            "CSV files (*.csv)",
        )
        if not filename:
            return

        if not filename.lower().endswith(".csv"):
            filename += ".csv"

        try:
            with open(filename, "w", encoding="utf-8-sig", newline="") as file:
                writer = csv.writer(file)
                writer.writerow([
                    "Time (s)",
                    "Temperature 1 (°C)",
                    "Temperature 2 (°C)",
                ])
                writer.writerows(zip(
                    self.main_window.time_history,
                    self.main_window.body1_temp_history,
                    self.main_window.body2_temp_history,
                ))
        except OSError as error:
            QMessageBox.warning(self, "Export failed", str(error))
            return

        QMessageBox.information(self, "CSV saved", filename)