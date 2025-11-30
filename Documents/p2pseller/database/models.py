"""데이터베이스 모델"""
from datetime import datetime
from sqlalchemy import create_engine, Column, String, Integer, Float, DateTime, Boolean, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from config.settings import Settings

Base = declarative_base()


class Trade(Base):
    """거래 모델"""
    __tablename__ = "trades"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    trade_id = Column(String(50), unique=True, nullable=False, index=True)  # 49b03265
    amount_krw = Column(Integer, nullable=False)  # 200000
    amount_sats = Column(Integer, nullable=False)  # 142392
    invoice = Column(Text, nullable=False)  # 라이트닝 인보이스
    payment_target = Column(String(100))  # uxn@blink.sv
    status = Column(String(20), default="pending", index=True)  # pending, paid, sent, confirmed, deleted
    created_at = Column(DateTime, default=datetime.now)
    paid_at = Column(DateTime, nullable=True)
    sent_at = Column(DateTime, nullable=True)
    confirmed_at = Column(DateTime, nullable=True)
    raw_message = Column(Text)  # 원본 메시지
    
    def __repr__(self):
        return f"<Trade(trade_id={self.trade_id}, amount_krw={self.amount_krw}, status={self.status})>"


class Database:
    """데이터베이스 관리 클래스"""
    
    def __init__(self):
        self.engine = create_engine(Settings.DATABASE_URL, echo=False)
        Base.metadata.create_all(self.engine)
        self.Session = sessionmaker(bind=self.engine)
    
    def get_session(self):
        """세션 반환"""
        return self.Session()
    
    def create_trade(self, trade_id: str, amount_krw: int, amount_sats: int, 
                     invoice: str, payment_target: str = None, raw_message: str = None) -> Trade:
        """새 거래 생성"""
        session = self.get_session()
        try:
            trade = Trade(
                trade_id=trade_id,
                amount_krw=amount_krw,
                amount_sats=amount_sats,
                invoice=invoice,
                payment_target=payment_target,
                raw_message=raw_message
            )
            session.add(trade)
            session.commit()
            session.refresh(trade)
            return trade
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    def get_trade_by_id(self, trade_id: str) -> Trade:
        """거래 ID로 거래 조회"""
        session = self.get_session()
        try:
            return session.query(Trade).filter_by(trade_id=trade_id).first()
        finally:
            session.close()
    
    def get_pending_trades(self) -> list:
        """대기중인 거래 목록 조회"""
        session = self.get_session()
        try:
            return session.query(Trade).filter_by(status="pending").all()
        finally:
            session.close()
    
    def update_trade_status(self, trade_id: str, status: str, **kwargs):
        """거래 상태 업데이트"""
        session = self.get_session()
        try:
            trade = session.query(Trade).filter_by(trade_id=trade_id).first()
            if trade:
                trade.status = status
                if status == "paid" and "paid_at" not in kwargs:
                    trade.paid_at = datetime.now()
                elif status == "sent" and "sent_at" not in kwargs:
                    trade.sent_at = datetime.now()
                elif status == "confirmed" and "confirmed_at" not in kwargs:
                    trade.confirmed_at = datetime.now()
                
                for key, value in kwargs.items():
                    if hasattr(trade, key):
                        setattr(trade, key, value)
                
                session.commit()
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()

