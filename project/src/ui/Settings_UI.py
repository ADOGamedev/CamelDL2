import json
import multiprocessing
import sys
import shutil

from pathlib import Path

from cameldl.CamelDL import *
from cameldl.Settings import *

from PySide6.QtCore import *
from PySide6.QtGui import *
from PySide6.QtWidgets import *

import ui.res_rc
from ui.Browsers_UI import *



class SettingsWidget(QWidget):
    max_download_tasks_changed = Signal(int)
    valid_cookies = True
    cookies_line_edit = None
    cookies_changed = False

    def __init__(self, style="") -> None:
        super().__init__()

        self.style_sheet = style
        self.setStyleSheet(style)

        self.main_layout = QVBoxLayout()
        self.main_layout.setSpacing(5)
        self.main_layout.setContentsMargins(40, 40, 40, 40)

        note_label = QLabel("Note: settings are automatically saved when closed.")
        note_label.setObjectName("note_label")
        note_label.setStyleSheet(style + "\nQLabel#note_label {font-size: 11px; color: #8db7f1;}")

        self.main_layout.addWidget(note_label)
        self.main_layout.addSpacing(5)

        self._add_numeric_setting(
            title="SpotDL threads",
            info=("Controls how many songs will be downloaded simultaneously in a certain task."),
            value_range=(1, multiprocessing.cpu_count()),
            receiver=
                lambda value: (
                    settings.set_config("spotdl_threads", value),
                ),
            default=settings.get_config("spotdl_threads")
        )

        self._add_numeric_setting(
            title="Max download tasks",
            info="Controls how many download tasks can be active at the same time.",
            value_range=(1, 99),
            receiver=
                lambda value: (
                    self.max_download_tasks_changed.emit(value),
                    settings.set_config("max_download_tasks", value),
                ),
            default=settings.get_config("max_download_tasks")
        )

        self._add_numeric_setting(
            title="Number of search results",
            info="Controls how many songs or albums will the search return.",
            value_range=(1, 99),
            receiver=lambda value: settings.set_config("search_results_limit", value),
            default=settings.get_config("search_results_limit")
        )

        self._add_file_path_setting(
            title="Default download path",
            info="The folder that will show up by default when you are about to download a song.",
            placeholder="Enter default download path",
            receiver=self._exec_select_default_path,
            default=settings.get_config("default_path")
        )

        self.main_layout.addSpacing(13)

        self._add_checkbox_setting(
            title="Make album subfolder",
            info="Controls if a folder with the album's name should be created inside the download path.",
            receiver=lambda val: settings.set_config("album_subfolder", val),
            default=settings.get_config("album_subfolder")
        )
        self._add_browser_setting(
            title="Browser",
            info="The browser you use. This is for retrieving your cookies and thus authenticating you as a human.",
            receiver=(
                lambda browser: settings.set_config("browser", browser)
            ),
            default=settings.get_config("browser")
        )

        self._add_file_path_setting(
            title="Cookies file location",
            info="Set the cookie file manually.",
            placeholder="Enter cookies file location",
            receiver=self._on_select_cookies,
            default="",
            cookies=True
        )

        h_layout = QHBoxLayout()
        h_layout.setSpacing(20)

        self.cookies_info_label = QLabel()
        self._update_cookies_info_label()

        self.cookies_update_timer = QTimer()
        self.cookies_update_timer.setInterval(1000)
        self.cookies_update_timer.timeout.connect(self._update_cookies_info_label)
        self.cookies_update_timer.start()
        
        clear_cookies_button = QPushButton("Clear cookies file")
        clear_cookies_button.setMinimumHeight(18)
        clear_cookies_button.setMaximumWidth(200)
        clear_cookies_button.setStyleSheet("""
            QPushButton {font: 12px "Momo Trust Display"; border-radius: 9px; padding: 2px}
            QPushButton:pressed {border-radius: 8px;}
            """)
        clear_cookies_button.pressed.connect(self._on_clear_cookies_button_pressed)
        
        h_layout.addWidget(clear_cookies_button)
        h_layout.addWidget(self.cookies_info_label)

        self.main_layout.addLayout(h_layout)

        scroll_widget = QWidget()
        scroll_widget.setProperty("class", "scroll-widget")
        scroll_widget.setLayout(self.main_layout)

        scroll_area = QScrollArea()
        scroll_area.setWidget(scroll_widget)

        dummy_layout = QVBoxLayout()
        dummy_layout.setContentsMargins(0, 0, 0, 0)
        dummy_layout.addWidget(scroll_area)
        
        self.setLayout(dummy_layout)


    def _update_cookies_info_label(self) -> None:
        cookies_path = Path(settings.COOKIES_FILE)
        if cookies_path and cookies_path.is_file():
            text = "Cookies file configured."
            color = "#99ff99"
        else:
            text = "Cookies file not configured."
            color = "#ff9999"

        self.cookies_info_label.setText(text)
        self.cookies_info_label.setStyleSheet(self.style_sheet + "QLabel {font-size: 12px; color:" + color + ";}")

    
    def _add_file_path_setting(self, title : str, info : str, placeholder : str, receiver, default="", cookies=False) -> None:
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
        path_line_edit.editingFinished.connect(lambda: receiver(path_line_edit, None))

        path_layout.addWidget(path_line_edit)
        path_layout.addWidget(path_button)

        self.main_layout.addLayout(path_layout)

        if cookies:
            self.cookies_line_edit = path_line_edit
            path_line_edit.textChanged.connect(
                lambda: setattr(self, "cookies_changed", True)
            )


    def _add_checkbox_setting(self, title : str, info : str, receiver, default=True) -> None:
        self._add_setting_text(
            title=title, 
            info=info
        )

        checkbox = QPushButton()
        checkbox.setProperty("class", "checkeable-button")
        checkbox.setCheckable(True)
        checkbox.setChecked(default)

        # I had to connect both signals (toggled and pressed) to make sure the 
        # button behaves correctly even when you click it in the border.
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
        self.main_layout.addSpacing(13)


    def _add_browser_setting(self, title : str, info : str, receiver, default="") -> None:
        self._add_setting_text(
            title=title, 
            info=info
        )

        combo_box = BrowsersComboBox(self.style_sheet)
        combo_box.browser_selected.connect(receiver)
        combo_box.set_browser(default)
        self.main_layout.addWidget(combo_box)
        self.main_layout.addSpacing(13)



    def _exec_select_default_path(self, line_edit : QLineEdit, button : QToolButton) -> None:
        file_dialog = QFileDialog(self)
        file_dialog.setStyleSheet(self.style_sheet)
        file_dialog.setFileMode(QFileDialog.Directory) # type: ignore
        file_dialog.setOption(QFileDialog.ShowDirsOnly, True) # type: ignore
        file_dialog.setOption(QFileDialog.DontUseNativeDialog, False) # type: ignore
        
        if file_dialog.exec() == QFileDialog.Accepted: # type: ignore
            selected_path = file_dialog.selectedFiles()[0]
            line_edit.setText(selected_path)
            settings.set_config("default_path", selected_path)

        button.setDown(False)
        button.clearFocus()
        button.update()
    

    def _on_clear_cookies_button_pressed(self) -> None:
        if self.cookies_line_edit:
            self.cookies_line_edit.setText("")
        
        try:
            os.remove(settings.COOKIES_FILE)
        except:
            pass

        self._popup_info(
            "Cookies cleared", 
            "The cookies file was successfully cleared."
        )

    def _on_select_cookies(self, line_edit : QLineEdit, button : QToolButton | None) -> None:
        if button is not None:
            file_dialog = QFileDialog(self)
            file_dialog.setStyleSheet(self.style_sheet)
            file_dialog.setOption(QFileDialog.DontUseNativeDialog, False) # type: ignore

            if file_dialog.exec() == QFileDialog.Accepted: # type: ignore
                selected_path = file_dialog.selectedFiles()[0]
                line_edit.setText(selected_path)

        cookies_path = line_edit.text().strip()

        if not cookies_path:
            self.valid_cookies = True
        elif os.path.isfile(cookies_path):
            shutil.copyfile(cookies_path, settings.COOKIES_FILE)
            self._popup_info(
                "Cookies copied into a separate file.", 
                "The cookies where copied to a separate file."
            )
            self.valid_cookies = self._validate_cookies()
        else:
            self.valid_cookies = False

        if button:
            button.setDown(False)
            button.clearFocus()
            button.update()
    

    def _validate_cookies(self) -> bool:
        args = [yt_dlp]

        if os.path.exists(settings.COOKIES_FILE):
            args += ["--cookies", str(settings.COOKIES_FILE)]

        process = run_tool(args)
        if process is None or process.stdout is None:
            return True

        valid = True
        for line in iter(process.stdout.readline, ""):
            if line:
                if "ERROR" in line or "WARNING" in line:
                    valid = False
        
        return valid

    def _popup_cookies_error(self) -> bool:
        dlg = QMessageBox(self)
        dlg.setWindowTitle("Invalid cookies!")
        dlg.setText("The cookies file you entered does not exist or it's invalid. Discard cookie file?")
        dlg.setStandardButtons(QMessageBox.StandardButton.Cancel | QMessageBox.StandardButton.Discard)
        dlg.setIcon(QMessageBox.Icon.Critical)

        button = dlg.exec()

        return button == QMessageBox.StandardButton.Cancel

    def _popup_info(self, title="", text="") -> bool:
        dlg = QMessageBox(self)
        dlg.setWindowTitle(title)
        dlg.setText(text)
        dlg.setIcon(QMessageBox.Icon.Information)

        button = dlg.exec()

        return button == QMessageBox.StandardButton.Ok

    def _resource_path(self, name : str) -> Path:
        base = Path(getattr(sys, "_MEIPASS", Path(__file__)).resolve().parents[2])

        return base / name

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
        self.main_layout.addSpacing(13)

    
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
    
    
    def closeEvent(self, event: QCloseEvent) -> None:
        if self.cookies_changed and self.cookies_line_edit:
            self.valid_cookies = not self.cookies_line_edit.text() or self._validate_cookies()
            self.cookies_changed = False

        if not self.valid_cookies:
            ignore_event = self._popup_cookies_error()
            if ignore_event:
                event.ignore()
                return

            self._on_clear_cookies_button_pressed()

            if self.cookies_line_edit:
                self.cookies_line_edit.setText("")
                self._on_select_cookies(self.cookies_line_edit, None)

    
        settings.save_config()
        event.accept()
    
