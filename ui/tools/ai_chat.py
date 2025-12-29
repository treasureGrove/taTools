# -*- coding: utf-8 -*-
"""
AI对话工具 - 支持多个免费AI平台
"""
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTextEdit, 
                                QLineEdit, QPushButton, QLabel, QFrame, 
                                QComboBox, QMessageBox, QScrollArea, QDialog,
                                QFormLayout, QDialogButtonBox)
from PySide6.QtCore import Qt, Signal, QThread
from PySide6.QtGui import QTextCursor
from utils.ai_config import ai_config
import time

class AIWorker(QThread):
    """AI对话工作线程"""
    response_chunk = Signal(str)  # 流式响应片段
    finished = Signal()
    error = Signal(str)
    
    def __init__(self, provider, api_key, model, messages):
        super().__init__()
        self.provider = provider
        self.api_key = api_key
        self.model = model
        self.messages = messages
    
    def run(self):
        try:
            if self.provider == "glm":
                self._call_glm()
            elif self.provider in ["openai", "siliconflow", "deepseek", "groq"]:
                self._call_openai_compatible()
            else:
                self.error.emit(f"不支持的提供商: {self.provider}")
        except Exception as e:
            self.error.emit(f"调用失败: {str(e)}")
    
    def _call_glm(self):
        """调用智谱GLM API"""
        try:
            from zhipuai import ZhipuAI
            
            client = ZhipuAI(api_key=self.api_key)
            
            # 流式调用
            response = client.chat.completions.create(
                model=self.model,
                messages=self.messages,
                stream=True,
            )
            
            for chunk in response:
                if chunk.choices:
                    content = chunk.choices[0].delta.content
                    if content:
                        self.response_chunk.emit(content)
            
            self.finished.emit()
            
        except ImportError:
            self.error.emit("请安装智谱AI库: pip install zhipuai")
        except Exception as e:
            self.error.emit(f"GLM调用失败: {str(e)}\n\n请检查:\n1. API Key是否正确\n2. 网络连接\n3. 账户余额")
    
    def _call_openai_compatible(self):
        """调用OpenAI兼容API（支持SiliconFlow、DeepSeek、Groq等）"""
        try:
            import openai
            
            # 获取base_url
            base_url = ai_config.config.get(self.provider, {}).get("base_url")
            if not base_url and self.provider == "openai":
                base_url = "https://api.openai.com/v1"
            
            client = openai.OpenAI(
                api_key=self.api_key,
                base_url=base_url
            )
            
            response = client.chat.completions.create(
                model=self.model,
                messages=self.messages,
                stream=True,
            )
            
            for chunk in response:
                if chunk.choices and chunk.choices[0].delta:
                    content = chunk.choices[0].delta.content
                    if content:
                        self.response_chunk.emit(content)
            
            self.finished.emit()
            
        except ImportError:
            self.error.emit("请安装OpenAI库: pip install openai")
        except Exception as e:
            provider_name = {
                "siliconflow": "硅基流动",
                "deepseek": "DeepSeek",
                "groq": "Groq",
                "openai": "OpenAI"
            }.get(self.provider, self.provider)
            self.error.emit(f"{provider_name}调用失败: {str(e)}\n\n请检查:\n1. API Key是否正确\n2. 网络连接\n3. 模型名称是否正确")


class AIChatTool(QWidget):
    """AI对话工具"""
    
    def __init__(self):
        super().__init__()
        self.messages = []
        self.worker = None
        self.current_assistant_message = ""
        self.setup_ui()
        self.load_config()
    
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # 标题栏
        header = QFrame()
        header.setObjectName("settingsFrame")
        header_layout = QHBoxLayout(header)
        
        title = QLabel("AI对话助手")
        title.setObjectName("toolTitle")
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        # AI提供商选择
        provider_label = QLabel("AI提供商:")
        provider_label.setObjectName("settingLabel")
        header_layout.addWidget(provider_label)
        
        self.provider_combo = QComboBox()
        self.provider_combo.setObjectName("formatCombo")
        self.provider_combo.addItems([
            "硅基流动 (完全免费/推荐)",
            "DeepSeek (免费额度)",
            "Groq (免费/快速)",
            "智谱GLM (付费)",
            "OpenAI (付费)"
        ])
        self.provider_combo.currentIndexChanged.connect(self.on_provider_changed)
        header_layout.addWidget(self.provider_combo)
        
        # 模型选择
        model_label = QLabel("模型:")
        model_label.setObjectName("settingLabel")
        header_layout.addWidget(model_label)
        
        self.model_combo = QComboBox()
        self.model_combo.setObjectName("formatCombo")
        self.model_combo.setMinimumWidth(150)
        header_layout.addWidget(self.model_combo)
        
        # 配置按钮
        config_btn = QPushButton("配置API")
        config_btn.setObjectName("resetButton")
        config_btn.setMinimumHeight(38)
        config_btn.setMaximumHeight(42)
        config_btn.clicked.connect(self.open_config)
        header_layout.addWidget(config_btn)
        
        layout.addWidget(header)
        
        # 聊天显示区域
        self.chat_display = QTextEdit()
        self.chat_display.setObjectName("chatDisplay")
        self.chat_display.setReadOnly(True)
        self.chat_display.setMinimumHeight(300)
        layout.addWidget(self.chat_display, 3)  # 拉伸因子3
        
        # 输入区域
        input_frame = QFrame()
        input_frame.setObjectName("settingsFrame")
        input_layout = QVBoxLayout(input_frame)
        
        # 输入框
        self.input_text = QTextEdit()
        self.input_text.setObjectName("userInput")
        self.input_text.setPlaceholderText("在此输入您的问题...")
        self.input_text.setMinimumHeight(80)
        self.input_text.setMaximumHeight(120)
        input_layout.addWidget(self.input_text)
        
        # 按钮栏
        btn_layout = QHBoxLayout()
        
        self.send_btn = QPushButton("发送")
        self.send_btn.setObjectName("convertButton")
        self.send_btn.setMinimumHeight(40)
        self.send_btn.setMaximumHeight(48)
        self.send_btn.clicked.connect(self.send_message)
        self.send_btn.setShortcut("Ctrl+Return")
        btn_layout.addWidget(self.send_btn)
        
        clear_btn = QPushButton("清空对话")
        clear_btn.setObjectName("resetButton")
        clear_btn.setMinimumHeight(40)
        clear_btn.setMaximumHeight(48)
        clear_btn.clicked.connect(self.clear_chat)
        btn_layout.addWidget(clear_btn)
        
        input_layout.addLayout(btn_layout)
        layout.addWidget(input_frame)
        
        # 状态栏
        self.status_label = QLabel("提示: 按 Ctrl+Enter 发送消息")
        self.status_label.setObjectName("statusLabel")
        layout.addWidget(self.status_label)
    
    def load_config(self):
        """加载配置"""
        provider = ai_config.get_current_provider()
        provider_map = {
            "siliconflow": 0,
            "deepseek": 1,
            "groq": 2,
            "glm": 3,
            "openai": 4
        }
        self.provider_combo.setCurrentIndex(provider_map.get(provider, 0))
        self.update_model_list()
    
    def on_provider_changed(self, index):
        """提供商切换"""
        provider_map = {
            0: "siliconflow",
            1: "deepseek",
            2: "groq",
            3: "glm",
            4: "openai"
        }
        provider = provider_map.get(index, "siliconflow")
        ai_config.set_current_provider(provider)
        self.update_model_list()
    
    def update_model_list(self):
        """更新模型列表"""
        self.model_combo.clear()
        provider_map = {
            0: "siliconflow",
            1: "deepseek",
            2: "groq",
            3: "glm",
            4: "openai"
        }
        provider = provider_map.get(self.provider_combo.currentIndex(), "siliconflow")
        
        model_options = {
            "siliconflow": [
                "Qwen/Qwen2.5-7B-Instruct (快速)",
                "Qwen/Qwen2.5-72B-Instruct (强大)",
                "deepseek-ai/DeepSeek-V2.5 (智能)",
                "meta-llama/Llama-3.1-70B-Instruct (通用)"
            ],
            "deepseek": [
                "deepseek-chat (通用对话)",
                "deepseek-coder (代码专用)"
            ],
            "groq": [
                "llama-3.1-70b-versatile (通用)",
                "llama-3.1-8b-instant (极速)",
                "mixtral-8x7b-32768 (长文本)"
            ],
            "glm": [
                "glm-4-flash (快速)",
                "glm-4-plus (强大)",
                "glm-4-air (平衡)",
                "glm-4 (标准)"
            ],
            "openai": [
                "gpt-3.5-turbo",
                "gpt-4",
                "gpt-4-turbo"
            ]
        }
        
        models = model_options.get(provider, [])
        self.model_combo.addItems(models)
        
        # 设置当前模型
        current_model = ai_config.get_model(provider)
        for i, model in enumerate(models):
            if current_model in model:
                self.model_combo.setCurrentIndex(i)
                break
    
    def open_config(self):
        """打开配置对话框"""
        dialog = QDialog(self)
        dialog.setWindowTitle("配置AI API")
        dialog.setObjectName("configDialog")
        dialog.setMinimumWidth(500)
        
        layout = QVBoxLayout(dialog)
        
        form = QFormLayout()
        
        provider_map = {
            0: "siliconflow",
            1: "deepseek",
            2: "groq",
            3: "glm",
            4: "openai"
        }
        provider = provider_map.get(self.provider_combo.currentIndex(), "siliconflow")
        
        # API Key输入
        api_key_input = QLineEdit()
        api_key_input.setEchoMode(QLineEdit.Password)
        api_key_input.setText(ai_config.get_api_key(provider))
        api_key_input.setObjectName("configInput")
        form.addRow("API Key:", api_key_input)
        
        # 提示信息
        hint_texts = {
            "siliconflow": (
                "硅基流动 - 完全免费(推荐):\n"
                "1. 访问 https://siliconflow.cn/\n"
                "2. 注册并登录(支持微信/GitHub)\n"
                "3. 控制台 -> API密钥 -> 创建新令牌\n"
                "4. 完全免费,支持多个开源模型!"
            ),
            "deepseek": (
                "DeepSeek - 免费额度:\n"
                "1. 访问 https://platform.deepseek.com/\n"
                "2. 注册并登录账号\n"
                "3. 获取API Key\n"
                "4. 新用户有免费额度"
            ),
            "groq": (
                "Groq - 免费且极速:\n"
                "1. 访问 https://console.groq.com/\n"
                "2. 注册账号(需要邮箱)\n"
                "3. 创建API Key\n"
                "4. 免费使用,速度超快!"
            ),
            "glm": (
                "智谱GLM - 需付费:\n"
                "1. 访问 https://open.bigmodel.cn/\n"
                "2. 注册并登录账号\n"
                "3. 在控制台创建API Key\n"
                "4. 需要充值使用"
            ),
            "openai": (
                "OpenAI - 需付费:\n"
                "1. 访问 https://platform.openai.com/\n"
                "2. 注册并登录账号\n"
                "3. 在API Keys页面创建密钥\n"
                "4. 需要绑定付费方式"
            )
        }
        hint = QLabel(hint_texts.get(provider, ""))
        hint.setObjectName("hintLabel")
        hint.setWordWrap(True)
        hint.setStyleSheet("color: #00d9d9; padding: 10px; background: rgba(0,217,217,0.1); border-radius: 8px;")
        
        layout.addLayout(form)
        layout.addWidget(hint)
        
        # 按钮
        buttons = QDialogButtonBox(
            QDialogButtonBox.Save | QDialogButtonBox.Cancel
        )
        buttons.setObjectName("dialogButtons")
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)
        
        if dialog.exec() == QDialog.Accepted:
            api_key = api_key_input.text().strip()
            if api_key:
                ai_config.set_api_key(provider, api_key)
                self.status_label.setText(f"{provider.upper()} API Key 已保存")
            else:
                QMessageBox.warning(self, "警告", "API Key不能为空")
    
    def send_message(self):
        """发送消息"""
        user_text = self.input_text.toPlainText().strip()
        if not user_text:
            return
        
        # 检查API Key
        provider_map = {
            0: "siliconflow",
            1: "deepseek",
            2: "groq",
            3: "glm",
            4: "openai"
        }
        provider = provider_map.get(self.provider_combo.currentIndex(), "siliconflow")
        api_key = ai_config.get_api_key(provider)
        
        if not api_key:
            QMessageBox.warning(
                self,
                "未配置API Key",
                f"请先配置 {provider.upper()} 的 API Key\n\n点击 '配置API' 按钮进行配置"
            )
            return
        
        # 禁用发送按钮
        self.send_btn.setEnabled(False)
        self.status_label.setText("正在思考...")
        
        # 显示用户消息
        self.append_message("user", user_text)
        self.input_text.clear()
        
        # 添加到消息历史
        self.messages.append({
            "role": "user",
            "content": user_text
        })
        
        # 获取模型
        model_text = self.model_combo.currentText()
        model = model_text.split()[0]  # 提取模型名称
        
        # 创建工作线程
        self.current_assistant_message = ""
        self.worker = AIWorker(provider, api_key, model, self.messages)
        self.worker.response_chunk.connect(self.on_response_chunk)
        self.worker.finished.connect(self.on_response_finished)
        self.worker.error.connect(self.on_error)
        self.worker.start()
    
    def on_response_chunk(self, chunk):
        """接收流式响应"""
        self.current_assistant_message += chunk
        
        # 更新显示（只更新当前助手消息）
        if not hasattr(self, '_assistant_message_started'):
            self.append_message_start("assistant")
            self._assistant_message_started = True
        
        self.update_last_message(self.current_assistant_message)
    
    def on_response_finished(self):
        """响应完成"""
        # 添加到消息历史
        self.messages.append({
            "role": "assistant",
            "content": self.current_assistant_message
        })
        
        # 重置状态
        self.send_btn.setEnabled(True)
        self.status_label.setText("回复完成")
        if hasattr(self, '_assistant_message_started'):
            delattr(self, '_assistant_message_started')
        self.current_assistant_message = ""
    
    def on_error(self, error_msg):
        """处理错误"""
        self.append_message("error", error_msg)
        self.send_btn.setEnabled(True)
        self.status_label.setText("发生错误")
        
        if hasattr(self, '_assistant_message_started'):
            delattr(self, '_assistant_message_started')
    
    def append_message(self, role, content):
        """添加消息到显示区域"""
        cursor = self.chat_display.textCursor()
        cursor.movePosition(QTextCursor.End)
        
        if role == "user":
            html = f"""
            <div style="background: rgba(0,217,217,0.2); padding: 12px; border-radius: 8px; margin: 8px 0; border-left: 3px solid #00d9d9;">
                <b style="color: #00ffff;">你:</b><br/>
                <span style="color: #e0e0e0;">{content.replace('\n', '<br/>')}</span>
            </div>
            """
        elif role == "assistant":
            html = f"""
            <div style="background: rgba(100,100,150,0.2); padding: 12px; border-radius: 8px; margin: 8px 0; border-left: 3px solid #8888ff;">
                <b style="color: #aaaaff;">AI:</b><br/>
                <span style="color: #e0e0e0;">{content.replace('\n', '<br/>')}</span>
            </div>
            """
        else:  # error
            html = f"""
            <div style="background: rgba(255,100,100,0.2); padding: 12px; border-radius: 8px; margin: 8px 0; border-left: 3px solid #ff4444;">
                <b style="color: #ff8888;">错误:</b><br/>
                <span style="color: #ffaaaa;">{content.replace('\n', '<br/>')}</span>
            </div>
            """
        
        cursor.insertHtml(html)
        self.chat_display.setTextCursor(cursor)
        self.chat_display.ensureCursorVisible()
    
    def append_message_start(self, role):
        """开始一条新的流式消息"""
        cursor = self.chat_display.textCursor()
        cursor.movePosition(QTextCursor.End)
        
        html = f"""
        <div id="streaming" style="background: rgba(100,100,150,0.2); padding: 12px; border-radius: 8px; margin: 8px 0; border-left: 3px solid #8888ff;">
            <b style="color: #aaaaff;">AI:</b><br/>
            <span id="stream-content" style="color: #e0e0e0;"></span>
        </div>
        """
        
        cursor.insertHtml(html)
        self.chat_display.setTextCursor(cursor)
        self.chat_display.ensureCursorVisible()
    
    def update_last_message(self, content):
        """更新最后一条消息（用于流式输出）"""
        # 简化方法：直接在末尾追加
        cursor = self.chat_display.textCursor()
        cursor.movePosition(QTextCursor.End)
        cursor.insertHtml(f'<span style="color: #e0e0e0;">{content[-10:]}</span>')
        self.chat_display.ensureCursorVisible()
    
    def clear_chat(self):
        """清空对话"""
        self.chat_display.clear()
        self.messages = []
        self.status_label.setText("对话已清空")
