"""Wallet of Satoshi 클라이언트"""
import requests
from typing import Optional, Dict
from utils.logger import setup_logger
from config.settings import Settings

logger = setup_logger(__name__)


class WOSClient:
    """Wallet of Satoshi API 클라이언트"""
    
    def __init__(self):
        self.api_key = Settings.WOS_API_KEY
        self.api_url = Settings.WOS_API_URL
        self.headers = {}
        
        if self.api_key:
            self.headers["Authorization"] = f"Bearer {self.api_key}"
    
    def pay_invoice(self, invoice: str) -> Dict:
        """
        라이트닝 인보이스 결제
        
        Args:
            invoice: 라이트닝 인보이스 (lnbc...)
        
        Returns:
            결제 결과 딕셔너리
        """
        try:
            # Wallet of Satoshi API 엔드포인트 (실제 API 문서 확인 필요)
            # 이 부분은 실제 API 구조에 맞게 수정 필요
            url = f"{self.api_url}/api/v1/payments"
            
            payload = {
                "invoice": invoice
            }
            
            response = requests.post(
                url,
                json=payload,
                headers=self.headers,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                logger.info(f"인보이스 결제 성공: {invoice[:20]}...")
                return {
                    "success": True,
                    "payment_hash": result.get("payment_hash"),
                    "preimage": result.get("preimage")
                }
            else:
                logger.error(f"인보이스 결제 실패: {response.status_code}, {response.text}")
                return {
                    "success": False,
                    "error": response.text
                }
                
        except Exception as e:
            logger.error(f"인보이스 결제 중 오류: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def check_payment_status(self, payment_hash: str) -> Dict:
        """결제 상태 확인"""
        try:
            url = f"{self.api_url}/api/v1/payments/{payment_hash}"
            
            response = requests.get(
                url,
                headers=self.headers,
                timeout=10
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                return {"success": False, "error": response.text}
                
        except Exception as e:
            logger.error(f"결제 상태 확인 오류: {e}")
            return {"success": False, "error": str(e)}


# TODO: Wallet of Satoshi가 공식 API를 제공하지 않는 경우
# 웹 자동화(Selenium/Playwright) 또는 다른 라이트닝 노드 사용 필요

