"""텔레그램 메시지 파서"""
import re
from typing import Optional, Dict
from utils.logger import setup_logger

logger = setup_logger(__name__)


class MessageParser:
    """텔레그램 메시지 파싱 클래스"""
    
    @staticmethod
    def parse_trade_message(message: str) -> Optional[Dict]:
        """
        거래 메시지 파싱
        
        예시 메시지:
        [chew⚡️옥상인구] ⏳신규거래 200,000원 142,392sats 2.4% ...
        uxn@blink.sv 49b03265 11/30 19:04:04
        lnbc1423920n1p5jc95k... (인보이스)
        """
        try:
            # 거래 ID 추출 (8자리 16진수)
            trade_id_match = re.search(r'\b([0-9a-f]{8})\b', message, re.IGNORECASE)
            if not trade_id_match:
                logger.warning("거래 ID를 찾을 수 없습니다")
                return None
            
            trade_id = trade_id_match.group(1)
            
            # 원화 금액 추출 (예: 200,000원)
            krw_match = re.search(r'([\d,]+)\s*원', message)
            if not krw_match:
                logger.warning("원화 금액을 찾을 수 없습니다")
                return None
            
            amount_krw = int(krw_match.group(1).replace(',', ''))
            
            # 비트코인 수량 추출 (예: 142,392sats)
            sats_match = re.search(r'([\d,]+)\s*sats?', message, re.IGNORECASE)
            if not sats_match:
                logger.warning("비트코인 수량을 찾을 수 없습니다")
                return None
            
            amount_sats = int(sats_match.group(1).replace(',', ''))
            
            # 라이트닝 인보이스 추출 (lnbc로 시작)
            invoice_match = re.search(r'(lnbc[a-z0-9]+)', message, re.IGNORECASE)
            if not invoice_match:
                logger.warning("라이트닝 인보이스를 찾을 수 없습니다")
                return None
            
            invoice = invoice_match.group(1)
            
            # 결제 대상 추출 (예: uxn@blink.sv)
            payment_target_match = re.search(r'([a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,})', message, re.IGNORECASE)
            payment_target = payment_target_match.group(1) if payment_target_match else None
            
            result = {
                "trade_id": trade_id,
                "amount_krw": amount_krw,
                "amount_sats": amount_sats,
                "invoice": invoice,
                "payment_target": payment_target,
                "raw_message": message
            }
            
            logger.info(f"거래 메시지 파싱 성공: {trade_id}, {amount_krw}원, {amount_sats}sats")
            return result
            
        except Exception as e:
            logger.error(f"메시지 파싱 중 오류 발생: {e}")
            return None
    
    @staticmethod
    def is_new_trade_message(message: str) -> bool:
        """신규 거래 메시지인지 확인"""
        return "⏳신규거래" in message or "신규거래" in message

