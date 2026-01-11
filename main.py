from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt
import sys
from ui.miku_main_window import MikuMainWindow

def main():
    # 创建应用
    app = QApplication(sys.argv)
    
    # 创建并显示Miku赛博朋克主窗口
    window = MikuMainWindow()
    window.show()
    
    sys.exit(app.exec())

if __name__ == "__main__":
    main()