from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt
import sys
import os

from ui.miku_main_window import MikuMainWindow


def _attach_debug_console():
    """在 Windows 打包后的 exe 中分配一个控制台并重定向 stdout/stderr，便于调试。"""
    if os.name != 'nt':
        return
    try:
        import ctypes
        kernel32 = ctypes.windll.kernel32
        # 如果当前没有控制台窗口，则分配一个
        if kernel32.GetConsoleWindow() == 0:
            kernel32.AllocConsole()
        # 设置标题并重定向标准流
        try:
            kernel32.SetConsoleTitleW('TATool Debug Console')
        except Exception:
            pass
        # 以 utf-8 写模式重定向
        sys.stdout = open('CONOUT$', 'w', encoding='utf-8', buffering=1)
        sys.stderr = open('CONOUT$', 'w', encoding='utf-8', buffering=1)
    except Exception:
        # 如果控制台无法分配，静默失败
        pass


def main():
    # 当为打包后可执行文件时，尝试附加控制台用于调试
    if getattr(sys, 'frozen', False) and os.name == 'nt':
        _attach_debug_console()

    # 创建应用
    app = QApplication(sys.argv)

    # 创建并显示主窗口
    window = MikuMainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()