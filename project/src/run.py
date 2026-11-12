from re import ASCII
import sys
from urllib import parse
from PySide6.QtCore import QLoggingCategory

from cameldl.tools import *
from ui.CamelDL_UI import *
from PySide6 import QtGui

import argparse


try:
    from ctypes import windll  # Only exists on Windows. # type: ignore
    myappid = 'adogames.cameldl.v2.0'
    windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)
except ImportError:
    pass

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--debug", help="Enables debug prints", action="store_true")
    args = parser.parse_args()

    if args.debug:
        logger.debug = True
    
    QLoggingCategory.setFilterRules("qt.qpa.wayland.textinput.warning=false")

    app = QApplication(sys.argv)
    app.setWindowIcon(QtGui.QIcon(":/project/res/images/cameldl_icon.ico"))

    window = CamelDL_App()
    window.show()

    sys.exit(app.exec())