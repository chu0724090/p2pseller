"""텔레그램 명령 실행"""
from telethon import TelegramClient
from utils.logger import setup_logger
from config.settings import Settings

logger = setup_logger(__name__)


class CommandExecutor:
    """텔레그램 명령 실행 클래스"""
    
    def __init__(self, client: TelegramClient):
        self.client = client
    
    async def confirm_trade(self, trade_id: str):
        """거래 확인 명령 실행"""
        command = f"/confirmkrwandsendsats_{trade_id}"
        return await self._send_command(command)
    
    async def delete_trade(self, trade_id: str):
        """거래 삭제 명령 실행"""
        command = f"/deletetradenotpaid_{trade_id}"
        return await self._send_command(command)
    
    async def _send_command(self, command: str):
        """명령 전송"""
        try:
            if not Settings.TELEGRAM_CHAT_ID:
                raise ValueError("텔레그램 채팅 ID가 설정되지 않았습니다")
            
            await self.client.send_message(
                Settings.TELEGRAM_CHAT_ID,
                command
            )
            logger.info(f"명령 실행: {command}")
            return True
        except Exception as e:
            logger.error(f"명령 실행 실패: {command}, 오류: {e}")
            return False

