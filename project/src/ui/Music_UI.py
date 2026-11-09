import requests

from PySide6.QtCore import *
from PySide6.QtGui import *
from PySide6.QtWidgets import *

import ui.res_rc

from cameldl.music_classes import *


class MusicWidget(QFrame):
    download_music = Signal(Music)

    def __init__(self, style="", music=None, enabled=True) -> None:
        super().__init__()

        self.setStyleSheet(style)
        self.music = music
        self.setMinimumWidth(200)

        main_h_layout = QHBoxLayout()
        main_h_layout.setSpacing(10)
        main_h_layout.setContentsMargins(5, 5, 5, 5)

        v_layout = QVBoxLayout()
        v_layout.setSpacing(0)
        v_layout.setContentsMargins(0, 0, 0, 0)

        self.album_cover = QLabel()
        self.album_cover.setPixmap(QPixmap(":/project/res/images/album_cover_placeholder.png"))
        self.album_cover.setScaledContents(True)
        self.album_cover.setFixedSize(50, 50)

        title = QLabel("Loading...")
        title.setAlignment(Qt.AlignmentFlag.AlignLeft)
        if music:
            title = QLabel(music.title)
        title.setStyleSheet(style)
        artists = QLabel("Loading...")
        artists.setAlignment(Qt.AlignmentFlag.AlignLeft)
        if music:
            artists = QLabel(", ".join(music.artists))
        artists.setProperty("class", "secondary-label")
        artists.setStyleSheet(style)

        download_button = QPushButton()
        
        icon_size = 20 if enabled else 17
        download_button.setIconSize(QSize(icon_size, icon_size))
        download_button.setFixedSize(40, 40)
        download_button.setStyleSheet(style)
        download_button.pressed.connect(self._on_download_button_pressed)
        download_button.setEnabled(enabled)
        if enabled:
            download_button.setIcon(QPixmap(":/project/res/images/download_icon.png"))
        else:
            download_button.setIcon(QPixmap(":/project/res/images/download_icon_disabled.png"))

        v_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        v_layout.addWidget(title)
        v_layout.addWidget(artists)
        main_h_layout.addWidget(self.album_cover)
        main_h_layout.addLayout(v_layout)
        main_h_layout.addStretch()
        main_h_layout.addWidget(download_button)

        self.setLayout(main_h_layout)
    

    def set_album_cover(self) -> bool:
        if not self.music:
            return False

        images_bytes = requests.get(self.music.album_cover).content
        pixmap = QPixmap()
        if pixmap.loadFromData(images_bytes):
            self.album_cover.setPixmap(pixmap)
            return True
        
        return False


    def _on_download_button_pressed(self) -> None:
        if self.music:
            self.download_music.emit(self.music)