from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt
import sys
from ui.main_window import MainWindow

def main():
    # 创建应用
    app = QApplication(sys.argv)
    
    # 创建并显示主窗口
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
