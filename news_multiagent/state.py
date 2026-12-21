from typing import Any, Annotated
from pydantic import BaseModel, ConfigDict
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages

class NewsState(BaseModel):
    """뉴스 처리 상태를 관리하는 데이터 모델"""
    #pydantic이 모르는 타입 허용
    model_config = ConfigDict(arbitrary_types_allowed=True)
    #대화 히스토리 저장
    messages: Annotated[list[BaseMessage], add_messages] = []
    # RSS 피드에서 가져온 뉴스 DATA
    raw_news: list[dict[str, Any]] = []
    #AI 요약 뉴스 저장
    summarized_news: list[dict[str, Any]] = []
    #카테고리별 뉴스 저장
    categorized_news: dict[str, list[dict[str, Any]]] = {}
    #리포트를 문자열로 저장
    final_report: str = ""
    #error
    error_log: list[str] = []
    