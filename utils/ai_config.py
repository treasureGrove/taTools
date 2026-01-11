"""
AI配置管理器
管理AI API密钥和相关配置
"""
import json
from pathlib import Path
from typing import Dict, Optional
import sys

class AIConfig:
    """AI配置管理类"""
    
    @staticmethod
    def get_base_path():
        """获取资源文件基础路径（兼容打包后的环境）"""
        if getattr(sys, 'frozen', False):
            # 打包后的环境
            return Path(sys._MEIPASS)
        else:
            # 开发环境
            return Path(__file__).parent.parent
    
    def __init__(self):
        self.config_dir = self.get_base_path() / "config"
        self.config_file = self.config_dir / "ai_config.json"
        self.config = self._load_config()
    
    def _load_config(self) -> Dict:
        """加载配置文件"""
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                pass
        
        # 默认配置
        return {
            "siliconflow": {
                "api_key": "",
                "base_url": "https://api.siliconflow.cn/v1",
                "model": "Qwen/Qwen2.5-7B-Instruct",
                "enabled": True
            },
            "deepseek": {
                "api_key": "",
                "base_url": "https://api.deepseek.com",
                "model": "deepseek-chat",
                "enabled": False
            },
            "groq": {
                "api_key": "",
                "base_url": "https://api.groq.com/openai/v1",
                "model": "llama-3.1-70b-versatile",
                "enabled": False
            },
            "glm": {
                "api_key": "",
                "model": "glm-4-flash",
                "enabled": False
            },
            "openai": {
                "api_key": "",
                "base_url": "https://api.openai.com/v1",
                "model": "gpt-3.5-turbo",
                "enabled": False
            },
            "current_provider": "siliconflow"
        }
    
    def save_config(self):
        """保存配置到文件"""
        self.config_dir.mkdir(exist_ok=True)
        with open(self.config_file, 'w', encoding='utf-8') as f:
            json.dump(self.config, f, indent=4, ensure_ascii=False)
    
    def get_api_key(self, provider: str = None) -> Optional[str]:
        """获取API密钥"""
        if provider is None:
            provider = self.config.get("current_provider", "glm")
        return self.config.get(provider, {}).get("api_key", "")
    
    def set_api_key(self, provider: str, api_key: str):
        """设置API密钥"""
        if provider not in self.config:
            self.config[provider] = {}
        self.config[provider]["api_key"] = api_key
        self.save_config()
    
    def get_model(self, provider: str = None) -> str:
        """获取模型名称"""
        if provider is None:
            provider = self.config.get("current_provider", "glm")
        return self.config.get(provider, {}).get("model", "glm-4-flash")
    
    def set_model(self, provider: str, model: str):
        """设置模型"""
        if provider not in self.config:
            self.config[provider] = {}
        self.config[provider]["model"] = model
        self.save_config()
    
    def get_current_provider(self) -> str:
        """获取当前使用的提供商"""
        return self.config.get("current_provider", "glm")
    
    def set_current_provider(self, provider: str):
        """设置当前提供商"""
        self.config["current_provider"] = provider
        self.save_config()
    
    def is_enabled(self, provider: str) -> bool:
        """检查提供商是否启用"""
        return self.config.get(provider, {}).get("enabled", False)
    
    def set_enabled(self, provider: str, enabled: bool):
        """设置提供商启用状态"""
        if provider not in self.config:
            self.config[provider] = {}
        self.config[provider]["enabled"] = enabled
        self.save_config()

# 全局配置实例
ai_config = AIConfig()
