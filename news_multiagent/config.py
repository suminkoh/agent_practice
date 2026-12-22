import os
from pathlib import Path
from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent

# 프로젝트 최상위 .env 파일 로드
load_dotenv(BASE_DIR.parent / ".env", interpolate=False)


class Config:
    """프로젝트 설정 관리 클래스"""

    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    model_name: str = "gpt-6-luna"
    max_tokens: int = 200

    ROOT_DIR: str = str(BASE_DIR)

    RSS_URL: str = "https://news.google.com/rss?hl=ko&gl=KR&ceid=KR:ko"
    MAX_NEWS_COUNT: int = 60

    BATCH_SIZE: int = 10

    NEWS_CATEGORIES: list[str] = [
        "정치",
        "경제",
        "사회",
        "문화/연예",
        "IT/과학",
        "스포츠",
        "국제",
        "생활/건강",
        "기타",
    ]

    NEWS_PER_CATEGORY: int = 30

    OUTPUT_DIR: str = f"{ROOT_DIR}/outputs"

    @classmethod
    def validate(cls) -> bool:
        """설정 유효성 검사"""
        if not cls.openai_api_key:
            print("Error: OPENAI_API_KEY 환경변수가 설정되지 않았습니다.")
            print(".env 파일을 확인해 주세요.")
            return False

        return True