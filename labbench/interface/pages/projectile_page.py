
"""Interactive multi-projectile motion laboratory workspace."""

from dataclasses import dataclass
import math
from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (
    QWidget,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QFormLayout,
    QDoubleSpinBox,
    QScrollArea,
    QMessageBox,
    QCheckBox,
    QComboBox,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
)

import pyqtgraph as pg
from labbench.laboratories.projectile import model
from labbench.core.simulation.engine import SimulationEngine
from labbench.laboratories.projectile.simulation import (
    ProjectileConfig,
    ProjectileSimulation,
)
from labbench.interface.components.glass_panel import GlassPanel
from labbench.interface.styles.theme import COLORS


PROJECTILE_COLORS = [
    "#D49A65",  # Champagne copper
    "#829B91",  # Muted sage
    "#B5A0C9",  # Soft lavender
]


@dataclass
class ProjectileState:
    """GUI state for one independently animated projectile."""

    name: str
    color: str
    speed_input: QDoubleSpinBox
    angle_input: QDoubleSpinBox
    height_input: QDoubleSpinBox

    result: object = None
    trajectory: tuple = ()
    flight_time: float = 0.0
    elapsed_time: float = 0.0
    status: str = "READY"

    curve: object = None
    marker: object = None
    velocity_x: object = None
    velocity_y: object = None
    velocity_resultant: object = None
    velocity_arrowheads: list = None
    annotation_items: list = None
    annotation_labels: list = None


class ProjectilePage(QWidget):
    """Interactive multi-projectile experiment workspace."""

    MAX_PROJECTILES = 3
    TIMER_INTERVAL_MS = 16
    FRAME_SECONDS = TIMER_INTERVAL_MS / 1000.0

    def __init__(self, parent=None):
        super().__init__(parent)

        self.engine = SimulationEngine()
        self.projectiles = []
        self.paused = False
        self.experiment_started = False
        self.active_time_step = 0.05
        self.timer = QTimer(self)
        self.timer.setInterval(self.TIMER_INTERVAL_MS)
        self.timer.timeout.connect(self._advance_animation)

        self._build_interface()
        self.add_projectile()
        self._set_ready_state()

    # ---------------------------------------------------------
    # Interface
    # ---------------------------------------------------------

    def _build_interface(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(5, 10, 5, 5)
        root.setSpacing(16)

        heading = QVBoxLayout()
        heading.setSpacing(5)

        eyebrow = QLabel("LABORATORY 01  /  MECHANICS")
        eyebrow.setStyleSheet(
            f"color: {COLORS['projectile']}; "
            "font-size: 10px; font-weight: 700; "
            "letter-spacing: 2px;"
        )

        title = QLabel("Projectile Motion")
        title.setStyleSheet(
            f"color: {COLORS['text']}; "
            "font-size: 29px; font-weight: 750;"
        )

        subtitle = QLabel(
            "Compare up to three projectiles under shared "
            "gravitational conditions."
        )
        subtitle.setStyleSheet(
            f"color: {COLORS['muted']}; font-size: 12px;"
        )

        heading.addWidget(eyebrow)
        heading.addWidget(title)
        heading.addWidget(subtitle)
        root.addLayout(heading)

        workspace = QHBoxLayout()
        workspace.setSpacing(16)

        self.controls_panel = self._build_controls_panel()
        self.plot_panel = self._build_plot_panel()

        workspace.addWidget(self.controls_panel, 0)
        workspace.addWidget(self.plot_panel, 1)

        root.addLayout(workspace, 1)

        self.results_panel = self._build_results_panel()
        root.addWidget(self.results_panel)

    def _build_controls_panel(self):
        panel = GlassPanel(radius=20)
        panel.setMinimumWidth(265)
        panel.setMaximumWidth(315)

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        heading = QLabel("EXPERIMENT PARAMETERS")
        heading.setStyleSheet(
            f"color: {COLORS['champagne']}; "
            "font-size: 10px; font-weight: 700; "
            "letter-spacing: 1.5px;"
        )
        layout.addWidget(heading)

        description = QLabel(
            "Configure each projectile independently. "
            "Gravity and time step are shared."
        )
        description.setWordWrap(True)
        description.setStyleSheet(
            f"color: {COLORS['muted']}; font-size: 11px;"
        )
        layout.addWidget(description)

        self.projectile_container = QWidget()
        self.projectile_layout = QVBoxLayout(self.projectile_container)
        self.projectile_layout.setContentsMargins(0, 0, 0, 0)
        self.projectile_layout.setSpacing(10)

        self.projectile_scroll = QScrollArea()
        self.projectile_scroll.setWidgetResizable(True)
        self.projectile_scroll.setFrameShape(
            QScrollArea.Shape.NoFrame
        )
        self.projectile_scroll.setWidget(self.projectile_container)
        self.projectile_scroll.setStyleSheet(
            "QScrollArea { background: transparent; border: none; }"
        )

        layout.addWidget(self.projectile_scroll, 1)

        self.add_button = self._make_button(
            "+ Add projectile", primary=False
        )
        self.add_button.clicked.connect(self.add_projectile)
        layout.addWidget(self.add_button)

        shared_heading = QLabel("SHARED CONDITIONS")
        shared_heading.setStyleSheet(
            f"color: {COLORS['champagne']}; "
            "font-size: 10px; font-weight: 700; "
            "letter-spacing: 1.2px;"
        )
        layout.addWidget(shared_heading)

        shared_form = QFormLayout()
        shared_form.setVerticalSpacing(9)

        self.gravity_input = self._make_input(
            9.80665, 0.000001, 1000.0, 5, " m/s²"
        )
        self.step_input = self._make_input(
            0.05, 0.001, 10.0, 3, " s"
        )

        shared_form.addRow("Gravity", self.gravity_input)
        shared_form.addRow("Time step", self.step_input)
        layout.addLayout(shared_form)

        simulation_heading = QLabel("SIMULATION")
        simulation_heading.setStyleSheet(
            f"color: {COLORS['muted']}; "
            "font-size: 10px; font-weight: 700; "
            "letter-spacing: 1.5px;"
        )
        layout.addWidget(simulation_heading)

        self.run_button = self._make_button(
            "Run experiment", primary=True
        )
        self.pause_button = self._make_button(
            "Pause", primary=False
        )
        self.reset_button = self._make_button(
            "Reset experiment", primary=False
        )

        self.run_button.clicked.connect(self.run_simulation)
        self.pause_button.clicked.connect(self.pause_resume)
        self.reset_button.clicked.connect(self.reset_simulation)

        layout.addWidget(self.run_button)
        layout.addWidget(self.pause_button)
        layout.addWidget(self.reset_button)

        self.status_label = QLabel("● READY")
        self.status_label.setStyleSheet(
            f"color: {COLORS['success']}; "
            "font-size: 10px; font-weight: 700;"
        )
        layout.addWidget(self.status_label)

        return panel

    def _build_plot_panel(self):
        panel = GlassPanel(radius=20)

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(16, 15, 16, 14)
        layout.setSpacing(10)

        header = QHBoxLayout()

        heading = QLabel("TRAJECTORY COMPARISON")
        heading.setStyleSheet(
            f"color: {COLORS['muted']}; "
            "font-size: 10px; font-weight: 700; "
            "letter-spacing: 1.5px;"
        )

        self.plot_status = QLabel("AWAITING EXPERIMENT")
        self.plot_status.setStyleSheet(
            f"color: {COLORS['subtle']}; "
            "font-size: 9px; font-weight: 700;"
        )

        header.addWidget(heading)
        self.vector_toggle = QCheckBox("Velocity vectors")
        self.vector_toggle.setChecked(False)
        self.vector_toggle.setStyleSheet(
            f"color: {COLORS['muted']}; font-size: 10px;"
        )
        self.vector_toggle.toggled.connect(self._toggle_vectors)
        header.addWidget(self.vector_toggle)
        header.addStretch()
        header.addWidget(self.plot_status)
        layout.addLayout(header)

        pg.setConfigOptions(antialias=True)

        self.plot_widget = pg.PlotWidget()
        self.plot_widget.setBackground(COLORS["plot_background"])
        self.plot_widget.showGrid(x=True, y=True, alpha=0.18)
        self.plot_widget.setMenuEnabled(False)
        self.plot_widget.setMouseEnabled(x=True, y=True)

        plot_item = self.plot_widget.getPlotItem()
        plot_item.hideButtons()

        for axis_name in ("left", "bottom"):
            axis = plot_item.getAxis(axis_name)
            axis.setPen(pg.mkPen("#777872", width=1))
            axis.setTextPen(pg.mkPen(COLORS["muted"]))

        plot_item.setLabel(
            "bottom",
            "Horizontal position",
            units="m",
            color=COLORS["muted"],
        )
        plot_item.setLabel(
            "left",
            "Vertical position",
            units="m",
            color=COLORS["muted"],
        )

        self.plot_widget.setTitle(
            "Projectile trajectories",
            color=COLORS["text"],
            size="11pt",
        )

        layout.addWidget(self.plot_widget, 1)
        return panel

    def _build_results_panel(self):
        panel = GlassPanel(radius=20)

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(17, 12, 17, 13)
        layout.setSpacing(8)

        heading = QLabel("EXPERIMENT RESULTS")
        heading.setStyleSheet(
            f"color: {COLORS['champagne']}; "
            "font-size: 10px; font-weight: 700; "
            "letter-spacing: 1.5px;"
        )
        layout.addWidget(heading)

        self.results_layout = QGridLayout()
        self.results_layout.setHorizontalSpacing(18)
        self.results_layout.setVerticalSpacing(8)

        layout.addLayout(self.results_layout)

        self.results_placeholder = QLabel(
            "Run an experiment to compare projectile results."
        )
        self.results_placeholder.setStyleSheet(
            f"color: {COLORS['muted']}; font-size: 11px;"
        )
        layout.addWidget(self.results_placeholder)

        telemetry_heading = QLabel("LIVE TELEMETRY")
        telemetry_heading.setStyleSheet(
            f"color: {COLORS['champagne']}; "
            "font-size: 10px; font-weight: 700; "
            "letter-spacing: 1.5px;"
        )
        layout.addWidget(telemetry_heading)

        telemetry_selector_row = QHBoxLayout()

        self.telemetry_selector = QComboBox()
        self.telemetry_selector.setMinimumWidth(180)
        self.telemetry_selector.setMinimumHeight(32)
        self.telemetry_selector.setSizeAdjustPolicy(
            QComboBox.SizeAdjustPolicy.AdjustToContents
        )
        self.telemetry_selector.setStyleSheet(
            f"background: #25282B; color: {COLORS['text']}; "
            "border: 1px solid #494943; border-radius: 8px; "
            "padding: 5px;"
        )
        self.telemetry_selector.currentIndexChanged.connect(
            self._update_telemetry
        )

        telemetry_selector_row.addWidget(
            self.telemetry_selector, 0
        )
        telemetry_selector_row.addStretch()
        layout.addLayout(telemetry_selector_row)

        self.telemetry_values = {}
        telemetry_grid = QGridLayout()

        telemetry_metrics = [
            ("time", "TIME", "s"),
            ("x", "HORIZONTAL POSITION", "m"),
            ("y", "VERTICAL POSITION", "m"),
            ("vx", "HORIZONTAL VELOCITY", "m/s"),
            ("vy", "VERTICAL VELOCITY", "m/s"),
            ("speed", "RESULTANT SPEED", "m/s"),
        ]

        for index, (key, label_text, unit) in enumerate(
            telemetry_metrics
        ):
            cell = QVBoxLayout()
            label = QLabel(label_text)
            label.setStyleSheet(
                f"color: {COLORS['muted']}; font-size: 9px;"
            )
            value = QLabel("—")
            value.setStyleSheet(
                f"color: {COLORS['text']}; "
                "font-size: 13px; font-weight: 700;"
            )
            cell.addWidget(label)
            cell.addWidget(value)
            telemetry_grid.addLayout(
                cell, index // 3, index % 3
            )
            self.telemetry_values[key] = value

        layout.addLayout(telemetry_grid)

        comparison_heading = QLabel("PROJECTILE COMPARISON")
        comparison_heading.setStyleSheet(
            f"color: {COLORS['champagne']}; "
            "font-size: 10px; font-weight: 700; "
            "letter-spacing: 1.5px;"
        )
        layout.addWidget(comparison_heading)

        self.comparison_table = QTableWidget(0, 7)
        self.comparison_table.setHorizontalHeaderLabels([
            "Projectile",
            "Range (m)",
            "Max height (m)",
            "Flight time (s)",
            "Apex time (s)",
            "Initial speed (m/s)",
            "Final speed (m/s)",
        ])
        self.comparison_table.verticalHeader().hide()
        self.comparison_table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )
        self.comparison_table.setSelectionMode(
            QTableWidget.SelectionMode.NoSelection
        )
        self.comparison_table.setAlternatingRowColors(True)
        self.comparison_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        self.comparison_table.setMinimumHeight(115)
        self.comparison_table.setStyleSheet(f"""
            QTableWidget {{
                background: #202326;
                color: {COLORS['text']};
                gridline-color: #494943;
                border: 1px solid #494943;
                border-radius: 8px;
                font-size: 10px;
            }}
            QHeaderView::section {{
                background: #30343A;
                color: {COLORS['champagne']};
                border: none;
                padding: 5px;
                font-weight: 700;
            }}
        """)
        layout.addWidget(self.comparison_table)

        return panel

    # ---------------------------------------------------------
    # Controls and projectile configuration
    # ---------------------------------------------------------

    def _make_input(
        self, value, minimum, maximum, decimals, suffix
    ):
        field = QDoubleSpinBox()
        field.setRange(minimum, maximum)
        field.setDecimals(decimals)
        field.setValue(value)
        field.setSuffix(suffix)
        field.setKeyboardTracking(False)
        field.setMinimumHeight(34)

        field.setStyleSheet(f"""
            QDoubleSpinBox {{
                background-color: #25282B;
                color: {COLORS['text']};
                border: 1px solid #494943;
                border-radius: 9px;
                padding: 5px 7px;
                selection-background-color: #8F7658;
            }}
            QDoubleSpinBox:focus {{
                border: 1px solid {COLORS['champagne']};
            }}
        """)
        return field

    def _make_button(self, text, primary=False):
        button = QPushButton(text)
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        button.setMinimumHeight(36)

        if primary:
            button.setStyleSheet("""
                QPushButton {
                    background-color: #C49A68;
                    color: #17191C;
                    border: 1px solid #D5B48C;
                    border-radius: 18px;
                    padding: 8px 14px;
                    font-weight: 700;
                }
                QPushButton:hover {
                    background-color: #D1AD81;
                }
                QPushButton:disabled {
                    background-color: #74634E;
                    color: #BEB5A8;
                }
            """)
        else:
            button.setStyleSheet(f"""
                QPushButton {{
                    background-color: rgba(255,255,255,8);
                    color: {COLORS['text']};
                    border: 1px solid #494943;
                    border-radius: 18px;
                    padding: 8px 14px;
                    font-weight: 600;
                }}
                QPushButton:hover {{
                    background-color: rgba(196,154,104,35);
                    border: 1px solid #A58A68;
                }}
                QPushButton:disabled {{
                    color: #777872;
                    border-color: #34363A;
                }}
            """)

        return button

    def add_projectile(self):
        if len(self.projectiles) >= self.MAX_PROJECTILES:
            return

        if self.experiment_started:
            self.reset_simulation()

        index = len(self.projectiles)
        name = f"Projectile {index + 1}"
        color = PROJECTILE_COLORS[index]

        card = GlassPanel(radius=14, texture_strength=0.025)
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(12, 10, 12, 10)
        card_layout.setSpacing(7)

        header = QHBoxLayout()

        title = QLabel(name.upper())
        title.setStyleSheet(
            f"color: {color}; font-size: 10px; "
            "font-weight: 700; letter-spacing: 1px;"
        )
        header.addWidget(title)
        header.addStretch()

        remove_button = QPushButton("×")
        remove_button.setFixedSize(25, 25)
        remove_button.setCursor(
            Qt.CursorShape.PointingHandCursor
        )
        remove_button.setStyleSheet(f"""
            QPushButton {{
                color: {COLORS['muted']};
                background: transparent;
                border: 1px solid #494943;
                border-radius: 12px;
                font-size: 15px;
            }}
            QPushButton:hover {{
                color: {COLORS['error']};
                border-color: {COLORS['error']};
            }}
        """)
        header.addWidget(remove_button)
        card_layout.addLayout(header)

        form = QFormLayout()
        form.setVerticalSpacing(6)

        speed = self._make_input(
            20.0, 0.0, 1000.0, 2, " m/s"
        )
        angle = self._make_input(
            45.0, -360.0, 360.0, 2, "°"
        )
        height = self._make_input(
            0.0, 0.0, 100000.0, 2, " m"
        )

        form.addRow("Initial speed", speed)
        form.addRow("Launch angle", angle)
        form.addRow("Initial height", height)
        card_layout.addLayout(form)

        state = ProjectileState(
            name=name,
            color=color,
            speed_input=speed,
            angle_input=angle,
            height_input=height,
        )

        remove_button.clicked.connect(
            lambda checked=False, item=state: self.remove_projectile(item)
        )

        self.projectiles.append(state)
        self.projectile_layout.addWidget(card)

        state.card = card
        state.remove_button = remove_button

        self._update_add_button()

    def remove_projectile(self, state):
        if len(self.projectiles) <= 1:
            return

        self.reset_simulation()

        if state.curve is not None:
            self.plot_widget.removeItem(state.curve)
        if state.marker is not None:
            self.plot_widget.removeItem(state.marker)

        self.projectile_layout.removeWidget(state.card)
        state.card.deleteLater()
        self.projectiles.remove(state)

        self._renumber_projectiles()
        self._update_add_button()

    def _renumber_projectiles(self):
        for index, state in enumerate(self.projectiles):
            state.name = f"Projectile {index + 1}"
            state.color = PROJECTILE_COLORS[index]

            title = state.card.findChild(QLabel)
            if title is not None:
                title.setText(state.name.upper())
                title.setStyleSheet(
                    f"color: {state.color}; font-size: 10px; "
                    "font-weight: 700; letter-spacing: 1px;"
                )

    def _update_add_button(self):
        count = len(self.projectiles)
        self.add_button.setEnabled(
            count < self.MAX_PROJECTILES
        )
        self.add_button.setText(
            f"+ Add projectile ({count}/{self.MAX_PROJECTILES})"
        )

    # ---------------------------------------------------------
    # Simulation execution
    # ---------------------------------------------------------

    def run_simulation(self):
        self.timer.stop()
        self.paused = False

        try:
            gravity = self.gravity_input.value()
            time_step = self.step_input.value()
            self.active_time_step = time_step
            prepared = []

            # Calculate every projectile before changing the
            # currently displayed experiment.
            for state in self.projectiles:
                config = ProjectileConfig(
                    initial_speed=state.speed_input.value(),
                    launch_angle_deg=state.angle_input.value(),
                    gravity=gravity,
                    initial_height=state.height_input.value(),
                    time_step=time_step,
                )

                simulation = ProjectileSimulation(config)
                result = self.engine.run(simulation)
                outputs = result.outputs

                trajectory = outputs["trajectory"]
                flight_time = outputs["flight_time"]

                if not trajectory:
                    raise ValueError(
                        f"{state.name} returned an empty trajectory."
                    )

                prepared.append(
                    (state, result, trajectory, flight_time)
                )

            self._clear_plot_items()

            for state, result, trajectory, flight_time in prepared:
                state.result = result
                state.trajectory = trajectory
                state.flight_time = flight_time
                state.elapsed_time = 0.0
                state.status = "RUNNING"

                self._create_plot_items(state)

            self.experiment_started = True
            self._prepare_plot()
            self._update_all_markers()
            self._display_results()
            self.telemetry_selector.blockSignals(True)
            self.telemetry_selector.clear()

            for state in self.projectiles:
                self.telemetry_selector.addItem(state.name)

            self.telemetry_selector.blockSignals(False)
            self.telemetry_selector.setCurrentIndex(0)

            self._populate_comparison_table()
            self._update_telemetry()

            self.run_button.setText("Run again")
            self.pause_button.setEnabled(True)
            self.pause_button.setText("Pause")

            self.status_label.setText("● RUNNING")
            self.plot_status.setText("EXPERIMENT RUNNING")

            if any(
                state.flight_time > 0
                and len(state.trajectory) > 1
                for state in self.projectiles
            ):
                self.timer.start()
            else:
                self._finish_animation()

        except (TypeError, ValueError, OverflowError) as error:
            self.timer.stop()
            QMessageBox.warning(
                self, "Invalid experiment", str(error)
            )
            self._set_ready_state()

        except Exception as error:
            self.timer.stop()
            QMessageBox.critical(
                self,
                "Simulation error",
                f"The experiment could not be completed:\n{error}",
            )
            self._set_ready_state()

    def _create_plot_items(self, state):
        x_values = [point[0] for point in state.trajectory]
        y_values = [point[1] for point in state.trajectory]

        state.curve = self.plot_widget.plot(
            x_values,
            y_values,
            pen=pg.mkPen(state.color, width=2.5),
            name=state.name,
        )

        state.marker = pg.ScatterPlotItem(
            size=12,
            brush=pg.mkBrush(state.color),
            pen=pg.mkPen("#F0D1A9", width=1),
        )
        self.plot_widget.addItem(state.marker)

        # Velocity arrows: horizontal, vertical and resultant.
        vector_specs = [
            (state.color, Qt.PenStyle.SolidLine),
            (state.color, Qt.PenStyle.SolidLine),
            (COLORS["text"], Qt.PenStyle.DashLine),
        ]

        state.velocity_x = pg.PlotDataItem(
            pen=pg.mkPen(state.color, width=2.2)
        )
        state.velocity_y = pg.PlotDataItem(
            pen=pg.mkPen(state.color, width=2.2)
        )
        state.velocity_resultant = pg.PlotDataItem(
            pen=pg.mkPen(COLORS["text"], width=2, style=Qt.PenStyle.DashLine)
        )

        for item in (
            state.velocity_x,
            state.velocity_y,
            state.velocity_resultant,
        ):
            self.plot_widget.addItem(item)
            item.setVisible(False)

        state.velocity_arrowheads = []

        for color, _ in vector_specs:
            arrow = pg.ArrowItem(
                angle=0,
                headLen=11,
                tipAngle=35,
                baseAngle=20,
                tailLen=0,
                brush=pg.mkBrush(color),
                pen=pg.mkPen(color),
            )
            self.plot_widget.addItem(arrow)
            arrow.setVisible(False)
            state.velocity_arrowheads.append(arrow)

        # Launch, apex and landing annotations.
        apex_time = state.result.outputs["time_to_max_height"]
        gravity = state.result.inputs["gravity"]
        speed = state.result.inputs["initial_speed"]
        angle = state.result.inputs["launch_angle_deg"]
        height = state.result.inputs["initial_height"]

        launch = state.trajectory[0]
        apex = model.position_at_time(
            speed, angle, apex_time, gravity, height
        )
        landing = state.trajectory[-1]

        annotation_points = [
            ("L", launch),
            ("A", apex),
            ("G", landing),
        ]

        state.annotation_items = []
        state.annotation_labels = []

        for label, (x, y) in annotation_points:
            marker = pg.ScatterPlotItem(
                [x], [y],
                size=9,
                brush=pg.mkBrush(state.color),
                pen=pg.mkPen("#EAE6DD", width=1),
                symbol="o",
            )
            self.plot_widget.addItem(marker)
            state.annotation_items.append(marker)

            text = pg.TextItem(
                label,
                color=state.color,
                anchor=(0.5, 1.4),
            )
            text.setPos(x, y)
            self.plot_widget.addItem(text)
            state.annotation_labels.append(text)

    def _clear_plot_items(self):
        # Clear every data item from the PlotItem, including any
        # stale curves or markers no longer referenced by our states.
        self.plot_widget.getPlotItem().clear()

        for state in self.projectiles:
            state.curve = None
            state.marker = None
            state.velocity_x = None
            state.velocity_y = None
            state.velocity_resultant = None
            state.annotation_items = None
            state.annotation_labels = None
            state.velocity_arrowheads = None

    # ---------------------------------------------------------
    # Plot and independent animation clocks
    # ---------------------------------------------------------

    def _prepare_plot(self):
        all_x = []
        all_y = []

        for state in self.projectiles:
            all_x.extend(point[0] for point in state.trajectory)
            all_y.extend(point[1] for point in state.trajectory)

        if not all_x or not all_y:
            return

        x_min = min(0.0, min(all_x))
        x_max = max(1.0, max(all_x))
        y_min = min(0.0, min(all_y))
        y_max = max(1.0, max(all_y))

        x_padding = max((x_max - x_min) * 0.08, 1.0)
        y_padding = max((y_max - y_min) * 0.15, 1.0)

        self.plot_widget.setXRange(
            x_min - x_padding,
            x_max + x_padding,
            padding=0,
        )
        self.plot_widget.setYRange(
            y_min - y_padding,
            y_max + y_padding,
            padding=0,
        )

    def _advance_animation(self):
        any_running = False

        for state in self.projectiles:
            if state.status != "RUNNING":
                continue

            state.elapsed_time += self.FRAME_SECONDS

            if state.elapsed_time >= state.flight_time:
                state.elapsed_time = state.flight_time
                state.status = "LANDED"
            else:
                any_running = True

        self._update_all_markers()

        if not any_running and not any(
            state.status == "RUNNING"
            for state in self.projectiles
        ):
            self._finish_animation()

    def _update_all_markers(self):
        for state in self.projectiles:
            if state.marker is None or not state.trajectory:
                continue

            x, y = self._position_at_elapsed_time(state)
            state.marker.setData([x], [y])

            self._update_velocity_vectors(state, x, y)

        self._update_telemetry()

    def _position_at_elapsed_time(self, state):
        trajectory = state.trajectory
        last_index = len(trajectory) - 1

        if last_index <= 0 or state.flight_time <= 0:
            return trajectory[-1]

        # Trajectory samples use the configured time step.
        # The final interval may be shorter than that step.
        time_step = self.active_time_step
        position = state.elapsed_time / time_step

        if state.elapsed_time >= state.flight_time:
            return trajectory[-1]

        lower_index = min(int(position), last_index - 1)
        upper_index = lower_index + 1
        fraction = position - lower_index

        x1, y1 = trajectory[lower_index]
        x2, y2 = trajectory[upper_index]

        x = x1 + (x2 - x1) * fraction
        y = y1 + (y2 - y1) * fraction

        return x, y

    def _finish_animation(self):
        self.timer.stop()

        for state in self.projectiles:
            state.elapsed_time = state.flight_time
            state.status = "LANDED"

        self._update_all_markers()

        self.status_label.setText("● COMPLETED")
        self.plot_status.setText("ALL PROJECTILES LANDED")
        self.pause_button.setEnabled(False)
        self.pause_button.setText("Pause")

    # ---------------------------------------------------------
    # Results
    # ---------------------------------------------------------

    def _clear_results(self):
        while self.results_layout.count():
            item = self.results_layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()

    def _display_results(self):
        self._clear_results()
        self.results_placeholder.hide()

        for index, state in enumerate(self.projectiles):
            outputs = state.result.outputs

            heading = QLabel(state.name.upper())
            heading.setStyleSheet(
                f"color: {state.color}; font-size: 10px; "
                "font-weight: 700; letter-spacing: 1px;"
            )

            metrics = (
                ("Range", outputs["horizontal_range"], "m"),
                ("Maximum height", outputs["maximum_height"], "m"),
                ("Flight time", outputs["flight_time"], "s"),
                ("Apex time", outputs["time_to_max_height"], "s"),
            )

            column = QVBoxLayout()
            column.setSpacing(5)
            column.addWidget(heading)

            for label_text, value, unit in metrics:
                label = QLabel(
                    f"{label_text}:  {value:.3f} {unit}"
                )
                label.setStyleSheet(
                    f"color: {COLORS['text']}; font-size: 11px;"
                )
                column.addWidget(label)

            self.results_layout.addLayout(
                column, 0, index
            )

    # ---------------------------------------------------------
    # Simulation controls
    # ---------------------------------------------------------

    def pause_resume(self):
        if not self.experiment_started:
            return

        if self.timer.isActive():
            self.timer.stop()
            self.paused = True
            self.pause_button.setText("Resume")
            self.status_label.setText("● PAUSED")

        elif self.paused:
            if any(
                state.status == "RUNNING"
                for state in self.projectiles
            ):
                self.timer.start()

            self.paused = False
            self.pause_button.setText("Pause")
            self.status_label.setText("● RUNNING")

    def reset_simulation(self):
        self.timer.stop()
        self.paused = False
        self.experiment_started = False

        self._clear_plot_items()

        for state in self.projectiles:
            state.result = None
            state.trajectory = ()
            state.flight_time = 0.0
            state.elapsed_time = 0.0
            state.status = "READY"

        self._clear_results()
        self.comparison_table.setRowCount(0)

        self.telemetry_selector.clear()

        for label in self.telemetry_values.values():
            label.setText("—")
        self.results_placeholder.show()

        self.plot_widget.setTitle(
            "Projectile trajectories",
            color=COLORS["text"],
            size="11pt",
        )

        self.plot_status.setText("AWAITING EXPERIMENT")

        self.run_button.setText("Run experiment")
        self.pause_button.setText("Pause")
        self.pause_button.setEnabled(False)

        self.status_label.setText("● READY")

    def _set_ready_state(self):
        self.status_label.setText("● READY")
        self.status_label.setStyleSheet(
            f"color: {COLORS['success']}; "
            "font-size: 10px; font-weight: 700;"
        )
        self.pause_button.setEnabled(False)

    def _toggle_vectors(self, enabled):
        for state in self.projectiles:
            for item in (
                state.velocity_x,
                state.velocity_y,
                state.velocity_resultant,
            ):
                if item is not None:
                    item.setVisible(enabled)

        if enabled:
            self._update_all_markers()


    def _update_velocity_vectors(self, state, x, y):
        if state.velocity_x is None:
            return

        enabled = self.vector_toggle.isChecked()

        items = [
            state.velocity_x,
            state.velocity_y,
            state.velocity_resultant,
        ]

        for item in items:
            item.setVisible(enabled)

        for arrow in state.velocity_arrowheads or []:
            arrow.setVisible(enabled)

        if not enabled:
            return

        if state.status == "LANDED":
            vx, vy = state.result.outputs["final_velocity"]
        else:
            vx, vy = model.velocity_at_time(
                state.result.inputs["initial_speed"],
                state.result.inputs["launch_angle_deg"],
                state.elapsed_time,
                state.result.inputs["gravity"],
            )

        scale = 0.15

        endpoints = [
            (x + vx * scale, y),
            (x, y + vy * scale),
            (x + vx * scale, y + vy * scale),
        ]

        state.velocity_x.setData(
            [x, endpoints[0][0]], [y, endpoints[0][1]]
        )
        state.velocity_y.setData(
            [x, endpoints[1][0]], [y, endpoints[1][1]]
        )
        state.velocity_resultant.setData(
            [x, endpoints[2][0]], [y, endpoints[2][1]]
        )

        vectors = [(vx, 0), (0, vy), (vx, vy)]

        for arrow, (end_x, end_y), (dx, dy) in zip(
            state.velocity_arrowheads, endpoints, vectors
        ):
            if math.hypot(dx, dy) < 1e-9:
                arrow.setVisible(False)
                continue

            angle = math.degrees(math.atan2(dy, dx))
            arrow_angle = 180.0 - angle

            arrow.setPos(end_x, end_y)
            arrow.setStyle(angle=arrow_angle)
            arrow.setVisible(True)

    def _update_telemetry(self, *_):
        if not hasattr(self, "telemetry_selector"):
            return

        index = self.telemetry_selector.currentIndex()

        if index < 0 or index >= len(self.projectiles):
            return

        state = self.projectiles[index]

        if state.result is None:
            for label in self.telemetry_values.values():
                label.setText("—")
            return

        time = state.elapsed_time

        x, y = self._position_at_elapsed_time(state)

        if state.status == "LANDED":
            vx, vy = state.result.outputs["final_velocity"]
        else:
            vx, vy = model.velocity_at_time(
                state.result.inputs["initial_speed"],
                state.result.inputs["launch_angle_deg"],
                time,
                state.result.inputs["gravity"],
            )

        speed = (vx ** 2 + vy ** 2) ** 0.5

        values = {
            "time": time,
            "x": x,
            "y": y,
            "vx": vx,
            "vy": vy,
            "speed": speed,
        }

        for key, value in values.items():
            self.telemetry_values[key].setText(
                f"{value:.3f}"
            )
    def _populate_comparison_table(self):
        self.comparison_table.setRowCount(len(self.projectiles))

        for row, state in enumerate(self.projectiles):
            outputs = state.result.outputs

            values = [
                state.name,
                f"{outputs['horizontal_range']:.3f}",
                f"{outputs['maximum_height']:.3f}",
                f"{outputs['flight_time']:.3f}",
                f"{outputs['time_to_max_height']:.3f}",
                f"{outputs['initial_speed']:.3f}",
                f"{outputs['final_speed']:.3f}",
            ]

            for column, value in enumerate(values):
                item = QTableWidgetItem(str(value))
                item.setTextAlignment(
                    Qt.AlignmentFlag.AlignCenter
                )
                self.comparison_table.setItem(
                    row, column, item
                )