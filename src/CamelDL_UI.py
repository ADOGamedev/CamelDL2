from PySide6.QtCore import *
from PySide6.QtGui import *
from PySide6.QtWidgets import *

import res_rc

from CamelDL import *


class CamelDL_App(QMainWindow):
    def __init__(self) -> None:
        super().__init__()

        self.setWindowTitle("CamelDL")

        QFontDatabase.addApplicationFont(":/res/fonts/MomoTrustDisplay-Regular.ttf")

        style = self._get_style()
        self.setStyleSheet(style)

        downloads_button = QToolButton()
        downloads_button.setCheckable(True)
        downloads_button.setStyleSheet(style)
        downloads_button.setIcon(QPixmap(":/res/images/download_icon.png"))
        downloads_button.setIconSize(QSize(20, 20))
        downloads_button.setFixedSize(45, 45)

        cameldl_logo = QLabel()
        cameldl_logo.setPixmap(QPixmap(":/res/images/cameldl_logo.svg"))
        cameldl_logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        cameldl_logo.setSizePolicy(QSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Maximum))

        search_bar = QLineEdit()
        search_bar.setPlaceholderText("Enter song, album or url")
        search_bar.setFixedHeight(50)
        search_bar.setMinimumWidth(200)

        downloads_h_layout = QHBoxLayout()
        downloads_h_layout.setContentsMargins(0, 0, 0, 0)
        downloads_h_layout.addStretch()
        downloads_h_layout.addWidget(downloads_button)

        v_layout = QVBoxLayout()
        v_layout.setContentsMargins(70, 70, 70, 70)
        v_layout.setSpacing(50)
        v_layout.addWidget(cameldl_logo)
        v_layout.addWidget(search_bar)

        main_layout = QVBoxLayout()
        main_layout.addLayout(downloads_h_layout)
        main_layout.addStretch()
        main_layout.addLayout(v_layout)
        main_layout.addStretch()

        dummy_widget = QWidget()
        dummy_widget.setLayout(main_layout)

        self.setCentralWidget(dummy_widget)


    def _get_style(self) -> str:
        with open("src/style.css", "r", encoding="utf-8") as f:
            return f.read()