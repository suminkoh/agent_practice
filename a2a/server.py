import uvicorn
from fastapi import FastAPI

from a2a.types import AgentCapabilities, AgentCard, AgentSkill, AgentInterface
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.tasks import InMemoryTaskStore
from a2a.server.routes import create_agent_card_routes, create_jsonrpc_routes

from executor import HelloAgentExecutor


def create_agent_card() -> AgentCard:
    """에이전트 카드를 만드는 함수"""

    greeting_skill = AgentSkill(
        id="basic_greeting",
        name="Basic Greeting",
        description="간단한 인사와 기본적인 대화를 제공합니다.",
        tags=["greeting", "hello", "basic"],
        examples=["안녕하세요", "hello", "hi", "고마워요"],
        input_modes=["text/plain"],
        output_modes=["text/plain"],
    )

    agent_card = AgentCard(
        name="Basic Hello World Agent",
        description="A2A 프로토콜 학습하기 위한 기본적인 hello world 에이전트입니다.",
        supported_interfaces=[
            AgentInterface(
                url="http://localhost:9999/",
                protocol_binding="JSONRPC",
                protocol_version="1.0",
            )
        ],
        version="1.0.0",
        default_input_modes=["text/plain"],
        default_output_modes=["text/plain"],
        capabilities=AgentCapabilities(
            streaming=True,
            extended_agent_card=False,
        ),
        skills=[greeting_skill],
    )

    return agent_card


def main():
    # 1. 에이전트 카드 생성
    agent_card = create_agent_card()

    # 2. 기본 요청 핸들러 생성
    request_handler = DefaultRequestHandler(
        agent_executor=HelloAgentExecutor(),
        task_store=InMemoryTaskStore(),
        agent_card=agent_card,
    )

    # 3. A2A 통신 라우트 생성
    routes = [
        *create_agent_card_routes(agent_card),
        *create_jsonrpc_routes(request_handler, rpc_url="/"),
    ]

    # 4. FastAPI 애플리케이션 생성
    app = FastAPI(routes=routes)

    # 5. 서버 실행
    print("Hello World A2A 서버를 시작합니다.")
    uvicorn.run(app, host="127.0.0.1", port=9999)


if __name__ == "__main__":
    main()