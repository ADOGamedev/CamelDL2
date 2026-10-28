import requests

from PySide6.QtCore import *
from PySide6.QtGui import *
from PySide6.QtWidgets import *
from ytmusicapi.setup import main

import res_rc

from CamelDL import *

class DownloadStateWidget(QFrame):
    def __init__(self, style="", download_state=None) -> None:
        super().__init__()

        self.download_state = download_state
        self.timer = QTimer()
        self.timer.timeout.connect(self._update_ui)

        main_h_layout = QHBoxLayout()
        main_h_layout.setSpacing(10)
        main_h_layout.setContentsMargins(5, 5, 5, 5)

        v_layout = QVBoxLayout()
        v_layout.setSpacing(0)
        v_layout.setContentsMargins(0, 0, 0, 0)
        
        progress_h_layout = QHBoxLayout()
        progress_h_layout.setSpacing(15)
        progress_h_layout.setContentsMargins(0, 0, 0, 0)

        album_cover = QLabel()
        if download_state:
            images_bytes = requests.get(download_state.music.album_cover).content
            pixmap = QPixmap()
            if pixmap.loadFromData(images_bytes):
                album_cover.setPixmap(pixmap)
        else:
            album_cover.setPixmap(QPixmap(":/res/images/album_cover_placeholder.png"))
        album_cover.setScaledContents(True)
        album_cover.setFixedSize(50, 50)

        title = QLabel("Title")
        if download_state:
            title = QLabel(download_state.music.title)
        title.setStyleSheet(style)
        artists = QLabel("Artist")
        if download_state:
            artists = QLabel(", ".join(download_state.music.artists))
        artists.setProperty("class", "secondary-label")
        artists.setStyleSheet(style)

        self.progress_bar = QProgressBar()
        self.progress_bar.setStyleSheet(style)
        self.progress_bar.setFixedHeight(6)
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(False)
        self.progress_text = QLabel("0/0")
        self.progress_text.setProperty("class", "secondary-label")
        self.progress_text.setStyleSheet(style)
        self.progress_text.setMinimumWidth(30)
        self.progress_text.setAlignment(Qt.AlignmentFlag.AlignCenter)

        progress_h_layout.addWidget(self.progress_bar)
        progress_h_layout.addWidget(self.progress_text)
        v_layout.addWidget(title)
        v_layout.addWidget(artists)
        v_layout.addSpacing(2)
        v_layout.addLayout(progress_h_layout)
        main_h_layout.addWidget(album_cover)
        main_h_layout.addLayout(v_layout)

        self._update_ui()
        self.setLayout(main_h_layout)
    
    def _update_ui(self) -> None:
        self.timer.start(1000)

        if self.download_state is None:
            return

        self.progress_text.setText(f"{self.download_state.downloaded_songs}/{self.download_state.music.track_count}")
        self.progress_bar.setValue(100 * self.download_state.downloaded_songs / self.download_state.music.track_count)


class DownloadsStatesMenu(QFrame):
    closed = Signal()

    def __init__(self, style="", parent=None) -> None:
        self.custom_style = style

        super().__init__(parent, Qt.WindowType.Popup)

        self.setFixedWidth(300)
        self.setMinimumHeight(20)

        self.main_layout = QVBoxLayout()
        self.main_layout.setSpacing(2)
        self.main_layout.setContentsMargins(2, 2, 2, 2)

        self.setLayout(self.main_layout)

        
    def add_download_state(self, download_state : DownloadState) -> None:
        state = DownloadStateWidget(self.custom_style, download_state)
        self.main_layout.addWidget(state)


    def hideEvent(self, event) -> None:
        self.closed.emit()
        super().hideEvent(event)

        
class CamelDL_App(QMainWindow):
    cameldl = CamelDL()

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
        downloads_button.clicked.connect(self._on_downloads_states_button_pressed)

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
        downloads_h_layout.addStretch()
        downloads_h_layout.addWidget(downloads_button)

        v_layout = QVBoxLayout()
        v_layout.setContentsMargins(70, 70, 70, 70)
        v_layout.setSpacing(50)
        v_layout.addWidget(cameldl_logo)
        v_layout.addWidget(self.search_bar)

        main_layout = QVBoxLayout()
        main_layout.addLayout(downloads_h_layout)
        main_layout.addStretch()
        main_layout.addLayout(v_layout)
        main_layout.addStretch()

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


    def _on_search_bar_return_pressed(self) -> None:
        results = self.cameldl.make_full_search(self.search_bar.text())
        self.cameldl.download(results["songs"][0], "/run/media/adorian/KINGSTON/My Projects/Python projects/CamelDL2/downloading_tests")
        self.cameldl.download(results["songs"][1], "/run/media/adorian/KINGSTON/My Projects/Python projects/CamelDL2/downloading_tests")
        self.cameldl.download(results["albums"][0], "/run/media/adorian/KINGSTON/My Projects/Python projects/CamelDL2/downloading_tests")
        self.cameldl.download(results["albums"][1], "/run/media/adorian/KINGSTON/My Projects/Python projects/CamelDL2/downloading_tests")
        for state in self.cameldl.downloads:
            self.downloads_states_menu.add_download_state(state)


    def _get_style(self) -> str:
        with open("src/style.css", "r", encoding="utf-8") as f:
            return f.read()