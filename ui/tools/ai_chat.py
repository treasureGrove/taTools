# -*- coding: utf-8 -*-
"""
AI对话工具 - 支持多个免费AI平台
"""
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTextBrowser, QTextEdit, 
                                QLineEdit, QPushButton, QLabel, QFrame, 
                                QComboBox, QMessageBox, QScrollArea, QDialog,
                                QFormLayout, QDialogButtonBox, QPlainTextEdit)
from PySide6.QtCore import Qt, Signal, QThread
from PySide6.QtGui import QTextCursor
from .miku_tool_style import MIKU_TOOL_STYLE
import html
try:
    import markdown as md
except Exception:
    md = None
import re

# 兼容直接运行模块或不同的启动路径，优先正常导入，失败时尝试添加项目根到 sys.path
try:
    from utils.ai_config import ai_config
except Exception:
    import sys, os
    # 项目结构为 .../taTools/ui/tools/ai_chat.py，项目根应为上三级
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
    if root not in sys.path:
        sys.path.insert(0, root)
    try:
        from utils.ai_config import ai_config
    except Exception:
        # 作为最后手段，尝试以包名导入
        try:
            from taTools.utils.ai_config import ai_config
        except Exception:
            raise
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
        # 使用列表存储 markdown 消息历史，方便流式更新最后一条
        self.markdown_history = []
        # 并行保存每条消息对应的 QLabel，便于增量更新，减少重绘和滚动跳动
        self._bubble_labels = []
        self.setup_ui()
        self.load_config()
    
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # 应用Miku赛博朋克样式
        self.setStyleSheet(MIKU_TOOL_STYLE)
        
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
        
        # 聊天显示区域（使用滚动区域 + 垂直布局，每条消息为独立气泡）
        from PySide6.QtWidgets import QScrollArea

        self.chat_area = QScrollArea()
        self.chat_area.setObjectName("chatArea")
        self.chat_area.setWidgetResizable(True)
        self.chat_area.setMinimumHeight(300)

        self.chat_container = QWidget()
        self.chat_container.setObjectName("chatContainer")
        self.chat_layout = QVBoxLayout(self.chat_container)
        self.chat_layout.setContentsMargins(8, 8, 8, 8)
        self.chat_layout.setSpacing(8)
        self.chat_layout.addStretch()

        self.chat_area.setWidget(self.chat_container)
        layout.addWidget(self.chat_area, 3)
        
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
        # 确保每次发送前重置流式标记
        if hasattr(self, '_assistant_message_started'):
            try:
                delattr(self, '_assistant_message_started')
            except Exception:
                pass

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
        # 流式结束后，重新渲染最后一条消息以应用 Markdown/highlight（之前流式期间使用的是转义渲染）
        self._render_markdown_history()
    
    def on_error(self, error_msg):
        """处理错误"""
        self.append_message("error", error_msg)
        self.send_btn.setEnabled(True)
        self.status_label.setText("发生错误")
        
        if hasattr(self, '_assistant_message_started'):
            delattr(self, '_assistant_message_started')
    
    def append_message(self, role, content):
        """追加一条完整消息到历史并重新渲染（用于用户发送或最终助手内容）。
        使用列表保存每条消息，避免字符串拼接导致定位困难。"""
        self.markdown_history.append({"role": role, "content": content})
        self._render_markdown_history()
    
    def append_message_start(self, role):
        """在历史中为正在流式生成的消息插入占位项（empty content）。"""
        # 添加占位消息，用于流式更新最后一条
        self.markdown_history.append({"role": role, "content": ""})
        self._render_markdown_history()
    
    def update_last_message(self, content):
        """流式更新最后一条消息的内容并重新渲染整个历史。"""
        if not self.markdown_history:
            return
        self.markdown_history[-1]["content"] = content
        # 仅更新最后一个气泡的文本以减少重绘
        self._render_markdown_history()

    def _render_markdown_history(self):
        """将 `self.markdown_history` 渲染为逐条气泡样式 HTML 并设置到显示区。"""
        # 注意：不要在每次渲染一开始就删除控件，否则会导致增量更新时 QLabel 被释放，
        # 仅在需要重建全部气泡时再清空现有控件（见下方重建分支）。

        # markdown 渲染器：优先使用 python-markdown（若已安装），否则使用简单回退解析
        def render_markdown_to_html(text: str, streaming: bool, role: str) -> str:
            if streaming:
                return html.escape(text).replace('\n', '<br>')

            if md:
                try:
                    out = md.markdown(
                        text,
                        extensions=['fenced_code', 'tables', 'codehilite'],
                        extension_configs={
                            'codehilite': {
                                'guess_lang': False,
                                'use_pygments': True,
                                'noclasses': True
                            }
                        }
                    )
                    # 合并段落，避免多个 <p> 导致视觉上像多个块
                    if '</p>' in out:
                        out = re.sub(r'</p>\s*<p>', '<br><br>', out)
                        out = out.replace('<p>', '').replace('</p>', '')
                        # 根据角色应用基础配色和代码块样式
                        base_color = '#E6F3FF' if role == 'assistant' else ('#04292a' if role == 'user' else '#FFFFFF')
                        # 清理 Pygments 可能生成的内联样式（特别是 color），以便我们强制使用暗色背景和可读文字
                        def _clean_pre(match):
                            code_attrs = match.group(1) or ''
                            inner = match.group(2) or ''
                            # 移除 inner 中所有 style 属性（通常由 Pygments 添加）
                            inner_clean = re.sub(r'\sstyle="[^"]*"', '', inner)
                            # 移除所有 span 标签，保留内部文本，避免 Pygments 的样式/背景破坏显示
                            inner_clean = re.sub(r'<span[^>]*>', '', inner_clean)
                            inner_clean = inner_clean.replace('</span>', '')
                            # 如仍有多余的 class 或其他属性，也一并移除标签属性
                            inner_clean = re.sub(r'<([a-zA-Z0-9]+)[^>]*>', r'<\1>', inner_clean)
                            pre_style = (
                                "background:rgba(2,42,58,0.95);"
                                "color:#E6F3FF;"
                                "padding:10px;border-radius:8px;overflow:auto;"
                                "font-family:Consolas, Monaco, 'Courier New', monospace; font-size:13px;"
                                "border:1px solid rgba(255,255,255,0.06);"
                            )
                            # 强制 code 区域文字为浅色，且不使用任何内联背景
                            return f"<pre style='{pre_style}'><code style='color:#E6F3FF;background:transparent'>{inner_clean}</code></pre>"

                        out = re.sub(r'<pre><code([^>]*)>(.*?)</code></pre>', _clean_pre, out, flags=re.S)
                        # 移除任何残留的内联 background 或 background-color 声明，避免白色条纹
                        def _strip_background_style(s):
                            # 去掉 style 中的 background / background-color 字段
                            s2 = re.sub(r"background(-color)?\s*:\s*[^;\"']+;?", '', s, flags=re.I)
                            return s2

                        out = re.sub(r'style="([^"]*)"', lambda m: f'style="{_strip_background_style(m.group(1))}"', out)
                        out = re.sub(r'background(-color)?="[^"]*"', '', out)
                        out = f"<div style='background:transparent; color:{base_color}; font-size:14px; line-height:1.6'>{out}</div>"
                    return out
                except Exception:
                    pass

            # 回退解析器
            t = html.escape(text)
            t = re.sub(r'```\r?\n?(.*?)\r?\n?```', lambda m: '<pre><code>' + m.group(1) + '</code></pre>', t, flags=re.S)
            t = re.sub(r'`([^`]+)`', r'<code>\1</code>', t)
            t = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', r'<a href="\2">\1</a>', t)
            t = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', t)
            t = re.sub(r'\*(.+?)\*', r'<em>\1</em>', t)
            t = re.sub(r'\r?\n{2,}', '<br><br>', t)
            t = t.replace('\r\n', '\n').replace('\n', '<br>')
            base_color = '#E6F3FF' if role == 'assistant' else ('#04292a' if role == 'user' else '#FFFFFF')
            t = t.replace('<pre><code', "<pre style='background:#022a3a;color:#E6F3FF;padding:10px;border-radius:8px;overflow:auto;font-family:Consolas, Monaco, 'Courier New', monospace; font-size:13px'><code")
            t = f"<div style='color:{base_color}; font-size:14px; line-height:1.6'>{t}</div>"
            return t

        # 若当前已有等量的气泡 QLabel，则采用增量更新（只更新文本），避免重建导致滚动抖动
        labels = self._bubble_labels
        if len(labels) == len(self.markdown_history) and len(labels) > 0:
            sb = self.chat_area.verticalScrollBar()
            try:
                at_bottom = sb.value() >= sb.maximum() - 60
            except Exception:
                at_bottom = True

            dead_label_found = False
            for idx, item in enumerate(self.markdown_history):
                role = item.get("role", "")
                content = item.get("content", "") or ""
                is_streaming = hasattr(self, '_assistant_message_started') and idx == len(self.markdown_history) - 1 and role == 'assistant'
                safe_content = render_markdown_to_html(content, is_streaming, role)
                entry = labels[idx]
                # entry 可能是旧版的 QLabel，也可能是我们新结构的 dict
                try:
                    if isinstance(entry, dict):
                        last_text = entry.get('last_text')
                    else:
                        last_text = entry.property('last_text')
                except RuntimeError:
                    dead_label_found = True
                    break

                # 若是代码气泡（我们在重建时会标记 type='code'）
                if isinstance(entry, dict) and entry.get('type') == 'code':
                    if last_text != safe_content:
                        # 提取原始内容中的 ```code``` 区段为纯文本代码
                        m = re.search(r'```(?:\w+)?\n(.*?)\n```', content, flags=re.S)
                        code_text = m.group(1) if m else content
                        try:
                            entry['code_label'].setText(code_text)
                            entry['last_text'] = safe_content
                        except RuntimeError:
                            dead_label_found = True
                            break
                else:
                    # 普通 HTML 气泡
                    try:
                        if last_text != safe_content:
                            lbl = entry['label'] if isinstance(entry, dict) else entry
                            if role == 'user':
                                lbl.setText(f"<div style='display:inline-block;width:100%'><div style='font-weight:600; color:#00F0FF; margin-bottom:6px; font-size:13px;'>你</div><div style='display:inline-block;width:100%;'>{safe_content}</div></div>")
                            elif role == 'assistant':
                                lbl.setText(f"<div style='display:inline-block;width:100%'><div style='font-weight:600; color:#00D9D9; margin-bottom:6px; font-size:14px;'>AI助手</div><div style='display:inline-block;width:100%;'>{safe_content}</div></div>")
                            else:
                                lbl.setText(f"<div style='display:inline-block;width:100%'><div style='font-weight:600; color:#FFCDD2; margin-bottom:6px; font-size:14px;'>错误</div><div style='display:inline-block;width:100%;'>{safe_content}</div></div>")
                            if isinstance(entry, dict):
                                entry['last_text'] = safe_content
                            else:
                                try:
                                    lbl.setProperty('last_text', safe_content)
                                except RuntimeError:
                                    dead_label_found = True
                                    break
                    except RuntimeError:
                        dead_label_found = True
                        break

            if not dead_label_found:
                # 保持滚动条在底部或让其保持原位
                try:
                    if at_bottom:
                        sb.setValue(sb.maximum())
                except Exception:
                    pass
                return

            # 若发现已删除的 QLabel，则放弃增量更新，采用全量重建（下面的重建流程）
            self._bubble_labels = []

        # 否则重建全部气泡（首次渲染或数量变化时）
        # 清空现有气泡控件（保留布局的最后 stretch）
        while self.chat_layout.count() > 1:
            item = self.chat_layout.takeAt(0)
            if item and item.widget():
                item.widget().deleteLater()

        # 清空现有气泡标签记录
        self._bubble_labels = []
        for idx, item in enumerate(self.markdown_history):
            role = item.get("role", "")
            content = item.get("content", "") or ""
            is_streaming = hasattr(self, '_assistant_message_started') and idx == len(self.markdown_history) - 1 and role == 'assistant'
            safe_content = render_markdown_to_html(content, is_streaming, role)

            # 使用 QWidget 构建气泡；如果包含代码块，使用专门的 code_label（PlainText）以避免 QLabel HTML 渲染带来的样式冲突
            bubble_widget = QWidget()
            hb = QHBoxLayout(bubble_widget)
            hb.setContentsMargins(0, 0, 0, 0)
            hb.setSpacing(0)

            # 普通文本 header/内容使用一个 rich QLabel，代码区域使用单独的 QLabel（PlainText）放在下方
            label = QLabel()
            label.setTextFormat(Qt.RichText)
            label.setTextInteractionFlags(Qt.TextSelectableByMouse | Qt.LinksAccessibleByMouse)
            label.setWordWrap(True)
            label.setStyleSheet('padding:12px; font-size:14px;')

            # 更可靠的方式：优先根据原始 markdown 文本里是否包含 ``` 来判定是否为代码块
            contains_code = '```' in content or '<pre' in safe_content
            if contains_code:
                # 提取原始 markdown 中 ``` 包裹的代码内容，若没有则退回到 HTML 中提取
                m = re.search(r'```(?:\w+)?\n(.*?)\n```', content, flags=re.S)
                if m:
                    code_text = m.group(1)
                else:
                    m2 = re.search(r'<pre[^>]*>(.*?)</pre>', safe_content, flags=re.S)
                    code_text = html.unescape(m2.group(1)) if m2 else html.unescape(content)
                # 创建代码显示区域，使用 QPlainTextEdit（只读）以保证单一暗色背景且支持长行滚动
                code_label = QPlainTextEdit()
                code_label.setReadOnly(True)
                code_label.setPlainText(code_text)
                code_label.setFrameStyle(QFrame.NoFrame)
                # 给代码区域添加显眼的绿色边框用于调试，确认此分支是否生效
                code_label.setStyleSheet(
                    "background: rgba(2,42,58,0.95); color: #E6F3FF; padding:10px; border-radius:8px;"
                    "font-family: Consolas, Monaco, 'Courier New', monospace; font-size:13px;"
                    "border:1px solid rgba(0,200,100,0.7);"
                )
                # 设置临时状态提示，帮助确认运行时是否进入代码块渲染分支
                try:
                    self.status_label.setText('调试：使用 PlainText 渲染代码块')
                except Exception:
                    pass
                # 关闭内部滚动条，以便外层滚动条处理整个聊天区滚动；如果代码过长，允许垂直伸展
                code_label.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
                code_label.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
                # 尝试根据行数设定合适高度（每行约 18px）
                lines = max(1, code_text.count('\n') + 1)
                approx_h = min(400, 20 * lines + 24)
                code_label.setMaximumHeight(approx_h)

                # header
                if role == 'user':
                    hb.addStretch()
                    label.setStyleSheet(label.styleSheet() + "background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 rgba(0,217,217,0.95), stop:1 rgba(0,240,255,0.9)); color: #04292a; border-radius: 12px; border: 1px solid rgba(0,240,255,0.22);")
                    label.setText(f"<div style='display:inline-block;width:100%'><div style='font-weight:600; color:#00F0FF; margin-bottom:6px; font-size:13px;'>你</div></div>")
                    container = QVBoxLayout()
                    container.setContentsMargins(0,0,0,0)
                    container.addWidget(label)
                    container.addWidget(code_label)
                    hb.addLayout(container)
                else:
                    if role == 'assistant':
                        label.setStyleSheet(label.styleSheet() + "background: qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 rgba(18,25,38,0.98), stop:1 rgba(22,28,44,0.99)); color: #E6F3FF; border-radius: 12px; border: 1px solid rgba(0,217,217,0.06);")
                        label.setText(f"<div style='display:inline-block;width:100%'><div style='font-weight:600; color:#00D9D9; margin-bottom:6px; font-size:14px;'>AI助手</div></div>")
                    else:
                        label.setStyleSheet(label.styleSheet() + "background: qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 rgba(160,38,38,0.96), stop:1 rgba(140,34,34,0.98)); color: #FFFFFF; border-radius: 12px; border: 1px solid rgba(211,47,47,0.18);")
                        label.setText(f"<div style='display:inline-block;width:100%'><div style='font-weight:600; color:#FFCDD2; margin-bottom:6px; font-size:14px;'>错误</div></div>")
                    hb.addWidget(label)
                    hb.addStretch()

                self.chat_layout.insertWidget(self.chat_layout.count() - 1, bubble_widget)
                # 将 entry 存为 dict，包含 header(label) 与 code_label
                self._bubble_labels.append({'type': 'code', 'label': label, 'code_label': code_label, 'last_text': safe_content})
            else:
                # 普通 HTML 气泡
                if role == 'user':
                    hb.addStretch()
                    label.setStyleSheet(label.styleSheet() + "background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 rgba(0,217,217,0.95), stop:1 rgba(0,240,255,0.9)); color: #04292a; border-radius: 12px; border: 1px solid rgba(0,240,255,0.22);")
                    label.setText(f"<div style='display:inline-block;width:100%'><div style='font-weight:600; color:#00F0FF; margin-bottom:6px; font-size:13px;'>你</div><div style='display:inline-block;width:100%;'>{safe_content}</div></div>")
                    hb.addWidget(label)
                else:
                    if role == 'assistant':
                        label.setStyleSheet(label.styleSheet() + "background: qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 rgba(18,25,38,0.98), stop:1 rgba(22,28,44,0.99)); color: #E6F3FF; border-radius: 12px; border: 1px solid rgba(0,217,217,0.06);")
                        label.setText(f"<div style='display:inline-block;width:100%'><div style='font-weight:600; color:#00D9D9; margin-bottom:6px; font-size:14px;'>AI助手</div><div style='display:inline-block;width:100%;'>{safe_content}</div></div>")
                    else:
                        label.setStyleSheet(label.styleSheet() + "background: qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 rgba(160,38,38,0.96), stop:1 rgba(140,34,34,0.98)); color: #FFFFFF; border-radius: 12px; border: 1px solid rgba(211,47,47,0.18);")
                        label.setText(f"<div style='display:inline-block;width:100%'><div style='font-weight:600; color:#FFCDD2; margin-bottom:6px; font-size:14px;'>错误</div><div style='display:inline-block;width:100%;'>{safe_content}</div></div>")

                    hb.addWidget(label)
                    hb.addStretch()

                # 插入并记录 label 引用（保持与历史兼容，使用 dict 封装）
                self.chat_layout.insertWidget(self.chat_layout.count() - 1, bubble_widget)
                self._bubble_labels.append({'type': 'html', 'label': label, 'last_text': safe_content})

        # 滚动到底部
        try:
            sb = self.chat_area.verticalScrollBar()
            sb.setValue(sb.maximum())
        except Exception:
            pass
    
    def clear_chat(self):
        """清空对话"""
        # 删除所有气泡控件，保留布局的最后 stretch
        while self.chat_layout.count() > 1:
            item = self.chat_layout.takeAt(0)
            if item and item.widget():
                item.widget().deleteLater()
        self.messages = []
        self.markdown_history = []
        self.status_label.setText("对话已清空")
