"""
热更新模块
支持检查更新、下载更新和应用更新
"""
import json
import os
import shutil
import sys
import hashlib
from pathlib import Path
import urllib.request
import urllib.error
from typing import Optional, Dict, Callable
from PySide6.QtCore import QThread, Signal, QObject


class UpdateInfo:
    """更新信息类"""
    def __init__(self, version: str, download_url: str, file_hash: str, 
                 changelog: str = "", force_update: bool = False):
        self.version = version
        self.download_url = download_url
        self.file_hash = file_hash
        self.changelog = changelog
        self.force_update = force_update  # 是否强制更新
    
    @classmethod
    def from_dict(cls, data: dict):
        return cls(
            version=data.get('version', ''),
            download_url=data.get('download_url', ''),
            file_hash=data.get('file_hash', ''),
            changelog=data.get('changelog', ''),
            force_update=data.get('force_update', False)
        )


class UpdateChecker(QThread):
    """更新检查线程"""
    update_available = Signal(UpdateInfo)  # 发现新版本
    no_update = Signal()  # 没有更新
    error_occurred = Signal(str)  # 发生错误
    
    def __init__(self, current_version: str, update_url: str):
        super().__init__()
        self.current_version = current_version
        self.update_url = update_url
    
    def run(self):
        try:
            # 从服务器获取更新信息
            with urllib.request.urlopen(self.update_url, timeout=10) as response:
                data = json.loads(response.read().decode('utf-8'))
            
            update_info = UpdateInfo.from_dict(data)
            
            # 比较版本号
            if self._is_newer_version(update_info.version, self.current_version):
                self.update_available.emit(update_info)
            else:
                self.no_update.emit()
                
        except urllib.error.URLError as e:
            self.error_occurred.emit(f"网络错误: {str(e)}")
        except json.JSONDecodeError as e:
            self.error_occurred.emit(f"解析更新信息失败: {str(e)}")
        except Exception as e:
            self.error_occurred.emit(f"检查更新失败: {str(e)}")
    
    def _is_newer_version(self, new_ver: str, current_ver: str) -> bool:
        """比较版本号"""
        try:
            new_parts = [int(x) for x in new_ver.split('.')]
            current_parts = [int(x) for x in current_ver.split('.')]
            
            # 补齐版本号长度
            max_len = max(len(new_parts), len(current_parts))
            new_parts.extend([0] * (max_len - len(new_parts)))
            current_parts.extend([0] * (max_len - len(current_parts)))
            
            return new_parts > current_parts
        except:
            return False


class UpdateDownloader(QThread):
    """更新下载线程"""
    download_progress = Signal(int, int)  # 已下载, 总大小
    download_finished = Signal(str)  # 下载完成，返回文件路径
    download_failed = Signal(str)  # 下载失败
    
    def __init__(self, update_info: UpdateInfo, save_dir: str):
        super().__init__()
        self.update_info = update_info
        self.save_dir = save_dir
        self._is_cancelled = False
    
    def run(self):
        try:
            os.makedirs(self.save_dir, exist_ok=True)
            
            # 下载文件
            filename = os.path.basename(self.update_info.download_url)
            if not filename:
                filename = "update.zip"
            
            save_path = os.path.join(self.save_dir, filename)
            
            # 下载并显示进度
            def reporthook(block_num, block_size, total_size):
                if self._is_cancelled:
                    raise Exception("下载已取消")
                downloaded = block_num * block_size
                if total_size > 0:
                    self.download_progress.emit(downloaded, total_size)
            
            urllib.request.urlretrieve(
                self.update_info.download_url,
                save_path,
                reporthook=reporthook
            )
            
            # 验证文件hash
            if self.update_info.file_hash:
                if not self._verify_hash(save_path, self.update_info.file_hash):
                    self.download_failed.emit("文件校验失败，可能已损坏")
                    return
            
            self.download_finished.emit(save_path)
            
        except Exception as e:
            if not self._is_cancelled:
                self.download_failed.emit(f"下载失败: {str(e)}")
    
    def cancel(self):
        """取消下载"""
        self._is_cancelled = True
    
    def _verify_hash(self, file_path: str, expected_hash: str) -> bool:
        """验证文件hash"""
        try:
            sha256_hash = hashlib.sha256()
            with open(file_path, "rb") as f:
                for byte_block in iter(lambda: f.read(4096), b""):
                    sha256_hash.update(byte_block)
            return sha256_hash.hexdigest() == expected_hash
        except:
            return False


class HotUpdater:
    """热更新管理器"""
    
    def __init__(self, current_version: str, update_url: str):
        self.current_version = current_version
        self.update_url = update_url
        self.app_dir = self._get_app_dir()
        self.update_dir = os.path.join(self.app_dir, "updates")
        self.backup_dir = os.path.join(self.app_dir, "backup")
    
    def _get_app_dir(self) -> str:
        """获取应用目录"""
        if getattr(sys, 'frozen', False):
            # 打包后的exe
            return os.path.dirname(sys.executable)
        else:
            # 开发环境
            return os.path.dirname(os.path.abspath(__file__))
    
    def check_update(self) -> UpdateChecker:
        """检查更新（返回线程对象）"""
        checker = UpdateChecker(self.current_version, self.update_url)
        return checker
    
    def download_update(self, update_info: UpdateInfo) -> UpdateDownloader:
        """下载更新（返回线程对象）"""
        downloader = UpdateDownloader(update_info, self.update_dir)
        return downloader
    
    def apply_update(self, update_file: str) -> bool:
        """应用更新（解压并替换文件）"""
        try:
            import zipfile
            
            # 创建备份
            self._create_backup()
            
            # 解压更新文件
            with zipfile.ZipFile(update_file, 'r') as zip_ref:
                temp_dir = os.path.join(self.update_dir, "temp")
                os.makedirs(temp_dir, exist_ok=True)
                zip_ref.extractall(temp_dir)
            
            # 替换文件（跳过正在运行的exe）
            exe_name = os.path.basename(sys.executable)
            self._replace_files(temp_dir, self.app_dir, skip_files=[exe_name])
            
            # 清理临时文件
            shutil.rmtree(temp_dir, ignore_errors=True)
            
            return True
            
        except Exception as e:
            print(f"应用更新失败: {e}")
            # 如果失败，尝试恢复备份
            self._restore_backup()
            return False
    
    def _create_backup(self):
        """创建备份"""
        try:
            if os.path.exists(self.backup_dir):
                shutil.rmtree(self.backup_dir)
            
            os.makedirs(self.backup_dir, exist_ok=True)
            
            # 备份关键目录
            for item in ['resources', 'config', 'ui', 'utils']:
                src = os.path.join(self.app_dir, item)
                if os.path.exists(src):
                    dst = os.path.join(self.backup_dir, item)
                    if os.path.isdir(src):
                        shutil.copytree(src, dst)
                    else:
                        shutil.copy2(src, dst)
        except Exception as e:
            print(f"创建备份失败: {e}")
    
    def _restore_backup(self):
        """恢复备份"""
        try:
            if not os.path.exists(self.backup_dir):
                return
            
            for item in os.listdir(self.backup_dir):
                src = os.path.join(self.backup_dir, item)
                dst = os.path.join(self.app_dir, item)
                
                if os.path.exists(dst):
                    if os.path.isdir(dst):
                        shutil.rmtree(dst)
                    else:
                        os.remove(dst)
                
                if os.path.isdir(src):
                    shutil.copytree(src, dst)
                else:
                    shutil.copy2(src, dst)
                    
        except Exception as e:
            print(f"恢复备份失败: {e}")
    
    def _replace_files(self, src_dir: str, dst_dir: str, skip_files: list = None):
        """递归替换文件"""
        skip_files = skip_files or []
        
        for item in os.listdir(src_dir):
            if item in skip_files:
                continue
                
            src_path = os.path.join(src_dir, item)
            dst_path = os.path.join(dst_dir, item)
            
            try:
                if os.path.isdir(src_path):
                    if not os.path.exists(dst_path):
                        os.makedirs(dst_path)
                    self._replace_files(src_path, dst_path, skip_files)
                else:
                    # 如果目标文件正在使用，重命名为.old
                    if os.path.exists(dst_path):
                        try:
                            os.remove(dst_path)
                        except:
                            os.rename(dst_path, dst_path + '.old')
                    
                    shutil.copy2(src_path, dst_path)
            except Exception as e:
                print(f"替换文件失败 {item}: {e}")
    
    def restart_app(self):
        """重启应用"""
        try:
            import subprocess
            
            if getattr(sys, 'frozen', False):
                # 打包后的exe
                subprocess.Popen([sys.executable])
            else:
                # 开发环境
                subprocess.Popen([sys.executable, sys.argv[0]])
            
            # 退出当前进程
            sys.exit(0)
            
        except Exception as e:
            print(f"重启应用失败: {e}")
    
    def get_version_info_path(self) -> str:
        """获取版本信息文件路径"""
        return os.path.join(self.app_dir, "version.json")
    
    def save_version_info(self, version: str):
        """保存版本信息"""
        try:
            version_file = self.get_version_info_path()
            with open(version_file, 'w', encoding='utf-8') as f:
                json.dump({'version': version}, f, indent=2)
        except Exception as e:
            print(f"保存版本信息失败: {e}")
    
    def load_version_info(self) -> str:
        """加载版本信息"""
        try:
            version_file = self.get_version_info_path()
            if os.path.exists(version_file):
                with open(version_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    return data.get('version', self.current_version)
        except:
            pass
        return self.current_version
