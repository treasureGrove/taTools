"""
在主窗口中集成热更新功能的示例代码

将此代码添加到 MikuMainWindow 类中
"""

# 在 MikuMainWindow 类的 __init__ 方法中添加:

def __init__(self):
    super().__init__()
    
    # ... 现有代码 ...
    
    # ===== 热更新配置 =====
    from utils.updater import HotUpdater
    
    self.current_version = "1.0.0"  # 从build_exe.spec获取
    self.update_url = "https://your-server.com/update-lite.json"  # 更新配置URL
    self.updater = HotUpdater(self.current_version, self.update_url)
    
    # 启动3秒后检查更新（避免影响启动速度）
    QTimer.singleShot(3000, self.check_for_updates)


# 添加以下方法到 MikuMainWindow 类:

def check_for_updates(self, show_no_update=False):
    """
    检查更新
    
    Args:
        show_no_update: 是否在没有更新时显示提示
    """
    try:
        checker = self.updater.check_update()
        checker.update_available.connect(self.on_update_available)
        
        if show_no_update:
            checker.no_update.connect(lambda: self.show_message("已是最新版本", f"当前版本: {self.current_version}"))
        
        checker.error_occurred.connect(self.on_update_error)
        checker.start()
    except Exception as e:
        print(f"检查更新失败: {e}")


def on_update_available(self, update_info):
    """发现新版本"""
    from ui.widgets.update_dialog import UpdateDialog
    
    dialog = UpdateDialog(update_info, self)
    dialog.update_confirmed.connect(lambda: self.download_update(update_info, dialog))
    dialog.exec()


def download_update(self, update_info, dialog):
    """下载更新"""
    try:
        self.update_downloader = self.updater.download_update(update_info)
        self.update_downloader.download_progress.connect(dialog.update_progress)
        self.update_downloader.download_finished.connect(
            lambda path: self.on_download_finished(path, dialog)
        )
        self.update_downloader.download_failed.connect(dialog.show_download_error)
        self.update_downloader.start()
    except Exception as e:
        dialog.show_download_error(f"启动下载失败: {str(e)}")


def on_download_finished(self, file_path, dialog):
    """下载完成"""
    from PySide6.QtWidgets import QMessageBox
    
    dialog.show_download_success()
    
    # 应用更新
    if self.updater.apply_update(file_path):
        # 更新成功，询问是否立即重启
        reply = QMessageBox.question(
            self,
            "更新完成",
            "更新已安装完成，需要重启应用才能生效。\n是否立即重启？",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.Yes
        )
        
        if reply == QMessageBox.Yes:
            self.updater.restart_app()
        else:
            dialog.accept()
    else:
        QMessageBox.warning(self, "更新失败", "应用更新失败，已恢复到原版本")
        dialog.accept()


def on_update_error(self, error_msg):
    """检查更新出错"""
    print(f"检查更新失败: {error_msg}")
    # 静默失败，不打扰用户


def show_message(self, title, message):
    """显示消息（可以改为自定义的Miku风格对话框）"""
    from PySide6.QtWidgets import QMessageBox
    QMessageBox.information(self, title, message)


# ===== 可选：在设置页面或菜单中添加手动检查更新按钮 =====

def create_update_check_button(self):
    """创建检查更新按钮（可添加到设置页面）"""
    from PySide6.QtWidgets import QPushButton
    
    update_btn = QPushButton("检查更新")
    update_btn.clicked.connect(lambda: self.check_for_updates(show_no_update=True))
    return update_btn
