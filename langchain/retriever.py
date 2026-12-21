from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from langchain_text_splitters import CharacterTextSplitter
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from dotenv import load_dotenv
load_dotenv()

embeddings = OpenAIEmbeddings()
text_splitter = CharacterTextSplitter(separator=".", chunk_size=50, chunk_overlap=20)

documents = [
    Document(
        page_content="파이썬은 읽기 쉽고 배우기 쉬운 프로그래밍 언어입니다."
            "다양한 분야에서 활용되며, 특히 데이터 과학과 AI 개발에 인기가 높습니다.",
        metadata={"source": "python_intro.txt", "topic": "programming"}
    ),
    Document(
        page_content=
            "자바스크립트는 웹브라우저에서 실행되는 프로그래밍 언어로 시작했지만,"
            "현재는 서버 사이드 개발에도 널리 사용됩니다. Node.js가 대표적입니다.",
        metadata={"source": "js_guide.txt", "topic": "programming"}
    ),
    Document(
        page_content="머신러닝은 데이터에서 패턴을 학습하는 AI의 한 분야입니다."
                "지도 학습, 비지도 학습, 강화 학습 등 다양한 방법론이 있습니다.",
        metadata={"source": "ml_basics.txt", "topic": "ai"}
    )
]

split_docs = text_splitter.split_documents(documents)
for doc in split_docs:
    print(f"문서: {doc.page_content[:50]}...| 출처: {doc.metadata['source']}| 주제: {doc.metadata['topic']}")


#리트리버 생성
retriever = FAISS.from_documents(split_docs, embeddings).as_retriever(
    search_type="similarity",search_kwargs={"k": 1},
    )

#리트리버 사용 검색
results = retriever.invoke("초보자가 배우기 좋은 프로그래밍 언어는?")
for i, doc in enumerate(results, 1):
    print(f"\n{i}. {doc.page_content[:100]}... | 출처: {doc.metadata['source']} | 주제: {doc.metadata['topic']}")

llm = ChatOpenAI(model_name="gpt-5-mini")

message = """
질문에 대한 답변을 작성할 때, 리트리버에서 가져온 문서를 참고해 3-5줄로 답변을 작성하세요.

질문:
{question}

참고:
{context} #리트리버가 찾은 컨텍스트를 프롬프트에 포함 -> rag
"""

prompt = ChatPromptTemplate.from_messages(["human", message])
chain = {"context": retriever, "question": RunnablePassthrough()} | prompt | llm

response = chain.invoke("초보자가 배우기 좋은 프로그래밍 언어는?")
print(f"\nLLM응답:\n{response.content}")