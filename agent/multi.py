import asyncio
from agents import Agent, Runner, WebSearchTool
from dotenv import load_dotenv

load_dotenv()

MODEL = "gpt-6.1-terra"

# 1. 날씨 정보 수집 에이전트
weather_fetcher = Agent(
    name="weather",
    model=MODEL,
    instructions="""
    사용자가 입력한 지역의 오늘 날씨 정보를 검색하세요.
    기온, 강수 확률, 주요 기상 정보를 제공하세요.
    """,
    tools=[WebSearchTool()],
)

# 2. 뉴스 정보 수집 에이전트
news_fetcher = Agent(
    name="news",
    model=MODEL,
    instructions="오늘의 주요 뉴스를 검색하고 요약하세요.",
    tools=[WebSearchTool()],
)

# 3. 주식 정보 수집 에이전트
stock_fetcher = Agent(
    name="stocks",
    model=MODEL,
    instructions="주요 국내외 주식 시장의 최신 동향을 검색하여 제공하세요.",
    tools=[WebSearchTool()],
)

# 4. 수집 결과 요약 에이전트
summarizer = Agent(
    name="daily_briefing",
    model=MODEL,
    instructions="""
    수집된 정보를 종합해 일일 브리핑을 작성하세요.

    - 날씨
    - 뉴스
    - 주식

    각 항목을 5줄 이내로 작성하고,
    간결하고 읽기 쉬운 형식으로 정리하세요.
    수집된 정보에 없는 내용은 임의로 생성하지 마세요.
    """,
)


# 5. 병렬 수집 후 종합하는 파이프라인
async def main():

    # 사용자 요청 입력
    user_input = input("에이전트에게 질문하세요: ")

    print("\n정보 수집 중...\n")

    # 에이전트 병렬 실행
    results = await asyncio.gather(
        Runner.run(weather_fetcher, user_input),
        Runner.run(news_fetcher, user_input),
        Runner.run(stock_fetcher, user_input),
    )

    # 각 에이전트의 실행 결과 저장
    weather_info = results[0].final_output
    news_info = results[1].final_output
    stock_info = results[2].final_output

    # 수집 결과 통합
    combined_results = f"""
    [사용자 요청]
    {user_input}

    [날씨]
    {weather_info}

    [뉴스]
    {news_info}

    [주식]
    {stock_info}
    """

    print("정보 수집 완료. 브리핑 작성 중...\n")

    # 요약 에이전트 순차 실행
    final_result = await Runner.run(
        summarizer,
        combined_results,
    )

    # 최종 결과 출력
    print(final_result.final_output)


if __name__ == "__main__":
    asyncio.run(main())