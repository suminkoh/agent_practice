import httpx
import math
import re

from langchain_core.messages import HumanMessage, ToolMessage
from langgraph.graph import StateGraph, MessagesState, START, END
from langgraph.prebuilt import ToolNode
from langchain.chat_models import init_chat_model
from geopy.geocoders import Nominatim
from dotenv import load_dotenv

load_dotenv()


# 계산기 도구
def calculator(expression: str) -> str:
    """수학 계산을 수행합니다."""

    print(f"계산 요청: {expression}")

    try:
        # 허용되지 않은 수식 제한
        checked = re.sub(r"sqrt|sin|cos", "", expression)

        if not re.fullmatch(r"[0-9+\-*/().%\s]+", checked):
            raise ValueError("지원하지 않는 수식입니다.")

        expression = expression.replace("sqrt", "math.sqrt")
        expression = expression.replace("sin", "math.sin")
        expression = expression.replace("cos", "math.cos")

        result = eval(
            expression,
            {"__builtins__": {}, "math": math}
        )

        return f"계산 결과: {result}"

    except Exception as e:
        return f"계산 오류: {str(e)}"


# 날씨 조회 도구
def get_weather(city_name: str) -> dict:
    """도시 이름을 받아 해당 도시의 현재 날씨 정보를 반환합니다."""

    print(f"날씨 조회 요청: {city_name}")

    if city_name:
        latitude, longitude = get_coordinates(city_name)
    else:
        raise ValueError("도시 이름을 입력해야 합니다.")

    # 위도와 경도를 이용해 날씨 API 호출
    url = "https://api.open-meteo.com/v1/forecast"

    response = httpx.get(
        url,
        params={
            "latitude": latitude,
            "longitude": longitude,
            "current_weather": "true",
            "timezone": "auto",
        },
        timeout=10.0,
    )

    response.raise_for_status()

    return response.json()


# 도시 이름을 위도와 경도로 변환하는 함수
def get_coordinates(city_name: str) -> tuple[float, float]:
    """도시 이름을 받아 위도와 경도를 반환합니다."""

    geolocator = Nominatim(user_agent="langgraph_weather_study")
    location = geolocator.geocode(city_name, timeout=10)

    if location is None:
        raise ValueError(f"{city_name}의 위치를 찾을 수 없습니다.")

    return location.latitude, location.longitude


# 2. LangGraph 및 모델 관련 코드
# 분기 결정 시 사용하는 함수
def should_continue(state: MessagesState):

    # State에서 메시지 목록 참조
    messages = state["messages"]

    # 가장 최근 메시지 확인
    last_message = messages[-1]

    # LLM의 도구 호출 요청이 존재하면 tools 노드로 이동
    if last_message.tool_calls:
        return "tools"

    # 도구 호출 요청이 없으면 워크플로 종료
    return END


# call_model 노드를 생성하는 함수
def create_call_model(model, tools):

    # LLM에 사용 가능한 도구 등록
    model_with_tools = model.bind_tools(tools)

    # 실제 노드에서 실행할 함수
    def call_model(state: MessagesState):

        # State에 저장된 메시지를 LLM에 전달
        messages = state["messages"]
        response = model_with_tools.invoke(messages)

        # LLM의 응답을 State에 추가
        return {"messages": [response]}

    return call_model


# 워크플로를 생성하는 함수
def create_workflow(model, tools):

    # 메시지를 공유 상태로 사용하는 그래프 생성
    workflow = StateGraph(MessagesState)

    # 모델 호출 노드 등록
    workflow.add_node(
        "agent",
        create_call_model(model, tools)
    )

    # 도구 실행 노드 등록
    workflow.add_node("tools", ToolNode(tools))

    # 시작 에지 설정
    workflow.add_edge(START, "agent")

    # 조건부 에지 설정
    # 도구 호출 여부에 따라 tools 또는 END로 이동
    workflow.add_conditional_edges(
        "agent",
        should_continue,
        {
            "tools": "tools",
            END: END,
        }
    )

    workflow.add_edge("tools", "agent")

    return workflow.compile()


# 3. 워크플로 생성 및 실행
def main():

    print("=== LangGraph ToolNode 실습 ===")

    # 사용할 도구 목록 정의
    tools = [calculator, get_weather]

    # OpenAI 모델 초기화
    model = init_chat_model(
        "gpt-6.1-terra",
        model_provider="openai"
    )

    # 워크플로 생성
    app = create_workflow(model, tools)

    # 사용자와 반복적으로 상호작용
    while True:

        user_input = input("\n사용자: ")

        # 종료 조건
        if user_input.strip().lower() == "exit":
            print("프로그램을 종료합니다.")
            break

        # 사용자 메시지를 초기 State로 전달
        result = app.invoke({
            "messages": [
                HumanMessage(content=user_input)
            ]
        })

        # 도구 실행 결과 확인
        for message in result["messages"]:
            if isinstance(message, ToolMessage):
                print(f"도구 실행 결과: {message.content}")

        # 최종 LLM 응답 출력
        print(f"AI: {result['messages'][-1].content}")

    # 그래프 시각화
    mermaid_png = app.get_graph().draw_mermaid_png()

    with open("./toolnode.png", "wb") as f:
        f.write(mermaid_png)


if __name__ == "__main__":
    main()