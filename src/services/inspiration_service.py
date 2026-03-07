from typing import List, Dict, Any, Optional
from pathlib import Path
from src.models.inspiration import Inspiration
from src.utils.file_handler import FileHandler
from src.utils.config_loader import ConfigLoader

class InspirationService:
    """灵感管理服务"""
    
    def __init__(self):
        self.config = ConfigLoader.load_config()
        self.data_dir = FileHandler.ensure_data_dir(self.config)
        self.inspirations_file = self.data_dir / "inspirations.json"
        self.inspirations = self._load_inspirations()
    
    def _load_inspirations(self) -> List[Inspiration]:
        """加载灵感数据"""
        data = FileHandler.load_json_array_file(self.inspirations_file)
        return [Inspiration.from_dict(item) for item in data]
    
    def _save_inspirations(self):
        """保存灵感数据"""
        data = [inspiration.to_dict() for inspiration in self.inspirations]
        FileHandler.save_json_array_file(data, self.inspirations_file)
    
    def get_all_inspirations(self) -> List[Dict[str, Any]]:
        """获取所有灵感"""
        return [inspiration.to_dict() for inspiration in self.inspirations]
    
    def add_inspiration(self, title: str, description: str, category: str = None, 
                       suggestions: List[str] = None) -> str:
        """添加新灵感"""
        # 检查是否超过最大数量限制
        max_inspirations = self.config.get('max_inspirations', 1000)
        if len(self.inspirations) >= max_inspirations:
            # 删除最旧的灵感
            self.inspirations.pop(0)
        
        # 创建新灵感
        inspiration = Inspiration(
            title=title,
            description=description,
            category=category or self.config.get('default_category', '未分类'),
            suggestions=suggestions or []
        )
        
        self.inspirations.append(inspiration)
        self._save_inspirations()
        return inspiration.id
    
    def get_inspiration_by_id(self, inspiration_id: str) -> Optional[Inspiration]:
        """根据ID获取灵感"""
        for inspiration in self.inspirations:
            if inspiration.id == inspiration_id:
                return inspiration
        return None
    
    def update_inspiration(self, inspiration_id: str, **kwargs) -> bool:
        """更新灵感"""
        inspiration = self.get_inspiration_by_id(inspiration_id)
        if inspiration:
            inspiration.update(**kwargs)
            self._save_inspirations()
            return True
        return False
    
    def delete_inspiration(self, inspiration_id: str) -> bool:
        """删除灵感"""
        for i, inspiration in enumerate(self.inspirations):
            if inspiration.id == inspiration_id:
                self.inspirations.pop(i)
                self._save_inspirations()
                return True
        return False
    
    def search_inspirations(self, keyword: str) -> List[Dict[str, Any]]:
        """搜索灵感"""
        results = []
        keyword = keyword.lower()
        
        for inspiration in self.inspirations:
            if inspiration.search_text(keyword):
                results.append(inspiration.to_dict())
        
        return results
    
    def get_inspirations_by_category(self, category: str) -> List[Dict[str, Any]]:
        """根据分类获取灵感"""
        results = []
        for inspiration in self.inspirations:
            if inspiration.category == category:
                results.append(inspiration.to_dict())
        return results
    
    def get_categories(self) -> List[str]:
        """获取所有分类"""
        categories = set()
        for inspiration in self.inspirations:
            categories.add(inspiration.category)
        return sorted(list(categories))
    
    def get_statistics(self) -> Dict[str, Any]:
        """获取统计信息"""
        total_inspirations = len(self.inspirations)
        categories = self.get_categories()
        
        # 按分类统计
        category_counts = {}
        for category in categories:
            category_counts[category] = len(self.get_inspirations_by_category(category))
        
        return {
            'total_inspirations': total_inspirations,
            'categories_count': len(categories),
            'category_counts': category_counts,
            'created_in_last_7_days': len([i for i in self.inspirations 
                                         if self._is_recent(i.created_at, 7)])
        }
    
    def _is_recent(self, date_str: str, days: int) -> bool:
        """检查是否是最近的数据"""
        from datetime import datetime, timedelta
        try:
            date = datetime.fromisoformat(date_str)
            return datetime.now() - date <= timedelta(days=days)
        except:
            return False

    # ==================== 新增功能 ====================

    def get_by_date_range(self, start_date: str = None, end_date: str = None) -> List[Dict[str, Any]]:
        """
        按日期范围查询灵感

        Args:
            start_date: 开始日期，格式：'YYYY-MM-DD'
            end_date: 结束日期，格式：'YYYY-MM-DD'

        Returns:
            符合日期范围的灵感列表
        """
        from datetime import datetime

        filtered = []
        for inspiration in self.inspirations:
            created_at = inspiration.created_at
            if not created_at:
                continue

            try:
                insp_date = datetime.fromisoformat(created_at).date()

                # 检查是否在日期范围内
                if start_date:
                    start = datetime.strptime(start_date, '%Y-%m-%d').date()
                    if insp_date < start:
                        continue

                if end_date:
                    end = datetime.strptime(end_date, '%Y-%m-%d').date()
                    if insp_date > end:
                        continue

                filtered.append(inspiration.to_dict())
            except:
                continue

        return filtered

    def add_from_transcription(self, transcription: str, summary: str,
                              category: str = None) -> str:
        """
        从语音转写添加灵感

        Args:
            transcription: 原始转写文本
            summary: AI总结后的文本
            category: 分类（工作/生活/创意/工具/其他），默认为'其他'

        Returns:
            新灵感的ID
        """
        from src.models.inspiration import Inspiration

        # 验证分类
        if category not in Inspiration.CATEGORY_CHOICES:
            category = Inspiration.DEFAULT_CATEGORY

        # 使用总结作为标题，原始转写作为描述
        title = summary[:50] + "..." if len(summary) > 50 else summary
        description = transcription

        return self.add_inspiration(
            title=title,
            description=description,
            category=category,
            suggestions=[]
        )

    def get_categories(self) -> List[str]:
        """获取所有可用分类"""
        return ['工作', '生活', '创意', '工具', '其他']