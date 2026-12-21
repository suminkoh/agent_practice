from langchain_core.messages import HumanMessage, SystemMessage, AIMessage
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv

load_dotenv()

chat_model = ChatOpenAI(model="gpt-5-mini")

messages = [
    SystemMessage(content="당신은 사용자의 질문에 간결하고 명확하게 답변하는 AI 도우미입니다."),
    HumanMessage(content="langchain에 대해 설명해주세요."),
    AIMessage(content="langchain은 대규모 언어 모델(llm)을 활용해" \
    "애플리케이션을 구축하기 위한 프레임워크입니다."),
    HumanMessage(content="주요 기능 세 가지만 알려주세요.")
]

result = chat_model.invoke(messages)
print("AI의 응답: ", result.content)