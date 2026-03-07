from datetime import datetime
from typing import Dict, Any, List, Optional
import uuid

class Inspiration:
    """灵感模型"""

    # 新分类系统：工作、生活、创意、工具、其他
    CATEGORY_CHOICES = ['工作', '生活', '创意', '工具', '其他']
    DEFAULT_CATEGORY = '其他'

    def __init__(self, title: str, description: str, category: str = None,
                 suggestions: List[str] = None, inspiration_id: str = None):
        self.id = inspiration_id or str(uuid.uuid4())
        self.title = title
        self.description = description
        # 验证分类是否有效，无效则使用默认分类
        self.category = category if category in self.CATEGORY_CHOICES else self.DEFAULT_CATEGORY
        self.suggestions = suggestions or []
        self.created_at = datetime.now().isoformat()
        self.updated_at = datetime.now().isoformat()
        self.tags = []
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'category': self.category,
            'suggestions': self.suggestions,
            'tags': self.tags,
            'created_at': self.created_at,
            'updated_at': self.updated_at
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Inspiration':
        """从字典创建实例"""
        inspiration = cls(
            title=data['title'],
            description=data['description'],
            category=data.get('category', '未分类'),
            suggestions=data.get('suggestions', []),
            inspiration_id=data.get('id')
        )
        inspiration.tags = data.get('tags', [])
        inspiration.created_at = data.get('created_at', datetime.now().isoformat())
        inspiration.updated_at = data.get('updated_at', datetime.now().isoformat())
        return inspiration
    
    def update(self, title: str = None, description: str = None, 
               category: str = None, suggestions: List[str] = None):
        """更新灵感"""
        if title is not None:
            self.title = title
        if description is not None:
            self.description = description
        if category is not None:
            self.category = category
        if suggestions is not None:
            self.suggestions = suggestions
        
        self.updated_at = datetime.now().isoformat()
    
    def add_tag(self, tag: str):
        """添加标签"""
        if tag and tag not in self.tags:
            self.tags.append(tag)
    
    def remove_tag(self, tag: str):
        """移除标签"""
        if tag in self.tags:
            self.tags.remove(tag)
    
    def search_text(self, keyword: str) -> bool:
        """搜索文本是否包含关键词"""
        search_text = f"{self.title} {self.description} {' '.join(self.suggestions)} {' '.join(self.tags)}".lower()
        return keyword.lower() in search_text