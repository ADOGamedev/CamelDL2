import sys
from PySide6.QtWidgets import QApplication, QMainWindow

from ui.CamelDL_UI import *
from PySide6 import QtGui

try:
    from ctypes import windll  # Only exists on Windows. # type: ignore
    myappid = 'adogames.cameldl.v2.0'
    windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)
except ImportError:
    pass

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setWindowIcon(QtGui.QIcon(":/res/images/cameldl_icon.ico"))

    window = CamelDL_App()
    window.show()

    sys.exit(app.exec())