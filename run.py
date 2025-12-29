
from main import CamelDL
from PyQt5.QtWidgets import QApplication
import sys
    
app = QApplication(sys.argv)
    
window = CamelDL()
sys.exit(app.exec())
