import multiprocessing

from pathlib import Path

from cameldl.CamelDL import *

from PySide6.QtCore import *
from PySide6.QtGui import *
from PySide6.QtWidgets import *

import ui.res_rc


class Settings(QWidget):
    spotdl_threads = 4
    max_download_tasks = 2
    search_results_limit = 20

    def __init__(self, cameldl : CamelDL, style="") -> None:
        super().__init__()

        self.cameldl = cameldl

        self.style_sheet = style
        self.setStyleSheet(style)

        self.main_layout = QVBoxLayout()
        self.main_layout.setSpacing(3)
        self.main_layout.setContentsMargins(70, 70, 70, 70)

        self._add_setting(
            title="SpotDL threads",
            info=("This controls how many songs will be downloaded simultaneously in a certain task.\n" + 
                  "WARNING: if you use too many threads your IP might get blocked temporally."),
            value_range=(1, multiprocessing.cpu_count()),
            receiver=
                lambda value: (
                    setattr(self, "spotdl_threads", value),
                    self.cameldl.set_spotdl_threads(value)
                ),
            default=self.spotdl_threads
        )

        self._add_setting(
            title="Max download tasks",
            info="This controls how many download tasks can be active at the same time.",
            value_range=(1, 99),
            receiver=
                lambda value: (
                    setattr(self, "max_download_tasks", value),
                    self.cameldl.set_max_download_tasks(value)
                ),
            default=self.max_download_tasks
        )

        self._add_setting(
            title="Number of search results",
            info="This controls how many songs or albums will the search return.",
            value_range=(1, 99),
            receiver=lambda value: setattr(self, "search_results_limit", value),
            default=self.search_results_limit
        )

        self.setLayout(self.main_layout)

    
    def _add_setting(self, title : str, info : str, value_range : tuple, receiver, default=1) -> None:
        setting_label = QLabel(title)
        setting_label.setProperty("class", "title")
        setting_label.setStyleSheet(self.style_sheet)

        setting_info = QLabel(info)
        setting_info.setProperty("class", "secondary-label")
        setting_info.setStyleSheet(self.style_sheet)

        setting_spinbox = QSpinBox()
        setting_spinbox.setValue(default)
        setting_spinbox.setRange(value_range[0], value_range[1])
        setting_spinbox.setStyleSheet(self.style_sheet)
        setting_spinbox.setFixedWidth(80)
        setting_spinbox.setAlignment(Qt.AlignmentFlag.AlignCenter)

        setting_spinbox.valueChanged.connect(
            lambda value: self._on_value_changed(value, value_range, receiver, setting_spinbox)
        )

        self.main_layout.addWidget(setting_label)
        self.main_layout.addWidget(setting_info)
        self.main_layout.addSpacing(10)
        self.main_layout.addWidget(setting_spinbox)
        self.main_layout.addStretch()

    
    def _on_value_changed(self, value : int, value_range : tuple, receiver, setting_spinbox : QSpinBox):
        receiver(value)

        if value <= value_range[0]:
            custom_style = self.style_sheet + """
            QSpinBox::down-button {
                border: 1px solid #6f6f6f;
                background: #393b3d;
                image: url(:/res/images/down_arrow_disabled.png);
            }
            QSpinBox::down-button:hover {
                border: 1px solid #6f6f6f;
                background: #393b3d;
            } """
        elif value >= value_range[1]:
            custom_style = self.style_sheet + """
            QSpinBox::up-button {
                border: 1px solid #6f6f6f;
                background: #393b3d;
                image: url(:/res/images/up_arrow_disabled.png);
            }
            QSpinBox::up-button:hover {
                border: 1px solid #6f6f6f;
                background: #393b3d;
            }
            """
        else:
            custom_style = self.style_sheet

        setting_spinbox.setStyleSheet(custom_style)