from PySide6.QtCore import *
from PySide6.QtGui import *
from PySide6.QtWidgets import *

from ui import DownloadState_UI
import ui.res_rc

from ui.DownloadState_UI import *
from ui.Music_UI import *


class ResultsPage(QFrame):
    download_music = Signal(Music)

    def __init__(self, style : str) -> None:
        super().__init__()

        self.style_sheet = style
        self.setStyleSheet(style)

        h_layout = QHBoxLayout()
        self.albums_v_layout = QVBoxLayout()
        self.songs_v_layout = QVBoxLayout()
        scroll_area = QScrollArea()
        labels_layout = QHBoxLayout()

        albums_label = QLabel("Albums")
        albums_label.setStyleSheet(style)
        albums_label.setProperty("class", "title")
        albums_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        songs_label = QLabel("Songs")
        songs_label.setStyleSheet(style)
        songs_label.setProperty("class", "title")
        songs_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        labels_layout.setContentsMargins(70, 0, 70, 20)
        labels_layout.addWidget(albums_label)
        labels_layout.addWidget(songs_label)

        for _ in range(15):
            self.albums_v_layout.addWidget(MusicWidget(style))
            self.songs_v_layout.addWidget(MusicWidget(style))
        
        self.albums_v_layout.setSpacing(2)
        self.songs_v_layout.setSpacing(2)

        h_layout.setContentsMargins(70, 20, 70, 70)
        h_layout.addLayout(self.albums_v_layout, 1)
        h_layout.addLayout(self.songs_v_layout, 1)
        h_layout.setSpacing(30)

        scroll_widget = QWidget()
        scroll_widget.setProperty("class", "search-results-scroll-widget")
        scroll_widget.setStyleSheet(style)
        scroll_widget.setLayout(h_layout)
        scroll_area.setWidget(scroll_widget)
        scroll_area.setWidgetResizable(True)

        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 10, 0, 0)
        main_layout.setSpacing(20)
        main_layout.addLayout(labels_layout)
        main_layout.addWidget(scroll_area)
        
        self.setLayout(main_layout)


    def set_results(self, results : dict) -> None:
        self._delete_layout_children(self.albums_v_layout)
        self._delete_layout_children(self.songs_v_layout)

        for i in range(len(results["albums"])):
            music_widget = MusicWidget(self.style_sheet, results["albums"][i])
            music_widget.download_music.connect(self.download_music.emit, results["albums"][i])
            self.albums_v_layout.addWidget(music_widget)
        
        for i in range(len(results["songs"])):
            music_widget = MusicWidget(self.style_sheet, results["songs"][i])
            music_widget.download_music.connect(self.download_music.emit, results["albums"][i])
            self.songs_v_layout.addWidget(music_widget)


    def reset(self) -> None:
        self._delete_layout_children(self.albums_v_layout)
        self._delete_layout_children(self.songs_v_layout)

        for _ in range(15):
            self.albums_v_layout.addWidget(MusicWidget(self.style_sheet))
            self.songs_v_layout.addWidget(MusicWidget(self.style_sheet))


    def _delete_layout_children(self, layout : QLayout) -> None:
        for i in reversed(range(layout.count())):
            item = layout.itemAt(i)
            if not item:
                continue

            item_widget = item.widget()

            if item_widget:
                item_widget.setParent(None)