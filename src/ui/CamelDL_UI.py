from PySide6.QtCore import *
from PySide6.QtGui import *
from PySide6.QtWidgets import *

import ui.res_rc

from cameldl.CamelDL import *
from ui.DownloadState_UI import *
from ui.SearchWorker import *
from ui.ResultsPage import *


class CamelDL_App(QMainWindow):
    cameldl = CamelDL()

    def __init__(self) -> None:
        super().__init__()

        self.setWindowTitle("CamelDL")

        QFontDatabase.addApplicationFont(":/res/fonts/MomoTrustDisplay-Regular.ttf")

        self.threadpool = QThreadPool()

        style = self._get_style()
        self.setStyleSheet(style)

        self.results_page = ResultsPage(style)

        shortcut = QShortcut(self)
        shortcut.setKey("Esc")
        shortcut.activated.connect(self._on_back_button_pressed)

        downloads_button = QToolButton()
        downloads_button.setCheckable(True)
        downloads_button.setStyleSheet(style)
        downloads_button.setIcon(QPixmap(":/res/images/download_icon.png"))
        downloads_button.setIconSize(QSize(20, 20))
        downloads_button.setFixedSize(45, 45)
        downloads_button.clicked.connect(self._on_downloads_states_button_pressed)

        self.back_button = QToolButton()
        self.back_button.setStyleSheet(style)
        self.back_button.setIcon(QPixmap(":/res/images/back_icon.png"))
        self.back_button.setIconSize(QSize(20, 20))
        self.back_button.setFixedSize(45, 45)
        self.back_button.clicked.connect(self._on_back_button_pressed)
        self.back_button.hide()

        self.downloads_states_menu = DownloadsStatesMenu(style, self)
        self.downloads_states_menu.closed.connect(lambda: downloads_button.setChecked(False))

        cameldl_logo = QLabel()
        cameldl_logo.setPixmap(QPixmap(":/res/images/cameldl_logo.svg"))
        cameldl_logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        cameldl_logo.setSizePolicy(QSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Maximum))

        self.search_bar = QLineEdit()
        self.search_bar.setPlaceholderText("Enter song, album or url")
        self.search_bar.setFixedHeight(50)
        self.search_bar.setMinimumWidth(200)
        self.search_bar.returnPressed.connect(self._on_search_bar_return_pressed)

        downloads_h_layout = QHBoxLayout()
        downloads_h_layout.setContentsMargins(0, 0, 0, 0)
        downloads_h_layout.addWidget(self.back_button)
        downloads_h_layout.addStretch()
        downloads_h_layout.addWidget(downloads_button)

        v_layout = QVBoxLayout()
        v_layout.setContentsMargins(70, 70, 70, 70)
        v_layout.setSpacing(50)
        v_layout.addStretch()
        v_layout.addWidget(cameldl_logo)
        v_layout.addWidget(self.search_bar)
        v_layout.addStretch()

        self.main_widget = QWidget()
        self.main_widget.setLayout(v_layout)

        main_layout = QVBoxLayout()
        main_layout.addLayout(downloads_h_layout)
        main_layout.addWidget(self.main_widget)
        main_layout.addWidget(self.results_page)
        self.results_page.hide()

        dummy_widget = QWidget()
        dummy_widget.setLayout(main_layout)

        self.setCentralWidget(dummy_widget)


    def _on_downloads_states_button_pressed(self, checked : bool) -> None:
        menu = self.downloads_states_menu

        if not checked:
            menu.hide()
            return

        button = self.sender()

        pos = button.mapToGlobal(button.rect().bottomRight()) # type: ignore

        menu.move(pos.x() - menu.width(), pos.y())
        menu.show()
    

    def _on_back_button_pressed(self) -> None:
        if self.back_button.isVisible():
            if self.search_worker:
                self.search_worker.stop()
                self.search_worker = None

            self.back_button.hide()
            self.results_page.hide()
            self.main_widget.show()


    def _on_search_bar_return_pressed(self) -> None:
        self.search_worker = SearchWorker(
            self.cameldl.make_full_search,
            self.search_bar.text()
        )
        self.search_worker.signals.finished.connect(self._on_search_finished)
        self.threadpool.start(self.search_worker)

        self.results_page.show()
        self.main_widget.hide()
        self.back_button.show()


    def _on_search_finished(self, results : dict) -> None:
        self.results_page.set_results(results)


    def _get_style(self) -> str:
        with open("src/ui/style.css", "r", encoding="utf-8") as f:
            return f.read()