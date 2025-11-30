"""케이뱅크 알림 파서"""
import re
from typing import Optional, Dict
from utils.logger import setup_logger

logger = setup_logger(__name__)


class KBankParser:
    """케이뱅크 알림 파싱 클래스"""
    
    @staticmethod
    def parse_deposit_notification(notification_text: str) -> Optional[Dict]:
        """
        입금 알림 파싱
        
        예시 알림 형식 (실제 형식에 맞게 수정 필요):
        - "200,000원 입금되었습니다"
        - "입금 200,000원"
        - "200000원 입금 확인"
        """
        try:
            # 금액 추출 (예: 200,000원 또는 200000원)
            amount_match = re.search(r'([\d,]+)\s*원', notification_text)
            if not amount_match:
                logger.warning("입금 금액을 찾을 수 없습니다")
                return None
            
            amount = int(amount_match.group(1).replace(',', ''))
            
            # 입금 관련 키워드 확인
            deposit_keywords = ['입금', '입고', 'deposit', 'received']
            is_deposit = any(keyword in notification_text for keyword in deposit_keywords)
            
            if not is_deposit:
                logger.debug("입금 알림이 아닙니다")
                return None
            
            result = {
                "amount": amount,
                "notification_text": notification_text
            }
            
            logger.info(f"입금 알림 파싱 성공: {amount}원")
            return result
            
        except Exception as e:
            logger.error(f"알림 파싱 중 오류 발생: {e}")
            return None
    
    @staticmethod
    def is_kbank_notification(notification_text: str) -> bool:
        """케이뱅크 알림인지 확인"""
        kbank_keywords = ['케이뱅크', 'KB', 'KBANK', 'kbank']
        return any(keyword.lower() in notification_text.lower() for keyword in kbank_keywords)

