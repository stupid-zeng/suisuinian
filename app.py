"""
Streamlit 版本的碎碎念应用
可以直接部署到云端，手机浏览器访问
"""

import streamlit as st
import sys
from pathlib import Path
import json

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root / 'src'))

# 导入服务
from services.ai_service import AIService
from services.inspiration_service import InspirationService
from services.analysis_service import AnalysisService
from services.monthly_report_service import MonthlyReportService
from utils.config_loader import ConfigLoader
from datetime import datetime

# ==================== 页面配置 ====================

st.set_page_config(
    page_title="✨ 碎碎念",
    page_icon="💡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==================== 初始化服务 ====================

@st.cache_resource
def init_services():
    config = ConfigLoader.load_config()
    ai_service = AIService(config)
    inspiration_service = InspirationService()
    analysis_service = AnalysisService()
    monthly_report_service = MonthlyReportService(analysis_service)
    return config, ai_service, inspiration_service, analysis_service, monthly_report_service

config, ai_service, inspiration_service, analysis_service, monthly_report_service = init_services()

# ==================== 自定义样式 ====================

def set_custom_style():
    st.markdown("""
    <style>
    .main-title {
        font-size: 2.5em !important;
        font-weight: 700;
        text-align: center;
        background: linear-gradient(135deg, #6366f1, #8b5cf6, #ec4899);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        padding: 20px 0;
        margin-bottom: 10px;
    }
    .inspiration-card {
        background: rgba(255,255,255,0.08);
        border: 1px solid rgba(255,255,255,0.1);
        border-radius: 12px;
        padding: 20px;
        margin-bottom: 15px;
        transition: all 0.3s ease;
    }
    .inspiration-card:hover {
        background: rgba(255,255,255,0.12);
        transform: translateY(-2px);
    }
    .type-badge {
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.75em;
        font-weight: 600;
        text-transform: uppercase;
    }
    .type-creative { background: linear-gradient(135deg, #ec4899, #8b5cf6); }
    .type-practical { background: linear-gradient(135deg, #06b6d4, #6366f1); }
    .type-mixed { background: linear-gradient(135deg, #6366f1, #8b5cf6); }
    .feasibility-badge {
        display: inline-flex;
        align-items: center;
        gap: 5px;
        font-size: 0.85em;
        color: #a0a0a0;
        margin-left: auto;
    }
    .feasibility-dot {
        width: 8px;
        height: 8px;
        border-radius: 50%;
    }
    .feasibility-easy { background: #10b981; }
    .feasibility-medium { background: #f59e0b; }
    .feasibility-hard { background: #ef4444; }
    .suggestion-tag {
        background: rgba(99, 102, 241, 0.15);
        color: #06b6d4;
        padding: 6px 12px;
        border-radius: 8px;
        font-size: 0.85em;
        border: 1px solid rgba(6, 182, 212, 0.3);
        margin: 5px;
    }
    .stat-card {
        background: rgba(0,0,0,0.2);
        border: 1px solid rgba(255,255,255,0.1);
        border-radius: 12px;
        padding: 20px;
        text-align: center;
    }
    .stat-value {
        font-size: 2em;
        font-weight: 700;
        background: linear-gradient(135deg, #6366f1, #06b6d4);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }
    .suggestion-box {
        background: rgba(99, 102, 241, 0.1);
        border: 1px solid rgba(99, 102, 241, 0.3);
        border-radius: 12px;
        padding: 20px;
        margin-top: 20px;
    }
    </style>
    """, unsafe_allow_html=True)

# ==================== 页面导航 ====================

PAGES = ["🎙️ 语音记录", "💡 灵感管理", "📊 汇总报告", "💡 AI建议", "🔍 相似分析"]

def main():
    set_custom_style()

    # 侧边栏页面选择
    with st.sidebar:
        st.markdown("### ✨ 碎碎念")
        st.markdown("---")

        page = st.radio("选择页面", PAGES, label_visibility="collapsed")

    # 根据选择显示不同页面
    if page == "🎙️ 语音记录":
        show_voice_record_page()
    elif page == "💡 灵感管理":
        show_inspirations_page()
    elif page == "📊 汇总报告":
        show_summary_report_page()
    elif page == "💡 AI建议":
        show_ai_suggestions_page()
    elif page == "🔍 相似分析":
        show_similarity_page()


# ==================== 生成灵感页面 ====================

def show_generate_page():
    st.markdown('<div class="main-title">💡 灵感生成器</div>', unsafe_allow_html=True)

    with st.container():
        # 输入区域
        prompt = st.text_area(
            "输入你的想法...",
            placeholder="例如：我想开发一个帮助人们管理时间的小程序，有什么好点子？",
            height=120
        )

        col1, col2 = st.columns([1, 1])

        with col1:
            style = st.selectbox(
                "🎨 创意风格",
                options=["🚀 天马行空", "⚖️ 平衡", "🔧 可实操"],
                index=1
            )

        with col2:
            num_results = st.selectbox(
                "📊 生成数量",
                options=[3, 5, 7],
                index=0
            )

        if st.button("✨ 生成灵感", use_container_width=True, type="primary"):
            with st.spinner("AI 正在思考中..."):
                try:
                    style_map = {"🚀 天马行空": "creative", "⚖️ 平衡": "balanced", "🔧 可实操": "practical"}
                    style_key = style_map[style]

                    result = ai_service.generate_inspiration(prompt, "", style=style_key, num_results=num_results)
                    inspirations = json.loads(result)

                    # 保存灵感
                    saved_inspirations = []
                    for inspiration in inspirations:
                        inspiration_id = inspiration_service.add_inspiration(
                            title=inspiration.get('title', ''),
                            description=inspiration.get('description', ''),
                            suggestions=inspiration.get('suggestions', [])
                        )
                        temp = {**inspiration, 'id': inspiration_id}

                        # 分析灵感
                        type_result = analysis_service.classify_inspiration_type(temp)
                        feasibility_result = analysis_service.assess_feasibility(temp)

                        saved_inspirations.append({
                            **temp,
                            'type': type_result['type'],
                            'feasibility': feasibility_result['difficulty']
                        })

                    st.success(f"✅ 成功生成 {len(saved_inspirations)} 个灵感！")

                    # 显示结果
                    display_inspirations(saved_inspirations)

                except Exception as e:
                    st.error(f"❌ 生成失败：{str(e)}")


def display_inspirations(inspirations):
    """显示灵感卡片"""
    # 分类颜色映射
    category_colors = {
        '工作': 'linear-gradient(135deg, #3b82f6, #6366f1)',
        '生活': 'linear-gradient(135deg, #ec4899, #8b5cf6)',
        '创意': 'linear-gradient(135deg, #f59e0b, #ef4444)',
        '工具': 'linear-gradient(135deg, #06b6d4, #3b82f6)',
        '其他': 'linear-gradient(135deg, #6b7280, #9ca3af)'
    }

    for insp in inspirations:
        category = insp.get('category', '其他')
        category_color = category_colors.get(category, category_colors['其他'])

        st.markdown(f"""
        <div class="inspiration-card">
            <div style="display: flex; justify-content: space-between; margin-bottom: 10px;">
                <span class="type-badge" style="background: {category_color};">{category}</span>
                <span style="color: #888; font-size: 0.85em;">
                    {insp.get('created_at', '')[:10]}
                </span>
            </div>
            <h3 style="margin: 0 0 10px 0;">{insp.get('title', '')}</h3>
            <p style="color: #a0a0a0; line-height: 1.6; margin: 0;">{insp.get('description', '')}</p>
            {display_suggestions(insp.get('suggestions', []))}
        </div>
        """, unsafe_allow_html=True)


def display_suggestions(suggestions):
    """显示建议标签"""
    if not suggestions:
        return ""

    tags_html = " ".join([f'<span class="suggestion-tag">{s}</span>' for s in suggestions])
    return f'<div style="display: flex; flex-wrap: wrap; gap: 8px; margin-top: 10px;">{tags_html}</div>'


# ==================== 我的灵感页面 ====================

def show_inspirations_page():
    st.markdown('<div class="main-title">📝 灵感管理</div>', unsafe_allow_html=True)

    # 筛选选项
    with st.container():
        col1, col2 = st.columns([1, 1])

        with col1:
            filter_category = st.selectbox("📁 按分类筛选", ["全部", "工作", "生活", "创意", "工具", "其他"])

        with col2:
            search_keyword = st.text_input("🔍 搜索灵感", placeholder="输入关键词搜索...")

    # 加载灵感
    inspirations = inspiration_service.get_all_inspirations()

    # 应用分类筛选
    if filter_category != "全部":
        inspirations = [i for i in inspirations if i.get('category') == filter_category]

    # 应用搜索
    if search_keyword:
        keyword = search_keyword.lower()
        inspirations = [
            i for i in inspirations
            if keyword in i.get('title', '').lower()
            or keyword in i.get('description', '').lower()
        ]

    if not inspirations:
        st.info("📭 暂无符合条件的灵感")
    else:
        st.markdown(f"**共 {len(inspirations)} 个灵感**")

        display_inspirations(inspirations)


# ==================== 月度汇总页面 ====================

def show_monthly_report_page():
    st.markdown('<div class="main-title">📊 月度汇总报告</div>', unsafe_allow_html=True)

    # 月份选择
    now = datetime.now()
    months = []
    for i in range(6):
        month = now.month - i
        if month <= 0:
            month += 12
            year = now.year - 1
        else:
            year = now.year
        months.append((year, month))

    with st.container():
        selected = st.selectbox(
            "选择月份",
            options=[f"{y}年{m}月" for y, m in months],
            index=0
        )

        year, month = months[selected[0]]

    # 生成报告
    inspirations = inspiration_service.get_all_inspirations()
    report = monthly_report_service.generate_monthly_report(inspirations, year, month)

    # 显示统计
    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-value">{report['summary']['total_inspirations']}</div>
            <div style="color: #a0a0a0; font-size: 0.9em; margin-top: 5px;">灵感总数</div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-value">{report['summary']['days_active']}</div>
            <div style="color: #a0a0a0; font-size: 0.9em; margin-top: 5px;">活跃天数</div>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-value">{round(report['summary']['avg_per_day'], 1)}</div>
            <div style="color: #a0a0a0; font-size: 0.9em; margin-top: 5px;">日均灵感</div>
        </div>
        """, unsafe_allow_html=True)

    # 显示类型分布
    st.markdown("### 🎭 灵感类型分布")
    type_dist = report.get('type_distribution', {}).get('distribution', [])
    for item in type_dist:
        type_map = {'creative': '天马行空', 'practical': '可实操', 'mixed': '创意+实践'}
        label = type_map.get(item['type'], item['type'])
        st.metric(label=label, value=item['count'])

    # 显示 AI 建议
    if report.get('ai_suggestions'):
        st.markdown("### 🤖 AI 智能建议")
        for suggestion in report['ai_suggestions']:
            st.markdown(f"- {suggestion}")


# ==================== 语音记录页面 ====================

def show_voice_record_page():
    st.markdown('<div class="main-title">🎙️ 语音记录</div>', unsafe_allow_html=True)

    st.markdown("""
    <div style="background: rgba(99, 102, 241, 0.1); border: 1px solid rgba(99, 102, 241, 0.3); border-radius: 12px; padding: 20px; margin-bottom: 20px;">
        <h4 style="margin: 0 0 10px 0;">📌 使用说明</h4>
        <ul style="margin: 0; padding-left: 20px; color: #a0a0a0;">
            <li>点击"开始录音"按钮开始语音输入</li>
            <li>说出你的灵感想法，系统会自动转写</li>
            <li>转写完成后，AI会自动生成简洁总结</li>
            <li>保存灵感后，可在"灵感管理"中查看</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)

    # 分类选择
    category = st.selectbox(
        "选择灵感分类",
        options=['工作', '生活', '创意', '工具', '其他'],
        index=4
    )

    col1, col2 = st.columns([1, 1])

    with col1:
        # 录音状态
        if 'recording' not in st.session_state:
            st.session_state.recording = False
        if 'transcription' not in st.session_state:
            st.session_state.transcription = ""
        if 'summary' not in st.session_state:
            st.session_state.summary = ""

        if st.button("🎙️ 开始录音", key="start_record", use_container_width=True):
            st.session_state.recording = True
            st.rerun()

        if st.button("⏹️ 停止录音", key="stop_record", use_container_width=True):
            st.session_state.recording = False
            st.rerun()

    with col2:
        if st.button("🔄 重新录音", use_container_width=True):
            st.session_state.transcription = ""
            st.session_state.summary = ""
            st.rerun()

    # 录音状态显示
    if st.session_state.recording:
        st.markdown("""
        <div style="background: rgba(239, 68, 68, 0.1); border: 1px solid rgba(239, 68, 68, 0.3); border-radius: 8px; padding: 15px; text-align: center;">
            <span style="color: #ef4444; font-weight: bold;">🔴 正在录音中...</span>
        </div>
        """, unsafe_allow_html=True)

        # 使用st.components.v1.html实现Web Speech API
        st.markdown("""
        <div style="padding: 10px; background: rgba(99, 102, 241, 0.05); border-radius: 8px;">
            <p style="color: #a0a0a0; margin: 0;">🎤 请开始说话，你的声音会被实时转写...</p>
        </div>
        """, unsafe_allow_html=True)

    # 显示转写结果
    if st.session_state.transcription:
        st.markdown("### 📝 转写结果")
        st.text_area(
            "原始转写",
            value=st.session_state.transcription,
            height=150,
            key="transcription_display",
            disabled=True
        )

    # AI总结
    if st.session_state.summary:
        st.markdown("### ✨ AI总结")
        st.markdown(f"""
        <div class="suggestion-box">
            {st.session_state.summary}
        </div>
        """, unsafe_allow_html=True)

        # 保存按钮
        if st.button("💾 保存灵感", use_container_width=True, type="primary"):
            try:
                inspiration_service.add_from_transcription(
                    st.session_state.transcription,
                    st.session_state.summary,
                    category
                )
                st.success("✅ 灵感保存成功！")
                st.session_state.transcription = ""
                st.session_state.summary = ""
                st.rerun()
            except Exception as e:
                st.error(f"❌ 保存失败：{e}")

    # 手动输入转写（模拟）
    st.markdown("---")
    st.markdown("### ⌨️ 手动输入（测试用）")
    manual_transcription = st.text_area(
        "或手动输入灵感文本",
        placeholder="在这里输入你的灵感...",
        height=100
    )

    if st.button("✨ 生成总结", key="manual_summarize"):
        if manual_transcription:
            with st.spinner("AI正在总结..."):
                try:
                    summary = ai_service.summarize_transcription(manual_transcription)
                    st.session_state.transcription = manual_transcription
                    st.session_state.summary = summary
                    st.rerun()
                except Exception as e:
                    st.error(f"❌ 总结失败：{e}")


# ==================== 汇总报告页面 ====================

def show_summary_report_page():
    st.markdown('<div class="main-title">📊 汇总报告</div>', unsafe_allow_html=True)

    # 报告类型选择
    report_type = st.selectbox(
        "选择报告类型",
        options=["周度汇总", "月度汇总"],
        index=0
    )

    # 日期范围选择
    col1, col2 = st.columns(2)

    with col1:
        if report_type == "周度汇总":
            # 默认本周
            from datetime import datetime, timedelta
            today = datetime.now().date()
            weekday = today.weekday()
            start_date = today - timedelta(days=weekday)
            end_date = today

            start_date_input = st.date_input(
                "开始日期",
                value=start_date,
                key="summary_start_date"
            )
            end_date_input = st.date_input(
                "结束日期",
                value=end_date,
                key="summary_end_date"
            )
        else:
            # 默认本月
            from datetime import datetime
            today = datetime.now().date()
            first_day = today.replace(day=1)
            last_day = (first_day.replace(month=first_day.month + 1, day=1) if first_day.month < 12
                       else first_day.replace(year=first_day.year + 1, month=1, day=1)) - timedelta(days=1)

            start_date_input = st.date_input(
                "开始日期",
                value=first_day,
                key="summary_start_date"
            )
            end_date_input = st.date_input(
                "结束日期",
                value=last_day,
                key="summary_end_date"
            )

    with col2:
        st.markdown("<br>", unsafe_allow_html=True)
        generate_btn = st.button("📊 生成汇总报告", use_container_width=True, type="primary")

    if generate_btn:
        with st.spinner("AI正在生成汇总报告..."):
            try:
                from datetime import timedelta

                start_str = start_date_input.strftime('%Y-%m-%d')
                end_str = end_date_input.strftime('%Y-%m-%d')

                # 获取周期内的灵感
                inspirations = inspiration_service.get_by_date_range(start_str, end_str)

                if not inspirations:
                    st.info("📭 本周期未录入任何灵感，期待你的下一个精彩想法～")
                    return

                # 格式化灵感数据
                formatted_data = ""
                for i, insp in enumerate(inspirations, 1):
                    created_at = insp.get('created_at', '')
                    if created_at:
                        date_part = created_at.split('T')[0]
                        y, m, d = map(int, date_part.split('-'))
                        date_str = f"{m}月{d}日"
                    else:
                        date_str = "未知日期"

                    summary = insp.get('title', insp.get('description', ''))[:100]
                    formatted_data += f"{i}. 单条总结：{summary}，录入时间：{date_str}；"

                # 格式化周期
                def format_date(d):
                    return f"{d.month}月{d.day}日"
                period = f"{format_date(start_date_input)}-{format_date(end_date_input)}"

                # 调用AI生成汇总
                report = ai_service.generate_periodic_summary(formatted_data, period)

                # 显示汇总报告
                st.markdown("### 📋 汇总报告")
                st.markdown(f"""
                <div class="suggestion-box">
                    <pre style="white-space: pre-wrap; font-family: inherit;">{report}</pre>
                </div>
                """, unsafe_allow_html=True)

                # 保存报告按钮
                if st.button("💾 保存报告", key="save_report"):
                    reports_dir = Path("data/reports")
                    reports_dir.mkdir(parents=True, exist_ok=True)
                    filename = f"{report_type}_{start_str}.txt"
                    filepath = reports_dir / filename

                    with open(filepath, 'w', encoding='utf-8') as f:
                        f.write(f"生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                        f.write(f"类型：{report_type}\n")
                        f.write(f"周期：{period}\n")
                        f.write("=" * 60 + "\n\n")
                        f.write(report)

                    st.success(f"✅ 报告已保存至：{filepath}")

            except Exception as e:
                st.error(f"❌ 生成失败：{e}")


# ==================== AI建议页面 ====================

def show_ai_suggestions_page():
    st.markdown('<div class="main-title">💡 AI建议</div>', unsafe_allow_html=True)

    # 建议模式选择
    mode = st.selectbox(
        "选择建议模式",
        options=["基于单条灵感", "基于汇总报告"],
        index=0
    )

    if mode == "基于单条灵感":
        # 获取所有灵感
        inspirations = inspiration_service.get_all_inspirations()

        if not inspirations:
            st.info("📭 暂无灵感，请先在语音记录或灵感管理中添加")
            return

        # 灵感选择
        insp_options = [f"{i+1}. {insp.get('title', '无标题')[:50]}"
                      for i, insp in enumerate(inspirations)]
        selected_index = st.selectbox(
            "选择灵感",
            options=range(len(inspirations)),
            format_func=lambda x: insp_options[x]
        )

        selected_insp = inspirations[selected_index]

        # 显示选中的灵感
        st.markdown("### 📝 选中的灵感")
        st.markdown(f"""
        <div class="inspiration-card">
            <h3 style="margin: 0 0 10px 0;">{selected_insp.get('title', '')}</h3>
            <p style="color: #a0a0a0; line-height: 1.6; margin: 0;">{selected_insp.get('description', '')}</p>
            <p style="color: #888; font-size: 0.9em; margin-top: 10px;">
                分类：{selected_insp.get('category', '其他')}
            </p>
        </div>
        """, unsafe_allow_html=True)

        # 生成建议按钮
        if st.button("✨ 生成个性化建议", use_container_width=True, type="primary"):
            with st.spinner("AI正在生成建议..."):
                try:
                    inspiration_text = f"{selected_insp.get('title', '')} {selected_insp.get('description', '')}"
                    suggestions = ai_service.generate_suggestions(inspiration_text, mode='single')

                    st.markdown("### 💡 AI建议")
                    for i, suggestion in enumerate(suggestions, 1):
                        st.markdown(f"""
                        <div class="suggestion-box" style="margin-bottom: 10px;">
                            <strong>{i}.</strong> {suggestion}
                        </div>
                        """, unsafe_allow_html=True)
                except Exception as e:
                    st.error(f"❌ 生成建议失败：{e}")

    else:
        # 基于汇总报告
        st.markdown("""
        <div style="background: rgba(99, 102, 241, 0.1); border: 1px solid rgba(99, 102, 241, 0.3); border-radius: 12px; padding: 20px; margin-bottom: 20px;">
            <h4 style="margin: 0 0 10px 0;">📌 使用说明</h4>
            <p style="color: #a0a0a0; margin: 0;">请先在"汇总报告"页面生成汇总报告，然后复制报告内容到这里，AI会根据报告内容生成个性化建议。</p>
        </div>
        """, unsafe_allow_html=True)

        report_content = st.text_area(
            "粘贴汇总报告内容",
            placeholder="请粘贴汇总报告内容...",
            height=200
        )

        if st.button("✨ 生成建议", use_container_width=True, type="primary"):
            if report_content:
                with st.spinner("AI正在生成建议..."):
                    try:
                        suggestions = ai_service.generate_suggestions(report_content, mode='periodic')

                        st.markdown("### 💡 AI建议")
                        for i, suggestion in enumerate(suggestions, 1):
                            st.markdown(f"""
                            <div class="suggestion-box" style="margin-bottom: 10px;">
                                <strong>{i}.</strong> {suggestion}
                            </div>
                            """, unsafe_allow_html=True)
                    except Exception as e:
                        st.error(f"❌ 生成建议失败：{e}")
            else:
                st.warning("⚠️ 请先粘贴汇总报告内容")


# ==================== 相似分析页面 ====================

def show_similarity_page():
    st.markdown('<div class="main-title">🔍 相似灵感分析</div>', unsafe_allow_html=True)

    with st.container():
        query = st.text_input(
            "输入灵感内容，查找相似的想法...",
            placeholder="例如：开发一个智能家居系统"
        )

        threshold = st.slider("相似度阈值", min_value=0.1, max_value=0.8, value=0.3, step=0.1)

        if st.button("🔍 查找相似灵感", type="primary"):
            all_inspirations = inspiration_service.get_all_inspirations()

            target = {'title': '查询', 'description': query}

            similar = analysis_service.find_similar_inspirations(
                target,
                all_inspirations,
                threshold=threshold,
                max_results=5
            )

            if not similar:
                st.info("📭 未找到相似的灵感")
            else:
                st.markdown(f"**找到 {len(similar)} 个相似灵感**")

                for insp in similar:
                    similarity_pct = int(insp['similarity'] * 100)

                    st.markdown(f"""
                    <div class="inspiration-card">
                        <div style="display: flex; justify-content: space-between; margin-bottom: 10px;">
                            <span class="type-badge type-mixed">相似度 {similarity_pct}%</span>
                        </div>
                        <h3 style="margin: 0 0 10px 0;">{insp.get('title', '')}</h3>
                        <p style="color: #a0a0a0; line-height: 1.6; margin: 0;">{insp.get('description', '')}</p>
                    </div>
                    """, unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("### 💡 使用提示")
    st.markdown("""
    - 输入已有的灵感，系统会找出相似的想法
    - 调整相似度阈值来控制匹配严格程度
    - 可以合并相似的灵感，避免重复
    """)


if __name__ == "__main__":
    main()
