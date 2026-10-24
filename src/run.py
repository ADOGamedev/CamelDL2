import sys
from PySide6.QtWidgets import QApplication, QMainWindow

from CamelDL_UI import CamelDL_UI


class CamelDL_App(QMainWindow):
    def __init__(self) -> None:
        super().__init__()

        self.ui = CamelDL_UI()
        self.ui.setupUi(self)


if __name__ == "__main__":
    app = QApplication(sys.argv)

    window = CamelDL_App()
    window.show()

    sys.exit(app.exec())