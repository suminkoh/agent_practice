#랭그래프 워크플로, 4개의 에이전트가 협업하는 뉴스 처리 파이프라인 구축

from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, END

from state import NewsState
from agents.collector import RSSCollectorAgent
from agents.summarizer import NewsSummarizerAgent
from agents.organizer import NewsOrganizerAgent
from agents.reporter import ReportGeneratorAgent

def create_news_workflow(llm: ChatOpenAI = None) -> StateGraph:
    """뉴스 처리 워크플로 생성 - RSS 수집 -> AI 요약 -> 카테고리 분류 -> 보고서 생성"""

    #각 작업 담당 에이전트 인스턴스 생성
    collector = RSSCollectorAgent()
    summarizer = NewsSummarizerAgent(llm)
    organizer = NewsOrganizerAgent(llm)
    reporter = ReportGeneratorAgent(llm)

    workflow = StateGraph(NewsState) #NewsState를 공유 상태로 사용하는 워크플로 그래프

    #각 에이전트의 메서드를 워크플로 노드로 등록
    workflow.add_node("collect", collector.collect_rss)
    workflow.add_node("summarize", summarizer.summarize_news)
    workflow.add_node("organize", organizer.organize_news)
    workflow.add_node("report", reporter.generate_report)

    #워크플로 실행 순서 정의
    workflow.set_entry_point("collect") #시작점
    workflow.add_edge("collect", "summarize")
    workflow.add_edge("summarize", "organize")
    workflow.add_edge("organize", "report")
    workflow.add_edge("report", END)

    return workflow.compile()
