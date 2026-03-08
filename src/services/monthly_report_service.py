"""
月度报告服务
提供月度灵感汇总和统计分析功能
"""

from typing import List, Dict, Any
from datetime import datetime
from collections import Counter


class MonthlyReportService:
    """月度报告服务"""

    def __init__(self, analysis_service):
        self.analysis_service = analysis_service

    def generate_monthly_report(
        self,
        inspirations: List[Dict[str, Any]],
        year: int,
        month: int
    ) -> Dict[str, Any]:
        """
        生成月度报告

        Args:
            inspirations: 灵感列表
            year: 年份
            month: 月份

        Returns:
            报告字典，包含汇总信息、类型分布、AI建议等
        """
        # 筛选指定月份的灵感
        month_inspirations = [
            insp for insp in inspirations
            if self._is_in_month(insp, year, month)
        ]

        # 统计汇总
        summary = self._calculate_summary(month_inspirations)

        # 类型分布
        type_distribution = self._calculate_type_distribution(month_inspirations)

        # AI建议（如果有灵感）
        ai_suggestions = []
        if month_inspirations:
            ai_suggestions = self._generate_ai_suggestions(month_inspirations)

        return {
            'year': year,
            'month': month,
            'summary': summary,
            'type_distribution': type_distribution,
            'ai_suggestions': ai_suggestions
        }

    def _is_in_month(self, inspiration: Dict[str, Any], year: int, month: int) -> bool:
        """检查灵感是否在指定月份"""
        created_at = inspiration.get('created_at', '')
        if not created_at:
            return False

        try:
            dt = datetime.fromisoformat(created_at.replace('Z', '+00:00'))
            return dt.year == year and dt.month == month
        except:
            return False

    def _calculate_summary(self, inspirations: List[Dict[str, Any]]) -> Dict[str, Any]:
        """计算汇总统计"""
        if not inspirations:
            return {
                'total_inspirations': 0,
                'days_active': 0,
                'avg_per_day': 0
            }

        # 灵感总数
        total = len(inspirations)

        # 活跃天数（不同日期的数量）
        dates = set()
        for insp in inspirations:
            created_at = insp.get('created_at', '')
            if created_at:
                try:
                    dt = datetime.fromisoformat(created_at.replace('Z', '+00:00'))
                    dates.add(dt.date())
                except:
                    pass

        days_active = len(dates)
        avg_per_day = total / days_active if days_active > 0 else 0

        return {
            'total_inspirations': total,
            'days_active': days_active,
            'avg_per_day': avg_per_day
        }

    def _calculate_type_distribution(
        self,
        inspirations: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """计算类型分布"""
        if not inspirations:
            return {
                'total': 0,
                'distribution': []
            }

        # 分类统计
        type_counts = Counter()

        for insp in inspirations:
            # 使用分析服务分类
            type_result = self.analysis_service.classify_inspiration_type(insp)
            type_counts[type_result['type']] += 1

        # 转换为分布格式
        distribution = [
            {'type': t, 'count': count}
            for t, count in type_counts.most_common()
        ]

        return {
            'total': len(inspirations),
            'distribution': distribution
        }

    def _generate_ai_suggestions(
        self,
        inspirations: List[Dict[str, Any]]
    ) -> List[str]:
        """生成AI建议"""
        suggestions = []

        total = len(inspirations)
        if total < 5:
            suggestions.append("继续保持记录灵感的好习惯！")
        elif total < 15:
            suggestions.append("灵感记录量不错，可以尝试分类整理。")
        else:
            suggestions.append("本月灵感丰富，建议定期回顾和整理。")

        # 根据类型分布给建议
        categories = [insp.get('category', '未分类') for insp in inspirations]
        cat_counts = Counter(categories)

        if len(cat_counts) == 1:
            suggestions.append("尝试记录不同类型的灵感，拓宽思维。")
        else:
            most_common = cat_counts.most_common(1)[0][0]
            suggestions.append(f"你本月{most_common}类灵感最多，可以关注其他领域。")

        return suggestions
