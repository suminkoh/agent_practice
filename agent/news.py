from agents import Agent, Runner, function_tool
from langchain_tavily import TavilySearch
from dotenv import load_dotenv

load_dotenv()

@function_tool()
def news_search(query: str) -> str:
    """tavily를 사용한 뉴스 검색 핸들러 함수"""
    try:
        search = TavilySearch(max_results=5, search_depth="basic", topic="news")
        results = search.invoke({"query": query})["results"]

        if results:
            return f" '{query}' 검색 결과:\n{results}"
        else:
            return "검색 결과가 없습니다."
    except Exception as e:
        return f"검색 중 오류가 발생했습니다: {str(e)}"

news_agent = Agent(
    name="NewsSearchAgent",
    model="gpt-5-mini",
    instructions=(
        "당신은 한국어 뉴스 리포터입니다."
        "tavily를 사용해 2026-12-08자 뉴스를 검색하고,"
        "3개의 기사 URL을 함께 알려주세요."
    ),
    tools=[news_search],
)

if __name__=="__main__":
    print("뉴스 검색 에이전트를 시작합니다.")

    result = Runner.run_sync(
        starting_agent=news_agent,
        input="최신 기술 뉴스 검색해주세요.",
    )
    print(result.final_output)