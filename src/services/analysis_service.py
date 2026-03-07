"""
灵感分析服务
提供相似度检测、分类评估、可行性分析等功能
"""

import re
from typing import List, Dict, Any, Tuple, Optional
from collections import Counter
import json


class AnalysisService:
    """灵感分析服务"""

    # 创意型关键词
    CREATIVE_KEYWORDS = [
        '创意', '创新', '想象', '幻想', '科幻', '未来', '超越', '突破',
        '颠覆', '变革', '革命', '奇思', '妙想', '脑洞', '幻想',
        '梦想', '愿景', '颠覆性', '创新性', '跨界', '融合', '艺术',
        '设计', '概念', '理念', '新思路', '新模式', '新体验'
    ]

    # 实用型关键词
    PRACTICAL_KEYWORDS = [
        '实施', '执行', '落地', '实现', '达成', '完成', '工具', '方法',
        '步骤', '流程', '方案', '计划', '策略', '技巧', '技能',
        '培训', '学习', '练习', '优化', '改进', '提升', '效率',
        '成本', '收益', '投资', '回报', '可行性', '实操', '具体',
        '实用', '可操作', '详细', '明确', '具体化'
    ]

    def __init__(self):
        pass

    def calculate_similarity(self, text1: str, text2: str) -> float:
        """
        计算两段文本的相似度 (0-1)
        使用余弦相似度和关键词重叠度综合评估
        """
        # 提取关键词
        words1 = self._extract_words(text1)
        words2 = self._extract_words(text2)

        if not words1 or not words2:
            return 0.0

        # 计算词汇重叠
        set1 = set(words1)
        set2 = set(words2)
        overlap = set1 & set2
        union = set1 | set2

        # Jaccard 相似度
        jaccard = len(overlap) / len(union) if union else 0

        # 词频向量相似度
        freq1 = Counter(words1)
        freq2 = Counter(words2)
        cosine = self._cosine_similarity(freq1, freq2)

        # 综合相似度（加权平均）
        similarity = 0.6 * jaccard + 0.4 * cosine

        return round(similarity, 3)

    def _extract_words(self, text: str) -> List[str]:
        """提取文本中的关键词"""
        # 提取中英文单词
        words = re.findall(r'[\u4e00-\u9fff]+|[a-zA-Z]+', text.lower())
        # 过滤常见停用词
        stop_words = {'的', '了', '是', '在', '我', '有', '和', '就', '不', '人',
                    '都', '一', '一个', '上', '也', '很', '到', '说', '要', '去',
                    '你', '会', '着', '没有', '看', '好', '自己', '这', 'the', 'a',
                    'an', 'is', 'are', 'was', 'were', 'be', 'been', 'being', 'have',
                    'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could',
                    'should', 'may', 'might', 'must', 'shall'}
        return [w for w in words if len(w) > 1 and w not in stop_words]

    def _cosine_similarity(self, freq1: Counter, freq2: Counter) -> float:
        """计算词频向量的余弦相似度"""
        all_words = set(freq1.keys()) | set(freq2.keys())

        vec1 = [freq1.get(w, 0) for w in all_words]
        vec2 = [freq2.get(w, 0) for w in all_words]

        dot = sum(v1 * v2 for v1, v2 in zip(vec1, vec2))
        norm1 = sum(v ** 2 for v in vec1) ** 0.5
        norm2 = sum(v ** 2 for v in vec2) ** 0.5

        if norm1 == 0 or norm2 == 0:
            return 0

        return dot / (norm1 * norm2)

    def find_similar_inspirations(self, target_inspiration: Dict[str, Any],
                                   all_inspirations: List[Dict[str, Any]],
                                   threshold: float = 0.3,
                                   max_results: int = 5) -> List[Dict[str, Any]]:
        """
        找出相似的灵感

        Args:
            target_inspiration: 目标灵感
            all_inspirations: 所有灵感列表
            threshold: 相似度阈值
            max_results: 最大返回数量

        Returns:
            相似灵感列表，包含相似度分数
        """
        target_text = f"{target_inspiration.get('title', '')} {target_inspiration.get('description', '')}"

        similar_list = []
        for insp in all_inspirations:
            if insp.get('id') == target_inspiration.get('id'):
                continue

            insp_text = f"{insp.get('title', '')} {insp.get('description', '')}"
            similarity = self.calculate_similarity(target_text, insp_text)

            if similarity >= threshold:
                similar_list.append({
                    **insp,
                    'similarity': similarity
                })

        # 按相似度降序排序
        similar_list.sort(key=lambda x: x['similarity'], reverse=True)
        return similar_list[:max_results]

    def classify_inspiration_type(self, inspiration: Dict[str, Any]) -> Dict[str, Any]:
        """
        分类灵感类型

        Returns:
            {
                'type': 'creative' | 'practical' | 'mixed',
                'creative_score': 创意分数 (0-1),
                'practical_score': 实用分数 (0-1),
                'label': '天马行空' | '可实操' | '创意+实践'
            }
        """
        text = f"{inspiration.get('title', '')} {inspiration.get('description', '')}".lower()

        creative_count = sum(1 for kw in self.CREATIVE_KEYWORDS if kw in text)
        practical_count = sum(1 for kw in self.PRACTICAL_KEYWORDS if kw in text)

        # 计算分数
        total_keywords = len(self.CREATIVE_KEYWORDS) + len(self.PRACTICAL_KEYWORDS)
        creative_score = creative_count / len(self.CREATIVE_KEYWORDS)
        practical_score = practical_count / len(self.PRACTICAL_KEYWORDS)

        # 判断类型
        if creative_score > practical_score * 1.5:
            type_ = 'creative'
            label = '天马行空'
        elif practical_score > creative_score * 1.5:
            type_ = 'practical'
            label = '可实操'
        else:
            type_ = 'mixed'
            label = '创意+实践'

        return {
            'type': type_,
            'creative_score': round(creative_score, 3),
            'practical_score': round(practical_score, 3),
            'label': label
        }

    def assess_feasibility(self, inspiration: Dict[str, Any]) -> Dict[str, Any]:
        """
        评估灵感的可行性

        Returns:
            {
                'feasibility_score': 可行性分数 (0-1),
                'difficulty': 'easy' | 'medium' | 'hard',
                'effort_estimate': 预估工作量,
                'barriers': 潜在障碍列表
            }
        """
        text = f"{inspiration.get('title', '')} {inspiration.get('description', '')} {' '.join(inspiration.get('suggestions', []))}".lower()

        # 可行性指标
        feasibility_indicators = {
            'positive': ['步骤', '方法', '工具', '具体', '详细', '明确', '计划', '方案',
                       '实施', '执行', '落地', '实现', '简单', '容易', '快速', '低成本'],
            'negative': ['复杂', '困难', '挑战', '高风险', '不确定', '未知', '模糊', '抽象',
                       '理论', '概念', '梦想', '想象', '需要大量', '长期', '投资']
        }

        positive_count = sum(1 for ind in feasibility_indicators['positive'] if ind in text)
        negative_count = sum(1 for ind in feasibility_indicators['negative'] if ind in text)

        # 计算可行性分数
        total = positive_count + negative_count
        if total == 0:
            feasibility_score = 0.5  # 默认中等可行性
        else:
            feasibility_score = positive_count / total

        # 判断难度
        if feasibility_score >= 0.7:
            difficulty = 'easy'
            effort = '1-3天'
        elif feasibility_score >= 0.4:
            difficulty = 'medium'
            effort = '1-2周'
        else:
            difficulty = 'hard'
            effort = '1个月以上'

        # 识别潜在障碍
        barriers = []
        if '复杂' in text or '困难' in text:
            barriers.append('实施复杂度较高')
        if '需要大量' in text or '长期' in text:
            barriers.append('需要大量资源投入')
        if '投资' in text or '成本' in text:
            barriers.append('可能需要资金支持')
        if '不确定' in text or '未知' in text:
            barriers.append('存在不确定性')
        if '风险' in text:
            barriers.append('有一定风险')

        return {
            'feasibility_score': round(feasibility_score, 2),
            'difficulty': difficulty,
            'effort_estimate': effort,
            'barriers': barriers
        }

    def generate_suggestions_for_inspiration(self, inspiration: Dict[str, Any],
                                            all_inspirations: List[Dict[str, Any]],
                                            limit: int = 3) -> List[Dict[str, Any]]:
        """
        为灵感生成相关建议

        基于相似灵感和AI生成
        """
        title = inspiration.get('title', '')
        description = inspiration.get('description', '')
        suggestions = []

        # 1. 从相似灵感中提取建议
        similar = self.find_similar_inspirations(inspiration, all_inspirations, threshold=0.2, max_results=3)
        for sim in similar:
            for s in sim.get('suggestions', []):
                if s not in suggestions and len(suggestions) < limit:
                    suggestions.append({
                        'text': s,
                        'source': '相似灵感',
                        'confidence': sim['similarity']
                    })

        # 2. 基于灵感类型生成针对性建议
        classification = self.classify_inspiration_type(inspiration)
        if classification['type'] == 'creative':
            if len(suggestions) < limit:
                suggestions.append({
                    'text': '将创意拆分为小步骤，逐步验证可行性',
                    'source': '智能分析',
                    'confidence': 0.8
                })
        elif classification['type'] == 'practical':
            if len(suggestions) < limit:
                suggestions.append({
                    'text': '考虑添加创新元素，提升差异化',
                    'source': '智能分析',
                    'confidence': 0.8
                })

        # 3. 如果建议不足，生成通用建议
        if len(suggestions) < limit:
            generic_suggestions = [
                '收集更多相关资料和案例',
                '找朋友或同事讨论，获取不同视角',
                '记录灵感来源，便于后续追溯'
            ]
            for s in generic_suggestions:
                if len(suggestions) < limit:
                    suggestions.append({
                        'text': s,
                        'source': '通用建议',
                        'confidence': 0.6
                    })

        return suggestions[:limit]

    def cluster_inspirations(self, inspirations: List[Dict[str, Any]]) -> List[List[Dict[str, Any]]]:
        """
        将灵感聚类

        Returns:
            聚类结果，每个子列表是一组相似的灵感
        """
        if len(inspirations) < 2:
            return [inspirations] if inspirations else []

        clusters = []
        unassigned = set(range(len(inspirations)))

        while unassigned:
            # 取第一个未分配的灵感作为簇中心
            center_idx = unassigned.pop()
            center = inspirations[center_idx]

            # 找到所有相似的灵感
            cluster = [center]
            cluster_indices = {center_idx}

            for idx in list(unassigned):
                other = inspirations[idx]
                center_text = f"{center.get('title', '')} {center.get('description', '')}"
                other_text = f"{other.get('title', '')} {other.get('description', '')}"
                similarity = self.calculate_similarity(center_text, other_text)

                if similarity >= 0.4:
                    cluster.append(other)
                    cluster_indices.add(idx)
                    unassigned.remove(idx)

            clusters.append(cluster)

        return clusters

    def get_monthly_summary(self, inspirations: List[Dict[str, Any]], year: int, month: int) -> Dict[str, Any]:
        """
        获取月度汇总

        Returns:
            {
                'total': 总数,
                'by_type': 按类型统计,
                'by_feasibility': 按可行性统计,
                'clusters': 灵感聚类,
                'top_keywords': 热门关键词,
                'trends': 趋势分析
            }
        """
        # 筛选当月灵感
        monthly = []
        for insp in inspirations:
            created_at = insp.get('created_at', '')
            if not created_at:
                continue

            try:
                # 解析日期 (ISO格式: 2024-02-10T12:00:00)
                date_part = created_at.split('T')[0]
                insp_year, insp_month, _ = map(int, date_part.split('-'))
                if insp_year == year and insp_month == month:
                    monthly.append(insp)
            except:
                continue

        # 统计类型
        type_counts = {'creative': 0, 'practical': 0, 'mixed': 0}
        feasibility_counts = {'easy': 0, 'medium': 0, 'hard': 0}

        for insp in monthly:
            # 类型统计
            type_result = self.classify_inspiration_type(insp)
            type_counts[type_result['type']] = type_counts.get(type_result['type'], 0) + 1

            # 可行性统计
            feasibility_result = self.assess_feasibility(insp)
            difficulty = feasibility_result['difficulty']
            feasibility_counts[difficulty] = feasibility_counts.get(difficulty, 0) + 1

        # 聚类分析
        clusters = self.cluster_inspirations(monthly)

        # 提取关键词
        all_keywords = []
        for insp in monthly:
            text = f"{insp.get('title', '')} {insp.get('description', '')}"
            keywords = self._extract_words(text)
            all_keywords.extend(keywords)

        keyword_counts = Counter(all_keywords)
        top_keywords = [{'word': k, 'count': v} for k, v in keyword_counts.most_common(10)]

        return {
            'year': year,
            'month': month,
            'total': len(monthly),
            'by_type': {
                '天马行空': type_counts['creative'],
                '可实操': type_counts['practical'],
                '创意+实践': type_counts['mixed']
            },
            'by_feasibility': {
                '容易': feasibility_counts['easy'],
                '中等': feasibility_counts['medium'],
                '困难': feasibility_counts['hard']
            },
            'clusters': [
                {
                    'name': f'主题 {i+1}',
                    'count': len(cluster),
                    'inspirations': cluster[:3]  # 只返回前3个作为示例
                }
                for i, cluster in enumerate(clusters)
            ],
            'top_keywords': top_keywords
        }
