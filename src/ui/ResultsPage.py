from PySide6.QtCore import *
from PySide6.QtGui import *
from PySide6.QtWidgets import *

from ui import DownloadState_UI
import ui.res_rc

from ui.DownloadState_UI import *
from ui.Music_UI import *
from ui.Worker import *

class ResultsPage(QFrame):
    download_music = Signal(Music)

    def __init__(self, style : str) -> None:
        super().__init__()

        self.style_sheet = style
        self.setStyleSheet(style)

        self.threadpool = QThreadPool()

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
        
        self.reset()

        self.albums_v_layout.setSpacing(2)
        self.songs_v_layout.setSpacing(2)

        h_layout.setContentsMargins(70, 20, 70, 70)
        h_layout.addLayout(self.albums_v_layout, 1)
        h_layout.addLayout(self.songs_v_layout, 1)
        h_layout.setSpacing(30)

        scroll_widget = QWidget()
        scroll_widget.setProperty("class", "scroll-widget")
        scroll_widget.setStyleSheet(style)
        scroll_widget.setLayout(h_layout)
        scroll_area.setProperty("class", "results-page-scroll-area")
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

        albums = results.get("albums", [])
        songs = results.get("songs", [])

        row_count = max(len(albums), len(songs))

        if row_count <= 0:
            self._add_no_results_label(self.albums_v_layout, "albums")
            self._add_no_results_label(self.songs_v_layout, "songs")

            self.albums_v_layout.addStretch()
            self.songs_v_layout.addStretch()
            return

        for i in range(row_count):
            if i < len(albums):
                self._add_music_widget(self.albums_v_layout, albums[i])
            else:
                self._add_empty_widget(self.albums_v_layout)

            if i < len(songs):
                self._add_music_widget(self.songs_v_layout, songs[i])
            else:
                self._add_empty_widget(self.songs_v_layout)
        
        self.albums_v_layout.addStretch()
        self.songs_v_layout.addStretch()

        self.worker = Worker(
            self.set_all_album_covers
        )
        self.threadpool.start(self.worker)


    def set_all_album_covers(self) -> bool:
        success = True

        for i in range(max(self.songs_v_layout.count(), self.albums_v_layout.count())):
            song_widget = self._get_layout_widget(self.songs_v_layout, i)
            album_widget = self._get_layout_widget(self.albums_v_layout, i)

            if isinstance(song_widget, MusicWidget):
                success &= song_widget.set_album_cover()

            if isinstance(album_widget, MusicWidget):
                success &= album_widget.set_album_cover()
        
        return success


    def reset(self, limit=20) -> None:
        self._delete_layout_children(self.albums_v_layout)
        self._delete_layout_children(self.songs_v_layout)

        for _ in range(limit):
            self.albums_v_layout.addWidget(MusicWidget(self.style_sheet, enabled=False))
            self.songs_v_layout.addWidget(MusicWidget(self.style_sheet, enabled=False))
        
        self.albums_v_layout.addStretch()
        self.songs_v_layout.addStretch()

    
    def _add_no_results_label(self, layout : QLayout, filter : SearchFilter) -> None:
        no_results_label = QLabel(f"Sorry, no {filter} were found")
        no_results_label.setStyleSheet(self.style_sheet)
        no_results_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(no_results_label)


    def _add_music_widget(self, layout : QLayout, music : Music) -> None:
        music_widget = MusicWidget(self.style_sheet, music)
        music_widget.setFixedHeight(64)
        music_widget.download_music.connect(lambda: self.download_music.emit(music))
        layout.addWidget(music_widget)

    def _add_empty_widget(self, layout : QLayout) -> None:
        empty_widget = QWidget()
        empty_widget.setFixedHeight(64)
        layout.addWidget(empty_widget)


    def _delete_layout_children(self, layout : QLayout) -> None:
        for i in reversed(range(layout.count())):
            item_widget = self._get_layout_widget(layout, i)

            if item_widget:
                item_widget.setParent(None)
    
    def _get_layout_widget(self, layout : QLayout, i : int) -> None|QWidget:
        if i >= layout.count():
            return None

        item = layout.itemAt(i)
        if not item:
            return None

        return item.widget()