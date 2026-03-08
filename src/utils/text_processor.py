"""
文本处理器
"""

import json
import re
from typing import Any, List, Dict, Optional


class TextProcessor:
    """文本处理工具类"""

    @staticmethod
    def clean_text(text: str) -> str:
        """清理文本，去除多余空白和特殊字符"""
        if not text:
            return ""
        # 去除多余空白
        text = re.sub(r'\s+', ' ', text)
        return text.strip()

    @staticmethod
    def parse_json_safely(text: str) -> Any:
        """安全解析JSON，失败时返回None"""
        try:
            return json.loads(text)
        except (json.JSONDecodeError, TypeError):
            return None

    @staticmethod
    def extract_keywords(text: str, min_length: int = 2) -> List[str]:
        """提取关键词"""
        # 简单的分词实现
        words = re.findall(r'[\w]+', text)
        return [w for w in words if len(w) >= min_length]

    @staticmethod
    def truncate_text(text: str, max_length: int = 100, suffix: str = "...") -> str:
        """截断文本"""
        if len(text) <= max_length:
            return text
        return text[:max_length - len(suffix)] + suffix
