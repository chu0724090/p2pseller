"""Mac 알림 모니터링"""
import sqlite3
import time
from pathlib import Path
from typing import Optional, Callable
from notifications.kbank_parser import KBankParser
from utils.logger import setup_logger

logger = setup_logger(__name__)


class MacNotificationMonitor:
    """Mac 알림 모니터링 클래스"""
    
    def __init__(self, callback: Optional[Callable] = None):
        self.parser = KBankParser()
        self.callback = callback
        self.notification_db_path = Path.home() / "Library/Application Support/NotificationCenter"
        self.last_check_time = time.time()
    
    def get_notifications_from_db(self) -> list:
        """알림 데이터베이스에서 알림 읽기"""
        notifications = []
        
        try:
            # macOS 알림 DB 경로 (실제 경로는 확인 필요)
            db_files = list(self.notification_db_path.glob("*.db"))
            
            if not db_files:
                logger.warning("알림 데이터베이스를 찾을 수 없습니다")
                return notifications
            
            # 가장 최근 DB 파일 사용
            db_path = db_files[0]
            
            conn = sqlite3.connect(str(db_path))
            cursor = conn.cursor()
            
            # 알림 테이블 조회 (실제 테이블 구조는 확인 필요)
            # 이 부분은 macOS 버전에 따라 다를 수 있음
            try:
                cursor.execute("""
                    SELECT title, body, delivered_date 
                    FROM notifications 
                    WHERE delivered_date > ?
                    ORDER BY delivered_date DESC
                """, (self.last_check_time,))
                
                rows = cursor.fetchall()
                for row in rows:
                    title, body, delivered_date = row
                    notification_text = f"{title} {body}" if title else body
                    notifications.append({
                        "text": notification_text,
                        "timestamp": delivered_date
                    })
            except sqlite3.OperationalError as e:
                logger.warning(f"알림 DB 조회 실패 (테이블 구조가 다를 수 있음): {e}")
            
            conn.close()
            
        except Exception as e:
            logger.error(f"알림 DB 읽기 오류: {e}")
        
        return notifications
    
    def monitor_notifications(self, interval: int = 5):
        """알림 모니터링 시작"""
        logger.info("Mac 알림 모니터링 시작")
        
        while True:
            try:
                notifications = self.get_notifications_from_db()
                
                for notification in notifications:
                    # 케이뱅크 알림인지 확인
                    if self.parser.is_kbank_notification(notification["text"]):
                        # 입금 알림 파싱
                        deposit_info = self.parser.parse_deposit_notification(notification["text"])
                        
                        if deposit_info and self.callback:
                            self.callback(deposit_info)
                
                self.last_check_time = time.time()
                time.sleep(interval)
                
            except KeyboardInterrupt:
                logger.info("알림 모니터링 중지")
                break
            except Exception as e:
                logger.error(f"알림 모니터링 오류: {e}")
                time.sleep(interval)
    
    def check_notification_using_applescript(self) -> list:
        """AppleScript를 사용하여 알림 확인 (대안 방법)"""
        import subprocess
        
        applescript = '''
        tell application "System Events"
            tell process "NotificationCenter"
                set notificationWindows to windows
                repeat with aWindow in notificationWindows
                    try
                        set notificationText to value of static text 1 of aWindow
                        return notificationText
                    end try
                end repeat
            end tell
        end tell
        '''
        
        try:
            result = subprocess.run(
                ['osascript', '-e', applescript],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            if result.returncode == 0 and result.stdout:
                return [{"text": result.stdout.strip()}]
        except Exception as e:
            logger.error(f"AppleScript 실행 오류: {e}")
        
        return []

