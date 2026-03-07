"""
AI服务类
集成GLM-4模型，提供灵感生成、个性化修正、智能推荐等功能
"""

import json
import requests
from typing import List, Dict, Any, Optional
from src.utils.text_processor import TextProcessor


class AIService:
    """AI服务类，集成GLM-4模型"""

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.model_config = config.get('models', [{}])[0]
        self.api_base = self.model_config.get('apiBase', 'https://open.bigmodel.cn/api/paas/v4/')
        self.api_key = self.model_config.get('apiKey', config.get('api_key', ''))
        self.model = self.model_config.get('model', 'glm-4')
        self.text_processor = TextProcessor()

    def generate_inspiration(self, prompt: str, context: str = "",
                           style: str = "balanced", num_results: int = 3) -> str:
        """
        生成灵感内容

        Args:
            prompt: 用户输入的提示词
            context: 上下文信息
            style: 风格参数 'creative' | 'practical' | 'balanced'
            num_results: 生成结果数量

        Returns:
            JSON格式的灵感列表字符串
        """
        try:
            # 根据风格调整提示词
            style_instruction = self._get_style_instruction(style)

            api_prompt = f"""
            你是一个专业的创意灵感助手。请根据以下要求生成灵感：

            用户要求：{prompt}
            上下文信息：{context}
            风格偏好：{style_instruction}

            请生成 {num_results} 个具体的灵感建议，每个建议包含：
            1. 简洁有吸引力的标题（10-20字）
            2. 详细描述（100-200字，内容具体实用）
            3. 实施建议（3-5条可执行的建议，每条15-30字）

            要求：
            - 每个灵感都要有独特性，避免重复
            - 结合当前流行趋势和创新思维
            - 确保建议具有可操作性
            - 标题要简洁有力

            请以JSON数组格式返回，每个对象包含title、description、suggestions字段。
            必须是有效的JSON格式。
            """

            # 尝试调用真实API
            try:
                return self._call_api(api_prompt)
            except Exception as e:
                print(f"⚠️ API调用失败，使用模拟数据: {e}")
                return self._mock_generate_inspiration(prompt, context, style)

        except Exception as e:
            print(f"❌ AI生成灵感失败: {e}")
            return json.dumps([], ensure_ascii=False)

    def _get_style_instruction(self, style: str) -> str:
        """获取风格说明"""
        styles = {
            'creative': '天马行空、富有想象力、突破常规思维',
            'practical': '实用性强、可操作性强、聚焦落地执行',
            'balanced': '平衡创意与实用，既有创新想法又有实施路径'
        }
        return styles.get(style, 'balanced')

    def personalize_inspiration(self, inspiration: Dict[str, Any],
                               user_preferences: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        个性化修正灵感

        Args:
            inspiration: 原始灵感
            user_preferences: 用户偏好设置 {
                'creative_level': 1-5,
                'practical_focus': boolean,
                'expertise_area': string,
                'available_time': string
            }

        Returns:
            个性化后的灵感
        """
        preferences = user_preferences or {}

        # 获取用户偏好的风格
        creative_level = preferences.get('creative_level', 3)
        practical_focus = preferences.get('practical_focus', True)
        expertise = preferences.get('expertise_area', '')
        time_available = preferences.get('available_time', '灵活')

        # 构建个性化提示
        prompt = f"""
        请根据用户偏好，对以下灵感进行个性化调整：

        原始灵感：
        标题：{inspiration.get('title', '')}
        描述：{inspiration.get('description', '')}
        建议：{', '.join(inspiration.get('suggestions', []))}

        用户偏好：
        - 创意程度：{creative_level}/5（1=保守实用，5=天马行空）
        - 是否注重实用性：{'是' if practical_focus else '否'}
        - 专业领域：{expertise if expertise else '通用'}
        - 可用时间：{time_available}

        调整要求：
        1. 根据创意程度调整灵感的创新性
        2. 如果注重实用性，确保建议可操作
        3. 结合用户专业领域优化内容
        4. 根据可用时间调整实施建议的粒度

        请以JSON格式返回调整后的灵感，包含title、description、suggestions字段。
        """

        try:
            result = self._call_api(prompt)
            return json.loads(result)
        except:
            # 返回原灵感，带个性化标记
            return {
                **inspiration,
                'personalized': True,
                'adjustments': [
                    f"创意级别调整到 {creative_level}/5",
                    "根据实用性偏好调整" if practical_focus else "偏向创意方向"
                ]
            }

    def smart_refine(self, inspiration: Dict[str, Any],
                     refinement_type: str = "enhance") -> Dict[str, Any]:
        """
        智能优化灵感

        Args:
            inspiration: 原始灵感
            refinement_type: 优化类型
                'enhance' - 增强完整性
                'simplify' - 简化描述
                'expand' - 扩展思路
                'clarify' - 明确细节

        Returns:
            优化后的灵感
        """
        type_map = {
            'enhance': '增强灵感的完整性和深度',
            'simplify': '简化描述，使要点更清晰',
            'expand': '扩展思路，增加新的可能性',
            'clarify': '明确实施细节和步骤'
        }

        refinement_goal = type_map.get(refinement_type, '增强灵感')

        prompt = f"""
        请对以下灵感进行{refinement_goal}：

        标题：{inspiration.get('title', '')}
        描述：{inspiration.get('description', '')}
        建议：{', '.join(inspiration.get('suggestions', []))}

        要求：
        1. 保持核心创意不变
        2. 根据优化类型调整内容
        3. 优化建议部分，使其更具体可操作
        4. 标题要更有吸引力

        请以JSON格式返回优化后的灵感，包含title、description、suggestions字段。
        """

        try:
            result = self._call_api(prompt)
            return json.loads(result)
        except:
            return inspiration

    def generate_related_suggestions(self, inspiration: Dict[str, Any],
                                     limit: int = 5) -> List[str]:
        """
        基于灵感生成相关建议

        Args:
            inspiration: 灵感对象
            limit: 建议数量

        Returns:
            建议列表
        """
        prompt = f"""
        基于以下灵感，生成 {limit} 条具体的改进或扩展建议：

        灵感标题：{inspiration.get('title', '')}
        灵感描述：{inspiration.get('description', '')}

        建议类型包括：
        1. 实施层面的建议
        2. 创新扩展建议
        3. 风险规避建议
        4. 资源整合建议
        5. 迭代优化建议

        每条建议15-30字，简洁具体。直接返回建议列表，不要其他内容。
        """

        try:
            result = self._call_api(prompt)
            # 清理结果，提取建议列表
            suggestions = self.text_processor.parse_json_safely(result)
            if suggestions and isinstance(suggestions, list):
                return [s.get('text', str(s)) if isinstance(s, dict) else str(s)
                        for s in suggestions[:limit]]
            else:
                # 尝试从文本中提取
                lines = result.strip().split('\n')
                return [line.strip() for line in lines if line.strip()][:limit]
        except:
            # 返回默认建议
            return [
                "分解为更小的可执行步骤",
                "寻找志同道合的合作伙伴",
                "收集相关成功案例作为参考",
                "设定明确的里程碑和时间节点",
                "考虑不同场景的应用可能性"
            ][:limit]

    def optimize_prompt(self, original_prompt: str, context: str = "") -> str:
        """
        优化用户输入的Prompt

        Args:
            original_prompt: 原始提示词
            context: 额外上下文

        Returns:
            优化后的提示词
        """
        optimization_prompt = f"""
        请优化以下提示词，使其更加清晰、具体和有效：

        原始提示词：{original_prompt}
        上下文：{context}

        优化要求：
        1. 明确目标 - 清晰说明要达成什么
        2. 提供背景 - 补充必要的上下文信息
        3. 设定约束 - 明确边界条件
        4. 指定格式 - 定义期望的输出格式
        5. 添加示例 - 提供参考示例（如适用）

        请直接返回优化后的提示词，不要其他解释。
        """

        try:
            result = self._call_api(optimization_prompt)
            return result.strip()
        except:
            # 返回基础优化
            return self._mock_optimize_prompt(original_prompt)

    def _call_api(self, prompt: str, temperature: float = 0.7) -> str:
        """
        调用GLM-4 API

        Args:
            prompt: 提示词
            temperature: 温度参数 (0-1)

        Returns:
            API响应内容
        """
        if not self.api_key:
            raise Exception("API密钥未配置")

        url = f"{self.api_base}chat/completions"

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        payload = {
            "model": self.model,
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "temperature": temperature,
            "max_tokens": 2000
        }

        response = requests.post(url, headers=headers, json=payload, timeout=30)
        response.raise_for_status()

        result = response.json()
        content = result['choices'][0]['message']['content']

        # 清理可能的markdown代码块标记
        if content.startswith('```'):
            # 找到第一行和最后一行之间的内容
            lines = content.split('\n')
            if len(lines) > 1:
                # 去掉第一行（```json）和最后一行（```）
                if lines[-1].strip() == '```':
                    content = '\n'.join(lines[1:-1])
                else:
                    content = '\n'.join(lines[1:])
            else:
                content = content.strip('```json').strip('```').strip()

        return content

    def _mock_generate_inspiration(self, prompt: str, context: str, style: str = "balanced") -> str:
        """
        模拟生成灵感（用于测试）

        根据风格生成不同类型的模拟灵感
        """
        if style == 'creative':
            templates = [
                {
                    "title": f"异想天开的{prompt}",
                    "description": f"突破常规思维的{prompt}创意，融合未来科技与艺术元素，创造全新的体验维度。{context}",
                    "suggestions": ["尝试跨界融合", "引入科幻元素", "挑战传统认知"]
                },
                {
                    "title": f"颠覆性的{prompt}",
                    "description": f"从全新角度审视{prompt}，提出改变游戏规则的创新方案，突破现有框架。",
                    "suggestions": ["重构底层逻辑", "寻找替代方案", "设计新范式"]
                },
                {
                    "title": f"梦境般的{prompt}",
                    "description": f"将潜意识中的{prompt}想法具象化，创造超越现实的艺术表现形式。",
                    "suggestions": ["记录梦境灵感", "联想思维发散", "视觉化呈现"]
                }
            ]
        elif style == 'practical':
            templates = [
                {
                    "title": f"高效实施{prompt}",
                    "description": f"提供一套完整、可执行的{prompt}解决方案，包含详细的实施步骤和资源配置建议。",
                    "suggestions": ["制定详细计划", "准备所需资源", "设定检查点"]
                },
                {
                    "title": f"低成本实现{prompt}",
                    "description": f"在有限资源下实现{prompt}目标，最大化性价比，确保效果与成本的平衡。",
                    "suggestions": ["利用现有资源", "分阶段投入", "寻找替代方案"]
                },
                {
                    "title": f"快速验证{prompt}",
                    "description": f"设计最小可行方案，快速验证{prompt}的可行性，降低试错成本。",
                    "suggestions": ["先做原型", "小范围测试", "收集反馈迭代"]
                }
            ]
        else:  # balanced
            templates = [
                {
                    "title": f"创新的{prompt}方案",
                    "description": f"结合创新思维与实用方法，为{prompt}提供平衡的解决方案。{context}",
                    "suggestions": ["平衡创意与执行", "分步骤推进", "灵活调整策略"]
                },
                {
                    "title": f"实用的{prompt}实践",
                    "description": f"聚焦{prompt}的实际应用，提供可操作的建议和具体的实施路径。",
                    "suggestions": ["明确具体目标", "准备执行工具", "跟踪执行进度"]
                },
                {
                    "title": f"多元视角的{prompt}",
                    "description": f"从多个角度思考{prompt}，提供不同层次的解决方案和创意想法。",
                    "suggestions": ["多角度分析", "寻求他人意见", "整合不同观点"]
                }
            ]

        return json.dumps(templates, ensure_ascii=False, indent=2)

    def _mock_optimize_prompt(self, original_prompt: str) -> str:
        """
        模拟优化提示词
        """
        return f"""
优化后的提示词：

目标：{original_prompt}

背景：这是一个创意生成任务，需要提供具体、可行的灵感建议。

要求：
1. 提供3-5个不同角度的创意灵感
2. 每个灵感包含：简洁标题、详细描述、实施建议
3. 确保建议具有可操作性
4. 平衡创意与实用性

输出格式：JSON数组，每个元素包含title、description、suggestions字段
        """.strip()

    # ==================== 场景1：AI单条灵感总结 ====================

    def summarize_transcription(self, transcription: str) -> str:
        """
        语音转写后自动触发AI总结

        Args:
            transcription: 语音转写后的完整文本

        Returns:
            AI总结后的灵感文本，1-3句话
        """
        # 异常处理：空文本或无效内容
        if not transcription or transcription.strip() == "":
            return "未识别到有效灵感，请重新录入"

        # 检查是否仅包含无意义词汇
        meaningless_patterns = ['嗯', '啊', '哦', '对', '就是这样', '随便说说', '那个']
        cleaned_text = transcription.strip()
        if len(cleaned_text) < 5 or all(c in meaningless_patterns for c in cleaned_text):
            return "未识别到有效灵感内容，请重新录入或补充细节"

        prompt = f"""你现在是一个个人专属的灵感总结助手，仅为我个人服务，核心任务是总结我输入的灵感文本，要求如下：
1. 仅基于我提供的转写文本进行总结，不添加任何你自身的观点、补充信息，不偏离我的原始意图；
2. 去除文本中的语气词（如嗯、哦、对、就是这样）、口误、重复表述，保留核心灵感信息；
3. 总结长度控制在1-3句话，语言简洁、直白，贴合口语化表述，不使用过于书面化的词汇；
4. 若文本包含多个独立灵感，需按序号分别总结每个灵感的核心；
5. 若文本表述模糊（无法明确灵感具体内容），直接总结模糊的核心，不强行补充细节；
6. 若转写文本存在明显口误、语句不通顺，先修正语句不通顺的部分（不改变原意），再按要求进行总结。

额外要求：
- 所有输出均使用中文，不使用英文、符号（除序号、标点外）
- 语气亲切、简洁，贴合个人专属助手定位，不使用官方化、生硬表述
- 不包含任何与"个人使用"无关的内容（如广告、社交建议、商业化方向等）

现在请总结以下灵感文本：
{transcription}

请直接返回总结内容，不要其他解释。"""

        try:
            result = self._call_api(prompt, temperature=0.5)
            return result.strip()
        except Exception as e:
            print(f"⚠️ AI总结失败，使用基础处理: {e}")
            # 基础处理：去除重复和语气词
            return self._basic_clean_text(transcription)

    def _basic_clean_text(self, text: str) -> str:
        """基础文本清理（AI失败时的备用方案）"""
        import re
        # 去除重复标点和语气词
        text = re.sub(r'[嗯啊哦对吧嘛呢了]', '', text)
        text = re.sub(r'[，。！？。]{2,}', '。', text)
        # 取前100字符
        return text[:100] + "..." if len(text) > 100 else text

    # ==================== 场景2：定期灵感汇总 ====================

    def generate_periodic_summary(self, inspirations_data: str, period: str) -> str:
        """
        定期灵感汇总

        Args:
            inspirations_data: 灵感数据列表，格式："1. 单条总结：XXX，录入时间：X月X日；2. ..."
            period: 周期时间，格式："X月X日-X月X日"

        Returns:
            汇总报告，500字以内
        """
        # 异常处理
        if not inspirations_data or inspirations_data.strip() == "":
            return "本周期未录入任何灵感，期待你的下一个精彩想法～"

        prompt = f"""你现在是一个个人专属的灵感汇总助手，仅为我个人服务，核心任务是对我指定周期内的灵感进行分类汇总，要求如下：
1. 汇总基于我提供的灵感数据列表（每条数据包含：单条灵感总结、录入时间），不添加任何额外信息，不偏离灵感原意；
2. 汇总报告需包含3个部分：
   ① 汇总概述：明确周期时间、灵感总数、整体核心方向（1-2句话）
   ② 灵感分类汇总：按灵感类型自动分类（仅分工作、生活、创意、工具、其他5类，无法明确分类则归为其他），每类标注灵感数量，简要说明该类灵感的核心内容（基于单条总结提炼，不堆砌）
   ③ 高频灵感亮点：若有出现2次及以上的高频灵感方向（同一分类或同一核心主题），提炼该方向及出现次数，无高频则不写此部分
3. 语言简洁、有条理，不使用复杂词汇，贴合个人回顾场景，汇总报告总长度不超过500字；
4. 若输入文本存在明显口误、语句不通顺，先修正语句不通顺的部分（不改变原意），再按要求进行汇总。

额外要求：
- 所有输出均使用中文，不使用英文、符号（除序号、标点外）
- 语气亲切、简洁，贴合个人专属助手定位，不使用官方化、生硬表述
- 不包含任何与"个人使用"无关的内容

现在请基于以下信息，生成周期灵感汇总报告：
周期时间：{period}
灵感数据列表：{inspirations_data}

请直接返回汇总报告，不要其他解释。"""

        try:
            result = self._call_api(prompt, temperature=0.6)
            return result.strip()
        except Exception as e:
            print(f"⚠️ 汇总报告生成失败: {e}")
            return f"周期{period}汇总报告生成失败，请稍后重试。"

    # ==================== 场景3：AI个性化建议 ====================

    def generate_suggestions(self, content: str, mode: str = 'single') -> list:
        """
        AI个性化建议

        Args:
            content: 单条灵感总结 或 汇总报告
            mode: 'single' - 基于单条灵感，'periodic' - 基于汇总报告

        Returns:
            建议列表，2-4条，每条1-2句话
        """
        # 异常处理
        if not content or content.strip() == "":
            return ["未识别到有效灵感内容，无法生成建议"]

        meaningless_patterns = ['嗯', '啊', '哦', '对', '就是这样', '随便说说']
        if all(c in meaningless_patterns for c in content.strip()):
            return ["未识别到有效灵感内容，无法生成建议"]

        if mode == 'single':
            prompt = f"""你现在是一个个人专属的灵感建议助手，仅为我个人服务，核心任务是基于我提供的单条灵感总结，给出个性化、可落地的延伸建议，要求如下：
1. 建议仅围绕单条灵感总结的核心内容，不添加任何无关信息，不偏离我的灵感原意；
2. 建议需个性化、可落地，给出具体可操作的方向，不使用空洞、通用的表述（不出现"分享给他人""商业化"等与个人使用无关的内容）；
3. 若灵感总结表述模糊（无法明确具体内容），建议以引导细化为主，提示我补充关键信息；
4. 若灵感无明确延伸空间，建议简洁实用，不强行输出无效内容；
5. 建议数量控制在2-4条，每条1-2句话，语言亲切、直白，贴合个人助手语气，不使用复杂书面语；
6. 若输入文本存在明显口误、语句不通顺，先修正语句不通顺的部分（不改变原意），再按要求生成建议。

额外要求：
- 所有输出均使用中文，不使用英文、符号（除序号、标点外）
- 不包含任何与"个人使用"无关的内容（如广告、社交建议、商业化方向等）

现在请基于以下单条灵感总结，生成个性化建议：
{content}

请以JSON数组格式返回建议列表，每条建议为一个字符串。"""

        else:  # periodic mode
            prompt = f"""你现在是一个个人专属的灵感建议助手，仅为我个人服务，核心任务是基于我提供的周期灵感汇总报告，给出贴合我个人的、可落地的延伸建议，要求如下：
1. 建议仅围绕周期汇总报告中的灵感核心方向、分类内容，不添加任何无关信息，贴合我本周期的灵感侧重点；
2. 建议需个性化、可落地，结合周期内的高频灵感（若有）或核心灵感，给出具体可操作的延伸方向、梳理方法（不出现"分享给他人""商业化"等与个人使用无关的内容）；
3. 可包含"灵感梳理""后续延伸""细节补充"等方向的建议，帮助我更好地复用、激活本周期灵感；
4. 若周期内灵感较少或无明确核心方向，建议以"引导记录"为主（如"后续可重点关注某类灵感，及时记录细节，方便后续汇总"）；
5. 建议数量控制在2-4条，每条1-2句话，语言亲切、直白，贴合个人助手语气，不使用复杂书面语；
6. 若输入文本存在明显口误、语句不通顺，先修正语句不通顺的部分（不改变原意），再按要求生成建议。

额外要求：
- 所有输出均使用中文，不使用英文、符号（除序号、标点外）
- 不包含任何与"个人使用"无关的内容（如广告、社交建议、商业化方向等）

现在请基于以下周期灵感汇总报告，生成个性化建议：
{content}

请以JSON数组格式返回建议列表，每条建议为一个字符串。"""

        try:
            result = self._call_api(prompt, temperature=0.7)
            # 尝试解析JSON
            import json
            suggestions = json.loads(result)
            if isinstance(suggestions, list):
                return suggestions[:4]  # 最多返回4条
            return ["生成建议失败，请稍后重试"]
        except:
            # 如果不是JSON格式，尝试提取文本
            lines = result.strip().split('\n')
            cleaned = [line.strip() for line in lines if line.strip() and not line.startswith('请')]
            return cleaned[:4] if cleaned else ["暂时无法生成建议，请稍后重试"]


if __name__ == "__main__":
    # 测试代码
    config = {
        "models": [{
            "title": "Zhipu GLM-4",
            "model": "glm-4",
            "apiBase": "https://open.bigmodel.cn/api/paas/v4/",
            "apiKey": "4ec451414f494fbeaf9c109783b42401.0ClNeTox0ShtB1I2",
            "provider": "openai",
            "contextLength": 128000
        }]
    }

    ai_service = AIService(config)

    # 测试生成灵感
    print("=== 测试生成灵感 ===")
    result = ai_service.generate_inspiration("智能家居", style="balanced")
    print(result)
    print()

    # 测试优化提示词
    print("=== 测试优化提示词 ===")
    optimized = ai_service.optimize_prompt("做一个app")
    print(optimized)
