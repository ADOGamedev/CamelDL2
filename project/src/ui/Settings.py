import json
import multiprocessing
from os import supports_bytes_environ
import sys
import platformdirs

from pathlib import Path

from cameldl.CamelDL import *

from PySide6.QtCore import *
from PySide6.QtGui import *
from PySide6.QtWidgets import *

import ui.res_rc
from ui.Browsers_UI import *



class Settings(QWidget):
    settings = {
        "spotdl_threads": 4,
        "max_download_tasks": 2,
        "search_results_limit": 20,
        "default_path": platformdirs.user_music_dir(),
        "cookies_file": "",
        "browser": "None",
        "album_subfolder": True
    }

    def __init__(self, cameldl : CamelDL, style="") -> None:
        super().__init__()

        self.CONFIG_PATH = self._config_dir() / "config.json"
        self.DEFAULT_CONFIG_PATH = self._resource_path("config.default.json")

        self.cameldl = cameldl

        self.style_sheet = style
        self.setStyleSheet(style)

        self.main_layout = QVBoxLayout()
        self.main_layout.setSpacing(3)
        self.main_layout.setContentsMargins(40, 40, 40, 40)

        self.load_config()

        note_label = QLabel("Note: settings are automatically saved when closed.")
        note_label.setObjectName("note_label")
        note_label.setStyleSheet(style + "\nQLabel#note_label {font-size: 11px; color: #8db7f1;}")

        self.main_layout.addWidget(note_label)
        self.main_layout.addSpacing(5)

        self._add_numeric_setting(
            title="SpotDL threads",
            info=("Controls how many songs will be downloaded simultaneously in a certain task.\n" + 
                  "WARNING: if you use too many threads your IP might get blocked temporally."),
            value_range=(1, multiprocessing.cpu_count()),
            receiver=
                lambda value: (
                    self._set_config("spotdl_threads", value),
                    self.cameldl.set_spotdl_threads(value)
                ),
            default=self.settings["spotdl_threads"]
        )

        self._add_numeric_setting(
            title="Max download tasks",
            info="Controls how many download tasks can be active at the same time.",
            value_range=(1, 99),
            receiver=
                lambda value: (
                    self._set_config("max_download_tasks", value),
                    self.cameldl.set_max_download_tasks(value)
                ),
            default=self.settings["max_download_tasks"]
        )

        self._add_numeric_setting(
            title="Number of search results",
            info="Controls how many songs or albums will the search return.",
            value_range=(1, 99),
            receiver=lambda value: self._set_config("search_results_limit", value),
            default=self.settings["search_results_limit"]
        )

        self._add_file_path_setting(
            title="Default download path",
            info="The folder that will show up by default when you are about to download a song.",
            placeholder="Enter default download path",
            receiver=self._exec_select_default_path,
            default=self.settings["default_path"] 
        )

        self._add_checkbox_setting(
            title="Make album subfolder",
            info="Controls if a folder with the album's name should be created inside the download path.",
            receiver=lambda val: cameldl.set_album_subfolder(val),
            default=self.settings["album_subfolder"]     
        )
        self._add_browser_setting(
            title="Browser",
            info="The browser you use. This is for retrieving your cookies and thus authenticating you as a human.",
            receiver=(
                lambda browser:
                    (self._set_config("browser", browser),
                     self.cameldl.set_browser(browser))
            ),
            default=self.settings["browser"]
        )

        self._add_file_path_setting(
            title="Cookies file location",
            info="Used to reduce rate limitations and make downloads more likely to be successful.",
            placeholder="Enter cookies file location",
            receiver=self._exec_select_cookies,
            default=self.settings["cookies_file"] 
        )


        self.setLayout(self.main_layout)

    
    def _add_file_path_setting(self, title : str, info : str, placeholder : str, receiver, default="") -> None:
        self._add_setting_text(
            title=title, 
            info=info
        )

        path_layout = QHBoxLayout()

        path_line_edit = QLineEdit()
        path_line_edit.setStyleSheet(self.style_sheet + "QLineEdit { font-size: 12px; border-radius: 11px; }")
        path_line_edit.setFixedHeight(23)
        path_line_edit.setPlaceholderText(placeholder)
        path_line_edit.setText(default)

        path_button = QToolButton()
        path_button.setIcon(QPixmap(":/project/res/images/folder_icon.png"))
        path_button.setStyleSheet(self.style_sheet + "QToolButton, QToolButton:hover, QToolButton:pressed { border-radius: 7px; }")
        path_button.setIconSize(QSize(15, 15))
        path_button.setFixedSize(23, 23)
        path_button.pressed.connect(lambda: receiver(path_line_edit, path_button))

        path_layout.addWidget(path_line_edit)
        path_layout.addWidget(path_button)

        self.main_layout.addLayout(path_layout)
        self.main_layout.addStretch()


    def _add_checkbox_setting(self, title : str, info : str, receiver, default=True) -> None:
        self._add_setting_text(
            title=title, 
            info=info
        )

        checkbox = QPushButton()
        checkbox.setProperty("class", "checkeable-button")
        checkbox.setCheckable(True)
        checkbox.setChecked(default)

        # I had to put behaviour both in toggled and pressed to make sure the button behaves correctly
        # even when you click it right in the border.
        checkbox.toggled.connect(
            lambda: (
                checkbox.blockSignals(True),
                checkbox.setChecked(not checkbox.isChecked()),
                checkbox.blockSignals(False),
            )
        )
        checkbox.pressed.connect(
            lambda: (           
                checkbox.blockSignals(True),
                checkbox.setChecked(not checkbox.isChecked()),
                checkbox.blockSignals(False),
                receiver(checkbox.isChecked())
            )
        )
        
        checkbox.setFixedSize(15, 15)
        checkbox.setContentsMargins(0, 0, 0, 0)
        checkbox.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        self.main_layout.addWidget(checkbox)
        self.main_layout.addStretch()


    def _add_browser_setting(self, title : str, info : str, receiver, default="") -> None:
        self._add_setting_text(
            title=title, 
            info=info
        )

        combo_box = BrowsersComboBox(self.style_sheet)
        combo_box.browser_selected.connect(receiver)
        combo_box.set_browser(default)
        self.main_layout.addWidget(combo_box)
        self.main_layout.addStretch()



    def _exec_select_default_path(self, line_edit : QLineEdit, button : QToolButton) -> None:
        file_dialog = QFileDialog(self)
        file_dialog.setStyleSheet(self.style_sheet)
        file_dialog.setFileMode(QFileDialog.Directory) # type: ignore
        file_dialog.setOption(QFileDialog.ShowDirsOnly, True) # type: ignore
        file_dialog.setOption(QFileDialog.DontUseNativeDialog, False) # type: ignore
        
        if file_dialog.exec() == QFileDialog.Accepted: # type: ignore
            selected_path = file_dialog.selectedFiles()[0]
            line_edit.setText(selected_path)
            self._set_config("default_path", selected_path)

        button.setDown(False)
        button.clearFocus()
        button.update()
    

    def _exec_select_cookies(self, line_edit : QLineEdit, button : QToolButton) -> None:
        file_dialog = QFileDialog(self)
        file_dialog.setStyleSheet(self.style_sheet)
        file_dialog.setOption(QFileDialog.DontUseNativeDialog, False) # type: ignore
        
        if file_dialog.exec() == QFileDialog.Accepted: # type: ignore
            selected_path = file_dialog.selectedFiles()[0]
            line_edit.setText(selected_path)
            self._set_config("cookies_file", selected_path)

        button.setDown(False)
        button.clearFocus()
        button.update()
         
    def _set_config(self, config_name : str, val) -> None:
        self.settings[config_name] = val


    def _resource_path(self, name : str) -> Path:
        base = Path(getattr(sys, "_MEIPASS", Path(__file__)).resolve().parents[2])

        return base / name


    def _config_dir(self) -> Path:
        if sys.platform == "win32":
            base = Path(os.getenv("APPDATA", Path.home() / "AppData" / "Roaming"))
        else:
            base = Path.home() / ".config"
        
        return base / "ADOGames" / "CamelDL"
    

    def _add_numeric_setting(self, title : str, info : str, value_range : tuple, receiver, default=1) -> None:
        self._add_setting_text(title, info)

        setting_spinbox = QSpinBox()
        setting_spinbox.setValue(default)
        setting_spinbox.setRange(value_range[0], value_range[1])
        setting_spinbox.setStyleSheet(self.style_sheet)
        setting_spinbox.setFixedWidth(80)
        setting_spinbox.setFixedHeight(24)
        setting_spinbox.setAlignment(Qt.AlignmentFlag.AlignCenter)

        setting_spinbox.valueChanged.connect(
            lambda value: self._on_value_changed(value, value_range, receiver, setting_spinbox)
        )

        self.main_layout.addWidget(setting_spinbox)
        self.main_layout.addStretch()

    
    def _add_setting_text(self, title : str, info : str) -> None:
        setting_label = QLabel(title)
        setting_label.setProperty("class", "title-2")
        setting_label.setStyleSheet(self.style_sheet)

        setting_info = QLabel(info)
        setting_info.setProperty("class", "secondary-label-2")
        setting_info.setStyleSheet(self.style_sheet)

        text_layout = QVBoxLayout()
        text_layout.setSpacing(1)
        text_layout.addWidget(setting_label)
        text_layout.addWidget(setting_info)

        self.main_layout.addLayout(text_layout)
        self.main_layout.addSpacing(5)


    def _on_value_changed(self, value : int, value_range : tuple, receiver, setting_spinbox : QSpinBox):
        receiver(value)

        if value <= value_range[0]:
            custom_style = self.style_sheet + """
            QSpinBox::down-button {
                border: 1px solid #6f6f6f;
                background: #393b3d;
                image: url(:/project/res/images/down_arrow_disabled.png);
            }
            QSpinBox::down-button:hover {
                border: 1px solid #6f6f6f;
                background: #393b3d;
            } """
        elif value >= value_range[1]:
            custom_style = self.style_sheet + """
            QSpinBox::up-button {
                border: 1px solid #6f6f6f;
                background: #393b3d;
                image: url(:/project/res/images/up_arrow_disabled.png);
            }
            QSpinBox::up-button:hover {
                border: 1px solid #6f6f6f;
                background: #393b3d;
            }
            """
        else:
            custom_style = self.style_sheet

        setting_spinbox.setStyleSheet(custom_style)
    
    
    def load_config(self) -> None:
        if self.CONFIG_PATH.exists():
            try:
                with self.CONFIG_PATH.open("r", encoding="utf-8") as f:
                    self.settings = json.load(f)
            
            except (json.JSONDecodeError, OSError) as e:
                pass
        
        else:
            with self.DEFAULT_CONFIG_PATH.open("r", encoding="utf-8") as f:
                self.settings = json.load(f)
                if self.settings["default_path"] == "":
                    self.settings["default_path"] = platformdirs.user_music_dir()
    

    def save_config(self) -> None:
        self.CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)

        with self.CONFIG_PATH.open("w", encoding="utf-8") as f:
            json.dump(self.settings, f, indent=4, ensure_ascii=False)
            
    
    def closeEvent(self, event: QCloseEvent) -> None:
        self.save_config()
    
