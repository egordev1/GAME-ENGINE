# main.py
import sys
import traceback
from PyQt5.QtWidgets import QApplication, QMessageBox
from ui.window import MainWindow
from engine.engine import Engine

def main():
    app = QApplication(sys.argv)
    
    try:
        engine = Engine()
        window = MainWindow(engine)
        window.show()
        return app.exec_()
        
    except Exception as e:
        error_msg = f"Failed to initialize application:\n{str(e)}"
        print(error_msg)
        traceback.print_exc()
        QMessageBox.critical(None, "Error", error_msg)
        return 1

if __name__ == "__main__":
    sys.exit(main())