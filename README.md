# 🌸 쿄라쿠 슌스이 AI 챗봇 (Streamlit + OpenAI/LangChain)

- 블리치(BLEACH)의 캐릭터 **쿄라쿠 슌스이** 말투로 대답하는 AI 챗봇
- OpenAI GPT-4o-mini + LangChain 기반

## 폴더 구조

```
streamlit_demo-main/
├── app.py              # 메인 챗봇 앱 (Streamlit)
├── requirements.txt    # 의존성 패키지
├── chat_history/       # 대화 기록 저장 (JSON)
├── docs/
│   ├── .env            # OPENAI_API_KEY 환경변수
│   └── vibe-coding-lab.md
└── 영상/
    └── 만해.mp4        # 만해 연출 영상
```

## 실행 준비

```bash
pip install -r requirements.txt
```

`docs/.env` 파일에 `OPENAI_API_KEY`를 넣는다.

```
OPENAI_API_KEY=sk-...
```

## 실행

```bash
streamlit run app.py
```

## 기능

- 쿄라쿠 슌스이 페르소나로 대화
- 채팅별 자동 저장 및 불러오기
- 새 대화 / 대화 기록 관리
- 만해 영상 재생
