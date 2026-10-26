from PySide6.QtCore import *
from PySide6.QtGui import *
from PySide6.QtWidgets import *
from ytmusicapi.setup import main

import res_rc

from CamelDL import *

class DownloadStateWidget(QFrame):
    def __init__(self, style="", download_state=None) -> None:
        self.download_state = download_state

        super().__init__()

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
        album_cover.setPixmap(QPixmap(":/res/images/album_cover_placeholder.png"))
        album_cover.setScaledContents(True)
        album_cover.setFixedSize(50, 50)

        title = QLabel("A Night at the Opera")
        title.setStyleSheet(style)
        artists = QLabel("Queen")
        artists.setProperty("class", "secondary-label")
        artists.setStyleSheet(style)

        progress_bar = QProgressBar()
        progress_bar.setStyleSheet(style)
        progress_bar.setFixedHeight(6)
        progress_bar.setValue(25)
        progress_bar.setTextVisible(False)
        progress_text = QLabel("4/16")
        progress_text.setProperty("class", "secondary-label")
        progress_text.setStyleSheet(style)

        progress_h_layout.addWidget(progress_bar)
        progress_h_layout.addWidget(progress_text)
        v_layout.addWidget(title)
        v_layout.addWidget(artists)
        v_layout.addSpacing(2)
        v_layout.addLayout(progress_h_layout)
        main_h_layout.addWidget(album_cover)
        main_h_layout.addLayout(v_layout)

        self.setLayout(main_h_layout)


class DownloadsStatesMenu(QFrame):
    closed = Signal()

    def __init__(self, style="", parent=None) -> None:
        super().__init__(parent, Qt.WindowType.Popup)

        self.setFixedWidth(300)

        layout = QVBoxLayout()
        layout.setSpacing(2)
        layout.setContentsMargins(2, 2, 2, 2)

        for i in range(6):
            state = DownloadStateWidget(style)
            layout.addWidget(state)

        self.setLayout(layout)
        

    def hideEvent(self, event) -> None:
        self.closed.emit()
        super().hideEvent(event)

        
class CamelDL_App(QMainWindow):
    """Main CamelDL app window"""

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

        text = ""
        for result in results["albums"]:
            text += result.title + "\n"

        self.setCentralWidget(QLabel(text))


    def _get_style(self) -> str:
        with open("src/style.css", "r", encoding="utf-8") as f:
            return f.read()