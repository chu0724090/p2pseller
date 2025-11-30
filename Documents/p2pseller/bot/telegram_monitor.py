"""텔레그램 메시지 모니터링"""
from telethon import TelegramClient, events
from bot.message_parser import MessageParser
from database.models import Database
from utils.logger import setup_logger
from config.settings import Settings

logger = setup_logger(__name__)


class TelegramMonitor:
    """텔레그램 메시지 모니터링 클래스"""
    
    def __init__(self, db: Database):
        self.db = db
        self.parser = MessageParser()
        self.client = None
        
    async def start(self):
        """텔레그램 클라이언트 시작"""
        if not Settings.TELEGRAM_API_ID or not Settings.TELEGRAM_API_HASH:
            raise ValueError("텔레그램 API ID와 API Hash가 설정되지 않았습니다")
        
        self.client = TelegramClient(
            'p2pseller_session',
            int(Settings.TELEGRAM_API_ID),
            Settings.TELEGRAM_API_HASH
        )
        
        await self.client.start()
        logger.info("텔레그램 클라이언트 시작됨")
        
        # 메시지 이벤트 핸들러 등록
        @self.client.on(events.NewMessage(chats=Settings.TELEGRAM_CHAT_ID))
        async def handler(event):
            await self.handle_message(event.message)
        
        logger.info("메시지 모니터링 시작")
    
    async def handle_message(self, message):
        """메시지 처리"""
        try:
            message_text = message.message
            
            # 신규 거래 메시지인지 확인
            if not self.parser.is_new_trade_message(message_text):
                return
            
            # 메시지 파싱
            trade_data = self.parser.parse_trade_message(message_text)
            if not trade_data:
                logger.warning("거래 정보 파싱 실패")
                return
            
            # 기존 거래 확인
            existing_trade = self.db.get_trade_by_id(trade_data["trade_id"])
            if existing_trade:
                logger.info(f"이미 존재하는 거래: {trade_data['trade_id']}")
                return
            
            # 새 거래 생성
            trade = self.db.create_trade(
                trade_id=trade_data["trade_id"],
                amount_krw=trade_data["amount_krw"],
                amount_sats=trade_data["amount_sats"],
                invoice=trade_data["invoice"],
                payment_target=trade_data.get("payment_target"),
                raw_message=trade_data["raw_message"]
            )
            
            logger.info(f"새 거래 등록: {trade.trade_id}, {trade.amount_krw}원")
            
        except Exception as e:
            logger.error(f"메시지 처리 중 오류: {e}")
    
    async def stop(self):
        """텔레그램 클라이언트 종료"""
        if self.client:
            await self.client.disconnect()
            logger.info("텔레그램 클라이언트 종료됨")

