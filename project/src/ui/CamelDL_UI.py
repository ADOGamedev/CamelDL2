from datetime import datetime, timezone
import random
from pathlib import Path

from PySide6.QtCore import *
from PySide6.QtGui import *
from PySide6.QtWidgets import *

import ui.res_rc

from cameldl.CamelDL import *
from cameldl.tools import *

from ui.DownloadState_UI import *
from ui.Settings_UI import *
from ui.Worker import *
from ui.ResultsPage import *
from ui.PathCollisionDialog import *


class CamelDL_App(QMainWindow):
    cameldl = CamelDL()
    selected_directory = ""

    def __init__(self) -> None:
        super().__init__()

        self.setWindowTitle("CamelDL")
        self.resize(1000, 700)

        QFontDatabase.addApplicationFont(":/project/res/fonts/MomoTrustDisplay-Regular.ttf")

        self.threadpool = QThreadPool()

        self.style_sheet = self._get_style()
        self.setStyleSheet(self.style_sheet)

        self.results_page = ResultsPage(self.style_sheet)
        self.results_page.download_music.connect(self._on_download_music_pressed)

        self.settings_widget = SettingsWidget(style=self.style_sheet)
        self.settings_widget.max_download_tasks_changed.connect(self.cameldl.update_max_download_tasks)

        shortcut = QShortcut(self)
        shortcut.setKey("Esc")
        shortcut.activated.connect(self._on_back_button_pressed)

        self.downloads_button = QToolButton()
        self.downloads_button.setCheckable(True)
        self.downloads_button.setStyleSheet(self.style_sheet)
        self.downloads_button.setIcon(QPixmap(":/project/res/images/download_icon.png"))
        self.downloads_button.setIconSize(QSize(20, 20))
        self.downloads_button.setFixedSize(45, 45)
        self.downloads_button.clicked.connect(self._on_downloads_states_button_pressed)

        settings_button = QPushButton()
        settings_button.setCheckable(True)
        settings_button.setStyleSheet(self.style_sheet)
        settings_button.setIcon(QPixmap(":/project/res/images/settings_icon.png"))
        settings_button.setIconSize(QSize(22, 22))
        settings_button.setFixedSize(45, 45)
        settings_button.clicked.connect(self._on_settings_button_pressed)

        self.back_button = QToolButton()
        self.back_button.setStyleSheet(self.style_sheet)
        self.back_button.setIcon(QPixmap(":/project/res/images/back_icon.png"))
        self.back_button.setIconSize(QSize(20, 20))
        self.back_button.setFixedSize(45, 45)
        self.back_button.clicked.connect(self._on_back_button_pressed)
        self.back_button.hide()

        self.downloads_states_menu = DownloadsStatesMenu(self.style_sheet, self)
        self.downloads_states_menu.closed.connect(lambda: self.downloads_button.setChecked(False))

        cameldl_logo = QLabel()

        logo = QPixmap(":/project/res/images/cameldl_logo.png")
        transformation_mode = Qt.TransformationMode.SmoothTransformation
        rand = random.random()

        if datetime.now(timezone.utc).month == 12:
            logo = QPixmap(":/project/res/images/xmas_cameldl.svg")
        if datetime.now(timezone.utc).month == 10:
            logo = QPixmap(":/project/res/images/hallowing_cameldl.svg")
        if rand > 0.98:
            logo = QPixmap(":/project/res/images/pixel_cameldl.png")
            transformation_mode = Qt.TransformationMode.FastTransformation
        if rand > 0.993:
            logo = QPixmap(":/project/res/images/old_cameldl.png")

        pixmap = logo
        cameldl_logo.setPixmap(pixmap.scaled(
            400, 300,
            Qt.AspectRatioMode.KeepAspectRatio,
            transformation_mode
        ))

        cameldl_logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        cameldl_logo.setSizePolicy(QSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Maximum))

        self.search_bar = QLineEdit()
        self.search_bar.setPlaceholderText("Enter song, album or YTMusic URL")
        self.search_bar.setFixedHeight(50)
        self.search_bar.setMinimumWidth(200)
        self.search_bar.returnPressed.connect(self._on_search_bar_return_pressed)

        downloads_h_layout = QHBoxLayout()
        downloads_h_layout.setContentsMargins(0, 0, 0, 0)
        downloads_h_layout.addWidget(self.back_button)
        downloads_h_layout.addStretch()
        downloads_h_layout.addWidget(settings_button)
        downloads_h_layout.addWidget(self.downloads_button)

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

    def keyReleaseEvent(self, event) -> None:
        if event.key() == Qt.Key.Key_F3:
            if logger.debug:
                logger.print_debug(f"{Color.BLUE} LOGGER: deactivating debug mode.{Color.RESET}")
                logger.debug = False
            else:
                logger.debug = True
                logger.print_debug(f"{Color.BLUE} LOGGER: activated debug mode.{Color.RESET}")

    def _on_downloads_states_button_pressed(self, checked : bool) -> None:
        if not checked:
            self.downloads_states_menu.hide()
            return
        
        self._show_downloads_states_menu()


    def _show_downloads_states_menu(self) -> None:
        menu = self.downloads_states_menu

        button = self.downloads_button

        pos = button.mapToGlobal(button.rect().bottomRight()) # type: ignore

        menu.move(pos.x() - menu.width(), pos.y())
        menu.show()
        
        self.downloads_button.setChecked(True)


    def _on_settings_button_pressed(self) -> None:
        self.settings_widget.show()
    

    def _on_back_button_pressed(self) -> None:
        if self.back_button.isVisible():
            if self.search_worker:
                self.search_worker.stop()
                self.search_worker = None

            self.back_button.hide()
            self.results_page.hide()
            self.main_widget.show()


    def _on_search_bar_return_pressed(self) -> None:
        query = self.search_bar.text()
        if query.startswith("https://music.youtube.com/"):
            music = self.cameldl.url_to_music(query)
            if music:
                self._on_download_music_pressed(music)

            return

        self.results_page.reset(settings.get_config("search_results_limit"))

        self.search_worker = Worker(
            self.cameldl.make_full_search,
            query,
            limit=settings.get_config("search_results_limit")
        )
        self.search_worker.signals.finished.connect(self._on_search_finished)
        self.threadpool.start(self.search_worker)

        self.results_page.show()
        self.main_widget.hide()
        self.back_button.show()


    def _on_search_finished(self, results : dict) -> None:
        self.results_page.set_results(results)


    def _on_download_music_pressed(self, music : Music) -> None:
        self.selected_directory = self._exec_select_directory()
        if not self.selected_directory:
            return

        download_state = self._get_download_state(music, f"{self.selected_directory}/{music.album}/")
        if not download_state:
            return

        self.downloads_states_menu.add_download_state(download_state)

        self._show_downloads_states_menu()

    def _get_download_state(self, music : Music, path : str) -> DownloadState  | None:
        """Get a valid download state for the music.
        Returns a valid DownloadState or None if the recursion limit is hit."""

        download_state = self.cameldl.download(music, path, False)
        if not download_state:
            new_path = self._popup_dir_collision(path, music)
            if not new_path:
                return None

            return self._get_download_state(music, new_path)
        
        return download_state

        
    def _popup_dir_collision(self, path : str, music : Music) -> str | None:
        dlg = PathCollisionDialog(path, music, self.style_sheet, self)
        if not dlg.exec():
            return None

        return dlg.new_path

    def _exec_select_directory(self) -> None|str:
        file_dialog = QFileDialog(self)
        file_dialog.setDirectory(settings.get_config("default_path"))
        file_dialog.setStyleSheet(self.style_sheet)
        file_dialog.setFileMode(QFileDialog.Directory) # type: ignore
        file_dialog.setOption(QFileDialog.ShowDirsOnly, True) # type: ignore
        file_dialog.setOption(QFileDialog.DontUseNativeDialog, False) # type: ignore
        
        if file_dialog.exec() == QFileDialog.Accepted: # type: ignore
            return file_dialog.selectedFiles()[0]
        else:
            return None


    def _get_style(self) -> str:
        style_path = Path(__file__).resolve().parent / "style.css"
        with open(style_path, "r", encoding="utf-8") as f:
            return f.read()
    

    def closeEvent(self, event : QCloseEvent) -> None:
        if self.cameldl.is_any_download_active():
            should_quit = self._popup_close_warning()

            if not should_quit:
                event.ignore()
            else:
                self.cameldl.cancel_all_downloads()


    def _popup_close_warning(self) -> bool:
        """Shows a dialog asking for confirmation to quit if there is a download active.
        Returns a bool indicating if the app should quit"""

        dlg = QMessageBox(self)
        dlg.setWindowTitle("Warning!")
        dlg.setText("There are downloads in progress are you sure you want to quit?")
        dlg.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        dlg.setIcon(QMessageBox.Icon.Warning)

        button = dlg.exec()

        return button == QMessageBox.StandardButton.Yes

    

