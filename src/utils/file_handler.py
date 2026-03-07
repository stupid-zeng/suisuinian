import json
import os
from pathlib import Path
from typing import Any, List, Dict
import csv

class FileHandler:
    """文件处理器"""
    
    @staticmethod
    def ensure_data_dir(config: Dict[str, Any]):
        """确保数据目录存在"""
        data_dir = Path(config.get('data_dir', 'data'))
        data_dir.mkdir(parents=True, exist_ok=True)
        return data_dir
    
    @staticmethod
    def load_json_file(file_path: Path) -> Dict[str, Any]:
        """加载JSON文件"""
        try:
            if not file_path.exists():
                return {}
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"⚠️ 加载JSON文件失败 {file_path}: {e}")
            return {}
    
    @staticmethod
    def save_json_file(data: Dict[str, Any], file_path: Path):
        """保存JSON文件"""
        try:
            file_path.parent.mkdir(parents=True, exist_ok=True)
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"⚠️ 保存JSON文件失败 {file_path}: {e}")
    
    @staticmethod
    def load_json_array_file(file_path: Path) -> List[Dict[str, Any]]:
        """加载JSON数组文件"""
        try:
            if not file_path.exists():
                return []
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"⚠️ 加载JSON数组文件失败 {file_path}: {e}")
            return []
    
    @staticmethod
    def save_json_array_file(data: List[Dict[str, Any]], file_path: Path):
        """保存JSON数组文件"""
        try:
            file_path.parent.mkdir(parents=True, exist_ok=True)
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"⚠️ 保存JSON数组文件失败 {file_path}: {e}")