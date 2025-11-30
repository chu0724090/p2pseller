"""메인 실행 파일"""
import asyncio
import threading
from database.models import Database
from bot.telegram_monitor import TelegramMonitor
from bot.command_executor import CommandExecutor
from notifications.mac_notification_monitor import MacNotificationMonitor
from notifications.kbank_parser import KBankParser
from wallet.wos_client import WOSClient
from utils.logger import setup_logger
from config.settings import Settings

logger = setup_logger(__name__)


class P2PSeller:
    """P2P 자동 거래 시스템 메인 클래스"""
    
    def __init__(self):
        self.db = Database()
        self.telegram_monitor = TelegramMonitor(self.db)
        self.wos_client = WOSClient()
        self.command_executor = None
        self.notification_monitor = None
    
    async def on_deposit_confirmed(self, deposit_info: dict):
        """입금 확인 시 호출되는 콜백"""
        try:
            amount = deposit_info["amount"]
            logger.info(f"입금 확인: {amount}원")
            
            # 대기중인 거래 중 금액이 일치하는 거래 찾기
            pending_trades = self.db.get_pending_trades()
            
            for trade in pending_trades:
                # 금액 매칭 (일치 또는 오차 범위 내)
                if abs(trade.amount_krw - amount) <= 100:  # 100원 오차 허용
                    logger.info(f"거래 매칭: {trade.trade_id}, {trade.amount_krw}원")
                    
                    # 거래 상태를 "paid"로 업데이트
                    self.db.update_trade_status(trade.trade_id, "paid")
                    
                    # 라이트닝 전송
                    payment_result = self.wos_client.pay_invoice(trade.invoice)
                    
                    if payment_result.get("success"):
                        logger.info(f"라이트닝 전송 성공: {trade.trade_id}")
                        self.db.update_trade_status(trade.trade_id, "sent")
                        
                        # 텔레그램 명령 실행
                        if self.command_executor:
                            await self.command_executor.confirm_trade(trade.trade_id)
                            self.db.update_trade_status(trade.trade_id, "confirmed")
                    else:
                        logger.error(f"라이트닝 전송 실패: {trade.trade_id}, {payment_result.get('error')}")
                    
                    break
            else:
                logger.warning(f"매칭되는 거래를 찾을 수 없음: {amount}원")
                
        except Exception as e:
            logger.error(f"입금 확인 처리 중 오류: {e}")
    
    def start_notification_monitor(self):
        """알림 모니터링 시작 (별도 스레드)"""
        def monitor():
            monitor = MacNotificationMonitor(callback=self._sync_deposit_callback)
            monitor.monitor_notifications(interval=5)
        
        thread = threading.Thread(target=monitor, daemon=True)
        thread.start()
        logger.info("알림 모니터링 스레드 시작")
    
    def _sync_deposit_callback(self, deposit_info: dict):
        """동기 콜백 (비동기 함수 호출용)"""
        asyncio.run_coroutine_threadsafe(
            self.on_deposit_confirmed(deposit_info),
            self.loop
        )
    
    async def start(self):
        """시스템 시작"""
        try:
            Settings.validate()
            
            logger.info("P2P 자동 거래 시스템 시작")
            
            # 텔레그램 모니터링 시작
            await self.telegram_monitor.start()
            self.command_executor = CommandExecutor(self.telegram_monitor.client)
            
            # 알림 모니터링 시작 (별도 스레드)
            self.loop = asyncio.get_event_loop()
            self.start_notification_monitor()
            
            logger.info("모든 모니터링 시작 완료")
            
            # 무한 대기
            await asyncio.Event().wait()
            
        except KeyboardInterrupt:
            logger.info("시스템 종료 중...")
        except Exception as e:
            logger.error(f"시스템 오류: {e}")
        finally:
            await self.telegram_monitor.stop()


async def main():
    """메인 함수"""
    app = P2PSeller()
    await app.start()


if __name__ == "__main__":
    asyncio.run(main())

