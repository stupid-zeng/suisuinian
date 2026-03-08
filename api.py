"""
碎碎念 - FastAPI 服务
为 Flutter 移动应用提供 API 接口
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root / 'src'))

from services.ai_service import AIService
from services.inspiration_service import InspirationService
from utils.config_loader import ConfigLoader

# ==================== 初始化 ====================

app = FastAPI(title="碎碎念 API", version="1.0.0")

# 允许跨域（Flutter 调用需要）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 加载配置和服务
try:
    config = ConfigLoader.load_config()
    ai_service = AIService(config)
    inspiration_service = InspirationService()
except Exception as e:
    print(f"⚠️ 服务初始化失败: {e}")

# ==================== 数据模型 ====================

class SummarizeRequest(BaseModel):
    text: str

class SummarizeResponse(BaseModel):
    summary: str

class InspirationCreate(BaseModel):
    title: str
    description: str
    category: str = "其他"
    suggestions: List[str] = []

class InspirationData(BaseModel):
    id: str
    title: str
    description: str
    category: str
    suggestions: List[str]
    created_at: str

class SuggestionsRequest(BaseModel):
    content: str
    mode: str = "single"

class SummaryReportRequest(BaseModel):
    data: str
    period: str

# ==================== 健康检查 ====================

@app.get("/")
async def root():
    return {"status": "running", "service": "碎碎念 API"}

@app.get("/health")
async def health():
    return {"status": "ok"}

# ==================== AI 接口 ====================

@app.post("/api/summarize", response_model=SummarizeResponse)
async def summarize(request: SummarizeRequest):
    """AI 总结语音转写"""
    try:
        summary = ai_service.summarize_transcription(request.text)
        return {"summary": summary}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/suggestions", response_model=List[str])
async def get_suggestions(request: SuggestionsRequest):
    """获取 AI 建议"""
    try:
        suggestions = ai_service.generate_suggestions(request.content, request.mode)
        return suggestions
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/generate_summary", response_model=dict)
async def generate_summary(request: SummaryReportRequest):
    """生成汇总报告"""
    try:
        report = ai_service.generate_periodic_summary(request.data, request.period)
        return {"report": report}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ==================== 灵感接口 ====================

@app.get("/api/inspirations", response_model=List[InspirationData])
async def get_inspirations():
    """获取所有灵感"""
    try:
        inspirations = inspiration_service.get_all_inspirations()
        return inspirations
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/inspirations", response_model=dict)
async def create_inspiration(inspiration: InspirationCreate):
    """创建新灵感"""
    try:
        insp_id = inspiration_service.add_inspiration(
            title=inspiration.title,
            description=inspiration.description,
            category=inspiration.category,
            suggestions=inspiration.suggestions
        )
        return {"id": insp_id, "status": "created"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/inspirations/{insp_id}")
async def delete_inspiration(insp_id: str):
    """删除灵感"""
    try:
        inspiration_service.delete_inspiration(insp_id)
        return {"status": "deleted"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ==================== 运行配置 ====================

if __name__ == "__main__":
    import uvicorn
    print("🚀 启动碎碎念 API 服务...")
    print("📡 服务地址: http://0.0.0.0:8000")
    print("📚 API 文档: http://0.0.0.0:8000/docs")
    uvicorn.run(app, host="0.0.0.0", port=8000)
