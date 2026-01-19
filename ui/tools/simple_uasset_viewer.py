"""
简单的 UAsset 文件查看器 - 使用 FModel 导出的 JSON
"""
import json
from pathlib import Path
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
                               QTextEdit, QFileDialog, QMessageBox, QLabel)
from PySide6.QtCore import Qt

class SimpleUAssetViewer(QWidget):
    """简单的 UAsset 查看器 - 读取 FModel 导出的 JSON"""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("UAsset 查看器 - FModel JSON")
        self.setMinimumSize(900, 700)
        self._init_ui()
        
    def _init_ui(self):
        """初始化界面"""
        layout = QVBoxLayout(self)
        
        # 提示信息
        info_label = QLabel(
            "📖 使用 FModel 导出 JSON 文件后，用此工具查看\n"
            "1. 下载 FModel: https://fmodel.app/download\n"
            "2. 打开 FModel，添加游戏目录\n"
            "3. 右键 .uasset 文件 → Export Raw Data (.json)\n"
            "4. 用此工具打开导出的 JSON 文件"
        )
        info_label.setStyleSheet("""
            QLabel {
                background-color: #2d2d30;
                color: #dcdcdc;
                padding: 15px;
                border-radius: 5px;
                font-size: 12px;
            }
        """)
        layout.addWidget(info_label)
        
        # 按钮区域
        btn_layout = QHBoxLayout()
        
        open_json_btn = QPushButton("📂 打开 JSON 文件")
        open_json_btn.setStyleSheet("""
            QPushButton {
                background-color: #0e639c;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 5px;
                font-size: 13px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #1177bb;
            }
        """)
        open_json_btn.clicked.connect(self._open_json)
        btn_layout.addWidget(open_json_btn)
        
        download_fmodel_btn = QPushButton("🌐 打开 FModel 下载页")
        download_fmodel_btn.setStyleSheet("""
            QPushButton {
                background-color: #0e8a0e;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 5px;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #0fa00f;
            }
        """)
        download_fmodel_btn.clicked.connect(self._open_fmodel_page)
        btn_layout.addWidget(download_fmodel_btn)
        
        btn_layout.addStretch()
        layout.addLayout(btn_layout)
        
        # 显示区域
        self.text_display = QTextEdit()
        self.text_display.setReadOnly(True)
        self.text_display.setStyleSheet("""
            QTextEdit {
                background-color: #1e1e1e;
                color: #d4d4d4;
                font-family: 'Consolas', 'Courier New', monospace;
                font-size: 11px;
                border: 1px solid #3e3e42;
                padding: 10px;
            }
        """)
        layout.addWidget(self.text_display)
        
    def _open_json(self):
        """打开 JSON 文件"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "选择 FModel 导出的 JSON 文件",
            "",
            "JSON Files (*.json);;All Files (*.*)"
        )
        
        if not file_path:
            return
            
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            self._display_json_data(data, file_path)
            
        except Exception as e:
            QMessageBox.critical(self, "错误", f"读取文件失败:\n{e}")
    
    def _display_json_data(self, data, file_path):
        """显示 JSON 数据"""
        output = []
        output.append("=" * 80)
        output.append(f"文件: {Path(file_path).name}")
        output.append("=" * 80)
        output.append("")
        
        # 基本信息
        if isinstance(data, dict):
            output.append("📋 基本信息:")
            for key in ['Name', 'Type', 'Class', 'Super']:
                if key in data:
                    output.append(f"  {key}: {data[key]}")
            output.append("")
            
            # 属性
            if 'Properties' in data:
                props = data['Properties']
                output.append(f"🔧 属性 ({len(props)} 个):")
                output.append("")
                
                for prop in props:
                    if isinstance(prop, dict):
                        prop_name = prop.get('Name', 'Unknown')
                        prop_type = prop.get('Type', 'Unknown')
                        prop_value = prop.get('Value', 'N/A')
                        
                        output.append(f"  [{prop_type}] {prop_name}")
                        output.append(f"    = {prop_value}")
                        output.append("")
            
            # 导出数据
            if 'Exports' in data:
                exports = data['Exports']
                output.append(f"📦 导出 ({len(exports)} 个):")
                for i, export in enumerate(exports[:10]):  # 只显示前10个
                    if isinstance(export, dict):
                        name = export.get('ObjectName', f'Export_{i}')
                        exp_type = export.get('Type', 'Unknown')
                        output.append(f"  [{i}] {name} ({exp_type})")
                if len(exports) > 10:
                    output.append(f"  ... 还有 {len(exports) - 10} 个")
                output.append("")
            
            # 完整 JSON（美化）
            output.append("-" * 80)
            output.append("📄 完整数据 (JSON):")
            output.append("-" * 80)
            output.append(json.dumps(data, indent=2, ensure_ascii=False))
        else:
            output.append(json.dumps(data, indent=2, ensure_ascii=False))
        
        self.text_display.setText('\n'.join(output))
    
    def _open_fmodel_page(self):
        """打开 FModel 下载页"""
        import webbrowser
        webbrowser.open('https://fmodel.app/download')
        QMessageBox.information(
            self,
            "提示",
            "已在浏览器中打开 FModel 下载页\n\n"
            "下载后：\n"
            "1. 双击 FModel.exe 运行\n"
            "2. Directory → Add Undetected Game\n"
            "3. 选择 UE 项目文件夹\n"
            "4. 右键 .uasset → Export Raw Data (.json)\n"
            "5. 回到此工具打开 JSON 文件"
        )
