from dataclasses import dataclass

from PySide6.QtCore import *
from PySide6.QtGui import *
from PySide6.QtWidgets import *

@dataclass
class Browsers():
    supported_browsers = ["none", "brave", "chrome", "chromium", "edge", "firefox", "opera", "safari", "vivaldi", "whale"]

    none = "none"
    brave = "brave"
    chrome = "chrome"
    chromium = "chromium"
    edge = "edge"
    firefox = "firefox"
    opera = "opera"
    safari = "safari"
    vivaldi = "vivaldi"
    whale = "whale"

    def __getattribute__(self, var_name):
        return self.none



class BrowsersPopup(QFrame):
    browser_selected = Signal(str)

    def __init__(self, parent, style="") -> None:
        super().__init__(parent, Qt.WindowType.Popup | Qt.WindowType.FramelessWindowHint | Qt.WindowType.NoDropShadowWindowHint)

        self.style_sheet = style
        self.setStyleSheet(style)
        self.setMaximumHeight(400)

        self.v_layout = QVBoxLayout()
        self.v_layout.setSpacing(2)
        self.v_layout.setContentsMargins(10, 10, 10, 10)
        self.setLayout(self.v_layout)


    def _add_browser(self, browser : str) -> None:
        icon = None
        try:
            icon = QPixmap(f":/project/res/images/browsers/{browser}.png")
        except:
            icon = QPixmap(":/project/res/images/browsers/none.png")

        button = QPushButton()
        button.setProperty("class", "browser-popup-button")
        button.setIcon(icon)
        button.setText(f" {browser.capitalize()}")
        button.clicked.connect(
            lambda:
                self.browser_selected.emit(browser)
        )

        self.v_layout.addWidget(button)


class BrowsersComboBox(QComboBox):
    browser_selected = Signal(str)

    def __init__(self, style="") -> None:
        super().__init__()

        self.setStyleSheet(style)

        layout = QHBoxLayout(self)
        self.icon_label = QLabel()
        self.icon_label.setPixmap(QPixmap(":/project/res/images/browsers/none.png"))
        self.icon_label.setFixedSize(16, 16)
        self.icon_label.setScaledContents(True)
        self.text = QLabel()
        self.text.setStyleSheet(style)

        layout.setContentsMargins(8, 2, 25, 2) 
        
        layout.addWidget(self.icon_label)
        layout.addWidget(self.text)
        layout.addStretch()

        self.icon_label.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.text.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)

        self.setEditable(True)
        line_edit = self.lineEdit()
        if line_edit is not None:
            line_edit.setReadOnly(True)


        self.custom_popup = BrowsersPopup(self, style)
        self.custom_popup.browser_selected.connect(self._on_browser_selected)

        for browser in Browsers.supported_browsers:
            self.custom_popup._add_browser(browser)

        self.set_browser(Browsers.none)

    def _on_browser_selected(self, browser : str) -> None:
        self.set_browser(browser)
    
    def set_browser(self, browser : str) -> None:
        self.text.setText(browser.capitalize())
        try:
            self.icon_label.setPixmap(QPixmap(f":/project/res/images/browsers/{browser}.png"))
        except:
            self.icon_label.setPixmap(QPixmap(":/project/res/images/browsers/none.png"))

        self.browser_selected.emit(browser)
        self.hidePopup()

    def showPopup(self, /) -> None:
        global_pos = self.mapToGlobal(QPoint(0, self.height()))
        self.custom_popup.move(global_pos)

        self.custom_popup.setFixedWidth(self.width())

        self.custom_popup.show()
        self.custom_popup.setFocus()

    def hidePopup(self):
        self.custom_popup.hide()
        super().hidePopup()
    