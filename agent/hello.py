from agents import Agent, Runner
from dotenv import load_dotenv
load_dotenv()

hello_agent = Agent(
    name="HelloAgent",
    instructions="당신은 헬로 에이전트입니다. 당신의 임무는" \
    "'안녕하세요'라고 인사하는 겁니다."
)

result = Runner.run_sync(hello_agent, "프랑스어로만 인사해주세요.") #비동기로 실행 시 .run()

print(result.final_output)