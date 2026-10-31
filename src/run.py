import sys
from PySide6.QtWidgets import QApplication, QMainWindow

from ui.CamelDL_UI import *

import ui.res_rc

if __name__ == "__main__":
    app = QApplication(sys.argv)

    window = CamelDL_App()
    window.show()

    sys.exit(app.exec())