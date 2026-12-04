from concurrent.futures import CancelledError
import requests

from PySide6.QtCore import *
from PySide6.QtGui import *
from PySide6.QtWidgets import *

import ui.res_rc

from cameldl.DownloadStateManager import *


class DownloadStateWidget(QFrame):
    download_canceled = Signal()

    def __init__(self, style="", download_state=None) -> None:
        super().__init__()

        self.download_state = download_state
        self.style_sheet = style
        self.timer = QTimer()
        self.timer.timeout.connect(self._update_ui)

        self.setMinimumHeight(64)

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
            album_cover.setPixmap(QPixmap(":/project/res/images/album_cover_placeholder.png"))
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

        cancel_button = QPushButton()
        cancel_button.setFixedSize(20, 20)
        cancel_button.setIconSize(QSize(8, 8))
        cancel_button.setIcon(QPixmap(":/project/res/images/cancel_icon.png"))
        cancel_button.setProperty("class", "cancel-button")
        cancel_button.pressed.connect(self._on_cancel_button_clicked)

        progress_h_layout.addWidget(self.progress_bar)
        progress_h_layout.addWidget(self.progress_text)
        v_layout.addWidget(title)
        v_layout.addWidget(artists)
        v_layout.addSpacing(2)
        v_layout.addLayout(progress_h_layout)
        main_h_layout.addWidget(album_cover)
        main_h_layout.addLayout(v_layout)
        main_h_layout.addWidget(cancel_button)

        self._update_ui()
        self.setLayout(main_h_layout)
    
    def _update_ui(self) -> None:
        self.timer.start(1000)

        if self.download_state is None:
            return

        if self.download_state.music.track_count > 0:
            self.progress_text.setText(f"{self.download_state.downloaded_songs}/{self.download_state.music.track_count}")
            self.progress_bar.setValue(100 * self.download_state.downloaded_songs / self.download_state.music.track_count)
        else:
            self.progress_text.setText("Wait...")

        if self.download_state.finished and self.download_state.error_count > 0:
            self.progress_bar.setProperty("class", "progress-bar-error")
            self.progress_bar.setStyleSheet(self.style_sheet)

    def _on_cancel_button_clicked(self) -> None:
        if self.download_state:
            self.download_state.kill()
        self.setParent(None)
        self.download_canceled.emit()


class DownloadsStatesMenu(QFrame):
    closed = Signal()
    _max_download_states = 11

    def __init__(self, style="", parent=None) -> None:
        super().__init__(parent, Qt.WindowType.Popup | Qt.WindowType.FramelessWindowHint | Qt.WindowType.NoDropShadowWindowHint)

        self.custom_style = style

        self.setFixedWidth(300)
        self.setMinimumHeight(20)

        self.main_layout = QVBoxLayout()
        self.main_layout.setSpacing(2)
        self.main_layout.setContentsMargins(2, 2, 2, 2)
        
        self.setLayout(self.main_layout)

        
    def add_download_state(self, download_state : DownloadState) -> None:
        state = DownloadStateWidget(self.custom_style, download_state)
        state.download_canceled.connect(self._on_download_canceled)

        self.main_layout.insertWidget(0, state)  

        total_download_states = self.main_layout.count()

        if total_download_states > self._max_download_states:
            item = self.main_layout.itemAt(total_download_states - 1)
            if not item:
                return

            widget = item.widget()
            if widget:
                widget.setParent(None)
        
        self.adjustSize()
        self.update()
        

    def hideEvent(self, event) -> None:
        self.closed.emit()
        super().hideEvent(event)


    def _on_download_canceled(self) -> None:
        self.adjustSize()
        self.update()