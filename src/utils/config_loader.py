import json
import os
from pathlib import Path
from typing import Dict, Any

class ConfigLoader:
    """配置加载器"""
    
    @staticmethod
    def load_config() -> Dict[str, Any]:
        """加载配置文件"""
        config_path = Path(__file__).parent.parent.parent / "config" / "config.json"
        
        if not config_path.exists():
            # 如果配置文件不存在，创建默认配置
            default_config = ConfigLoader._get_default_config()
            ConfigLoader._save_config(default_config, config_path)
            return default_config
        
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"⚠️ 配置文件加载失败: {e}")
            return ConfigLoader._get_default_config()
    
    @staticmethod
    def _get_default_config() -> Dict[str, Any]:
        """获取默认配置"""
        return {
            "models": [
                {
                    "title": "Zhipu GLM-4",
                    "model": "glm-4",
                    "apiBase": "https://open.bigmodel.cn/api/paas/v4/",
                    "apiKey": "4ec451414f494fbeaf9c109783b42401.0ClNeTox0ShtB1I2",
                    "provider": "openai",
                    "contextLength": 128000
                }
            ],
            "tabAutocompleteModel": {
                "title": "Tab Autocomplete",
                "provider": "free-trial",
                "model": "codestral-latest"
            },
            "data_dir": "data",
            "default_category": "未分类",
            "max_inspirations": 1000,
            "auto_save": True
        }
    
    @staticmethod
    def _save_config(config: Dict[str, Any], config_path: Path):
        """保存配置文件"""
        try:
            config_path.parent.mkdir(parents=True, exist_ok=True)
            with open(config_path, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"⚠️ 配置文件保存失败: {e}")