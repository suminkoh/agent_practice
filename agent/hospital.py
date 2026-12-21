import asyncio
from agents import Agent, Runner
from dotenv import load_dotenv
load_dotenv()


async def simple_handoff_example():
    print("병원 안내 시스템 에이전트\n")
    print("=" * 50)

    # 1. 정형외과 전문의
    정형외과의사 = Agent(
        name="정형외과 전문의",
        instructions="근골격계 문제(허리 통증, 관절염, 골절 등)를 진료합니다.",
    )

    # 2. 내과 전문의
    내과의사 = Agent(
        name="내과 전문의",
        instructions="감기, 소화불량, 두통 등의 증상에 대해 안내합니다.",
    )

    # 3. 안내데스크
    안내데스크 = Agent(
        name="병원 안내데스크",
        instructions="""
        환자의 증상을 듣고 적절한 전문의에게 연결합니다:
        - 감기, 소화불량, 두통 -> 내과 전문의
        - 허리, 관절, 골절 -> 정형외과 전문의
        """,
        handoffs=[내과의사, 정형외과의사],
    )

    response_id = None
    current_agent = 안내데스크

    conversations = [
        "안녕하세요, 며칠 전부터 머리가 아파요.",
        "커피를 마시면 아파요. 허리도 아파요.",
        "운동을 하면 좋아질까요?",
    ]

    for msg in conversations:
        print(f"\n환자: {msg}")

        if response_id:
            result = await Runner.run(
                current_agent,
                msg,
                previous_response_id=response_id,
            )
        else:
            result = await Runner.run(current_agent, msg)

        response_id = result.last_response_id

        if current_agent != result.last_agent:
            print(
                f"<핸드오프 발생> "
                f"{current_agent.name}에서 "
                f"{result.last_agent.name}로 핸드오프"
            )
            current_agent = result.last_agent

        print(f"<에이전트 병원> {current_agent.name}: {result.final_output}")


if __name__ == "__main__":
    asyncio.run(simple_handoff_example())