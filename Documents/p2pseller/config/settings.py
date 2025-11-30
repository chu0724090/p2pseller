"""설정 관리 모듈"""
import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    """애플리케이션 설정"""
    
    # 텔레그램 설정
    TELEGRAM_API_ID = os.getenv("TELEGRAM_API_ID")
    TELEGRAM_API_HASH = os.getenv("TELEGRAM_API_HASH")
    TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
    TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
    
    # Wallet of Satoshi 설정
    WOS_API_KEY = os.getenv("WOS_API_KEY")
    WOS_API_URL = os.getenv("WOS_API_URL", "https://api.walletofsatoshi.com")
    
    # 데이터베이스 설정
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///p2pseller.db")
    
    # 로깅 설정
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    LOG_FILE = os.getenv("LOG_FILE", "logs/p2pseller.log")
    
    @classmethod
    def validate(cls):
        """필수 설정값 검증"""
        required = [
            "TELEGRAM_API_ID",
            "TELEGRAM_API_HASH",
            "TELEGRAM_CHAT_ID",
        ]
        missing = [key for key in required if not getattr(cls, key)]
        if missing:
            raise ValueError(f"필수 설정이 누락되었습니다: {', '.join(missing)}")

