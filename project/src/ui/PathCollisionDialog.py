from os import pathconf
from PySide6.QtCore import *
from PySide6.QtGui import *
from PySide6.QtWidgets import *

from cameldl.music_classes import *
from cameldl.Settings import *


class PathCollisionDialog(QDialog):
    new_path = ""

    def __init__(self, path : str, music : Music, style="", parent=None):
        super().__init__(parent)

        self.new_path = path[:-1] + " (other)/"
        self.setStyleSheet(style)
        self.style_sheet = style

        self.setWindowTitle("Path collision")

        QBtn = (QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)

        icon_label = QLabel(self)
        icon = self.style().standardIcon(QStyle.StandardPixmap.SP_MessageBoxWarning)
        icon_label.setPixmap(icon.pixmap(48, 48))
        icon_label.setFixedSize(48, 48)

        button_box = QDialogButtonBox(QBtn)
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)
        for btn in button_box.buttons():
            btn.setMinimumHeight(23)
            btn.setStyleSheet(self.style_sheet + """QPushButton, QPushButton:hover, QPushButton:pressed {
                font: 12px "Momo Trust Display";
                border-radius: 11px;
                padding-left: 2px;
                padding-right: 2px}
            QPushButton:pressed {border-radius: 9px}""")
        
        layout = QVBoxLayout()
        message = QLabel(f'Album "{music.album}" collides with a different album\nat "{path}"\n Please indicate a path for downloading.')
        message.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        h_layout = QHBoxLayout()
        h_layout.addWidget(icon_label)
        h_layout.addWidget(message)

        path_h_layout = QHBoxLayout()
        self.path_line_edit = QLineEdit()
        self.path_line_edit.setText(self.new_path)
        self.path_line_edit.setStyleSheet(self.style_sheet + "QLineEdit { font-size: 12px; border-radius: 11px; }")
        self.path_line_edit.setFixedHeight(23)
        self.path_line_edit.textChanged.connect(lambda text: self.__setattr__("new_path", text))

        self.path_button = QToolButton()
        self.path_button.setIcon(QPixmap(":/project/res/images/folder_icon.png"))
        self.path_button.setStyleSheet(self.style_sheet + "QToolButton, QToolButton:hover, QToolButton:pressed { border-radius: 7px; }")
        self.path_button.setIconSize(QSize(15, 15))
        self.path_button.setFixedSize(23, 23)
        self.path_button.pressed.connect(lambda: self._exec_file_dialog(path))

        path_h_layout.addWidget(self.path_line_edit)
        path_h_layout.addWidget(self.path_button)

        layout.addLayout(h_layout)
        layout.addLayout(path_h_layout)
        layout.addWidget(button_box)

        self.setLayout(layout)
        
    def _exec_file_dialog(self, path : str) -> None:
        file_dialog = QFileDialog(self)
        file_dialog.setDirectory(settings.get_config("default_path"))
        file_dialog.setFileMode(QFileDialog.Directory) # type: ignore
        file_dialog.setOption(QFileDialog.ShowDirsOnly, True) # type: ignore
        file_dialog.setOption(QFileDialog.DontUseNativeDialog, False) # type: ignore
        
        
        if file_dialog.exec() == QFileDialog.Accepted: # type: ignore
            self.path_line_edit.setText(file_dialog.selectedFiles()[0])

        self.path_button.setDown(False)
        self.path_button.clearFocus()
        self.path_button.update()