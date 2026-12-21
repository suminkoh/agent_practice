from langchain_tavily import TavilySearch
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate

from dotenv import load_dotenv

load_dotenv()

#리얼타임웹 rag
class RealtimeWebRAG:
    """실시간 웹 검색을 활용하는 RAG"""

    def __init__(self):
        self.search = TavilySearch(
            max_results=5,
            search_depth="basic"
        )
        self.llm = ChatOpenAI(model="gpt-5-mini")

        message = """웹에서 검색한 최신 정보를 바탕으로 3줄 내외로 답변하세요.
        검색결과: {search_results}
        질문: {question}
        
        중요: 검색 결과에 있는 정보만 사용하여 답변하세요.
        답변:"""

        self.qa_prompt = ChatPromptTemplate.from_messages([
           ("human", message) 
        ])
        
    def answer(self, question):
        """실시간 검색 후 답변 생성"""

        print(f"검색중: {question}")
        search_results = self.search.invoke({"query": question})
    

        qa_chain = self.qa_prompt | self.llm
        answer = qa_chain.invoke({"search_results": search_results, 
                                  "question": question})
        return answer

web_rag = RealtimeWebRAG()

questions = ["오늘 주요 뉴스는?", "오늘 야구 순위는?", "최신 AI 기술 동향은?"]

for q in questions:
    print(f"\n질문: {q}")
    answer = web_rag.answer(q)
    print(f"답변: {answer.content}\n")