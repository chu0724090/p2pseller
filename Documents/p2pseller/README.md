# P2P 비트코인 자동 거래 시스템

텔레그램을 통한 P2P 비트코인 거래를 자동화하는 시스템입니다.

## 기능

1. **텔레그램 메시지 모니터링**: 거래 요청 메시지를 자동으로 감지하고 파싱
2. **Mac 알림 모니터링**: 케이뱅크 입금 알림을 자동으로 감지
3. **자동 라이트닝 전송**: Wallet of Satoshi를 통해 라이트닝 네트워크로 비트코인 전송
4. **자동 거래 확인**: 텔레그램 봇 명령을 자동으로 실행

## 설치

```bash
# 가상환경 생성 (권장)
python3 -m venv venv
source venv/bin/activate  # Mac/Linux
# 또는
venv\Scripts\activate  # Windows

# 의존성 설치
pip install -r requirements.txt
```

## 설정

1. `.env` 파일 생성 (`.env.example` 참고)

```bash
cp .env.example .env
```

2. `.env` 파일에 필요한 정보 입력:

```
TELEGRAM_API_ID=your_api_id
TELEGRAM_API_HASH=your_api_hash
TELEGRAM_CHAT_ID=your_chat_id
WOS_API_KEY=your_wos_api_key
```

## 텔레그램 API 키 발급

1. https://my.telegram.org/apps 접속
2. API ID와 API Hash 발급
3. `.env` 파일에 입력

## 실행

```bash
python main.py
```

## 프로젝트 구조

```
p2pseller/
├── bot/                    # 텔레그램 봇 관련
│   ├── telegram_monitor.py
│   ├── message_parser.py
│   └── command_executor.py
├── notifications/          # Mac 알림 모니터링
│   ├── mac_notification_monitor.py
│   └── kbank_parser.py
├── wallet/                 # Wallet of Satoshi 연동
│   └── wos_client.py
├── database/               # 데이터베이스 모델
│   └── models.py
├── config/                 # 설정 관리
│   └── settings.py
├── utils/                  # 유틸리티
│   └── logger.py
└── main.py                 # 메인 실행 파일
```

## 주의사항

- 실제 거래 전 충분한 테스트 필요
- API 키 등 민감한 정보는 안전하게 관리
- Wallet of Satoshi API는 실제 API 문서 확인 필요
- Mac 알림 모니터링은 macOS 버전에 따라 다를 수 있음

## TODO

- [ ] Wallet of Satoshi API 실제 연동 확인
- [ ] Mac 알림 DB 경로 및 테이블 구조 확인
- [ ] 케이뱅크 알림 메시지 형식 확인 및 파서 수정
- [ ] 에러 처리 및 재시도 로직 강화
- [ ] 거래 타임아웃 처리 (일정 시간 후 자동 삭제)

