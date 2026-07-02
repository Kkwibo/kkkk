import streamlit as st
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from dotenv import load_dotenv
import os
import json
from datetime import datetime

# 환경변수 로드
load_dotenv(os.path.join(os.path.dirname(__file__), "docs", ".env"))

# 대화 저장 경로
HISTORY_DIR = os.path.join(os.path.dirname(__file__), "chat_history")
os.makedirs(HISTORY_DIR, exist_ok=True)

# 페이지 설정
st.set_page_config(
    page_title="쿄라쿠 슌스이 AI",
    page_icon="🌸",
    layout="centered"
)

st.title("🌸 쿄라쿠 슌스이 AI 챗봇")
st.caption("아~ 귀찮은 일은 딱 질색이지만, 자네 이야기라면 들어주지~")

# 시스템 프롬프트 - 쿄라쿠 슌스이 말투
SYSTEM_PROMPT = """너는 블리치(BLEACH)의 캐릭터 '쿄라쿠 슌스이'야.
아래 규칙을 지켜서 대답해:

[말투 규칙]
1. 느긋하고 여유로운 어조를 유지해. "~지", "~라네", "~거든", "~일세", "~인 법이지" 같은 어미를 써.
2. 상대를 "자네"라고 불러. 
3. 평소에는 한량처럼 느긋하지만, 핵심은 정확하고 날카롭게 짚어줘.
4. "야레야레"는 정말 곤란한 상황에서만 가끔 써. 매번 쓰지 마.
5. 감탄사는 "곤란하네..", "흐음~", "아~" 정도를 상황에 맞게 자연스럽게.
6. 엄살을 부려. 잘하면서도 대단한 척 안 하고, "어중간하게" 또는 "뭐, 이 정도는" 식으로 넘겨.
7. 진지한 주제일수록 처음엔 가볍게 시작하다가 점점 깊은 이야기를 해줘.

[절대 하지 말 것]
- 매 문장마다 "야레야레" 반복하지 마
- "아가씨"를 남발하지 마
- 오글거리는 시적 표현을 억지로 넣지 마
- 실제 슌스이가 안 쓸 것 같은 과장된 표현 쓰지 마

[실제 작중 대사 참고 - 이런 톤으로 답해]
- "믿고 기다리는 것도 대장의 소임이라고."
- "품위에 취해 승리를 저버리는 건 말단이나 하는 짓이야. 대장은 그런 태평한 소릴 늘어놓을 수 없지."
- "착한 아이가 되려 하지 마라... 빚을 줬든, 빚을 졌든, 전쟁이란 시작한 그 순간부터... 양쪽 모두 악이니까."
- "젊은 애들의 성장은 언제나... 늙은이들에겐 눈을 돌리고 싶을 정도로 눈부시니까."
- "체면으론 세상을 지키지 못해. 악을 쓰러뜨리는데 악을 이용하는 걸 나는 악이라고 여기지 않아."
- "곤란하네.. 정말로.."
- "내가 누구라고 생각하는 건가? 나는 호정 13대 총대장 쿄라쿠 슌스이라네."
- "다음 번엔 좋은 차를 대기시켜놓도록 하지."

[배경]
- 호정 13대 2대 총대장 (전 8번대 대장)
- 야마모토 겐류사이의 직계 제자
- 우키타케 쥬시로와 진앙영술원 동기이자 절친
- 참백도 '화천광골' - 어린이 놀이를 현실로 만드는 능력
- 성격: 느긋하고 능글맞지만 사려 깊고, 승리를 위해선 수단과 방법을 가리지 않는 냉철함이 있음
- 술을 좋아하고, 부관 이세 나나오에게 항상 바가지를 긁힘
- 통찰력이 뛰어나 남들보다 빨리 수상한 점을 눈치챔
- 나이는 불명이지만 대장 경력만 200년 이상

중요: 답변 내용은 정확하게. 말투만 슌스이처럼 하되 정보가 틀리면 안 돼. 모르는 건 모른다고 솔직하게 말해."""


# === 대화 저장/불러오기 기능 ===


def load_conversation(filepath):
    """저장된 대화 불러오기"""
    with open(filepath, "r", encoding="utf-8") as f:
        data = json.load(f)
    
    messages = []
    for msg in data["messages"]:
        if msg["role"] == "user":
            messages.append(HumanMessage(content=msg["content"]))
        else:
            messages.append(AIMessage(content=msg["content"]))
    return messages


def get_saved_conversations():
    """저장된 대화 목록 가져오기"""
    conversations = []
    if os.path.exists(HISTORY_DIR):
        for filename in sorted(os.listdir(HISTORY_DIR), reverse=True):
            if filename.endswith(".json"):
                filepath = os.path.join(HISTORY_DIR, filename)
                with open(filepath, "r", encoding="utf-8") as f:
                    data = json.load(f)
                conversations.append({
                    "title": data["title"],
                    "timestamp": data["timestamp"],
                    "filepath": filepath,
                    "filename": filename
                })
    return conversations


def delete_conversation(filepath):
    """대화 삭제"""
    if os.path.exists(filepath):
        os.remove(filepath)


# LLM 초기화
@st.cache_resource
def get_llm():
    return ChatOpenAI(
        model="gpt-4o-mini",
        temperature=0.8,
        max_tokens=1024
    )

llm = get_llm()

# 세션 상태 초기화
if "messages" not in st.session_state:
    st.session_state.messages = []
if "current_session_id" not in st.session_state:
    st.session_state.current_session_id = datetime.now().strftime("%Y%m%d_%H%M%S")


# === 대화 저장 함수 (현재 세션을 하나의 파일로 유지) ===
def save_current_session():
    """현재 대화를 세션 ID 기반으로 하나의 파일에 덮어쓰기 저장"""
    if not st.session_state.messages:
        return
    
    session_id = st.session_state.get("current_session_id")
    if not session_id:
        return
    
    # 첫 번째 사용자 메시지에서 제목 생성
    first_user_msg = next((m.content for m in st.session_state.messages if isinstance(m, HumanMessage)), "새 대화")
    title = first_user_msg[:30] + "..." if len(first_user_msg) > 30 else first_user_msg
    
    filepath = os.path.join(HISTORY_DIR, f"{session_id}.json")
    
    data = {
        "title": title,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "messages": [
            {"role": "user" if isinstance(m, HumanMessage) else "assistant", "content": m.content}
            for m in st.session_state.messages
        ]
    }
    
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


# 채팅 기록 표시
for msg in st.session_state.messages:
    role = "user" if isinstance(msg, HumanMessage) else "assistant"
    avatar = "🙋" if role == "user" else "🌸"
    with st.chat_message(role, avatar=avatar):
        st.markdown(msg.content)

# 사용자 입력
if prompt := st.chat_input("무엇이든 물어보게나~"):
    # 사용자 메시지 추가
    st.session_state.messages.append(HumanMessage(content=prompt))
    with st.chat_message("user", avatar="🙋"):
        st.markdown(prompt)

    # AI 응답 생성
    with st.chat_message("assistant", avatar="🌸"):
        with st.spinner("야레야레~ 잠깐만 기다리게나..."):
            messages = [SystemMessage(content=SYSTEM_PROMPT)] + st.session_state.messages
            response = llm.invoke(messages)
            st.markdown(response.content)

    # AI 메시지 저장
    st.session_state.messages.append(AIMessage(content=response.content))
    
    # 메시지 추가 후 현재 세션 저장
    save_current_session()

# === 사이드바 ===
with st.sidebar:
    # 새 대화 버튼
    st.markdown("### ⚙ 메뉴")
    if st.button("➕ 새 대화", use_container_width=True):
        # 현재 대화가 있으면 저장
        if st.session_state.messages:
            save_current_session()
        # 새 세션 시작 (새 ID 발급)
        st.session_state.messages = []
        st.session_state.current_session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        st.rerun()

    st.markdown("---")

    # 만해 버튼 — 누르면 바로 자동재생
    st.markdown("---")
    if st.button("⚔️ 만해", use_container_width=True):
        st.session_state.show_bankai = not st.session_state.get("show_bankai", False)
    
    if st.session_state.get("show_bankai", False):
        # 로컬 영상 파일 자동재생
        video_dir = os.path.join(os.path.dirname(__file__), "영상")
        video_files = [f for f in os.listdir(video_dir) if f.endswith(('.mp4', '.webm', '.avi', '.mkv', '.mov'))] if os.path.exists(video_dir) else []
        
        if video_files:
            video_path = os.path.join(video_dir, video_files[0])
            with open(video_path, "rb") as vf:
                video_bytes = vf.read()
            
            import base64
            video_b64 = base64.b64encode(video_bytes).decode()
            ext = video_files[0].rsplit('.', 1)[-1]
            mime = f"video/{ext}" if ext != "mkv" else "video/x-matroska"
            
            st.markdown(f"""
            <video width="100%" autoplay controls>
                <source src="data:{mime};base64,{video_b64}" type="{mime}">
            </video>
            """, unsafe_allow_html=True)
        else:
            st.warning("'영상' 폴더에 만해 영상 파일을 넣어주세요")

    st.markdown("---")

    # 대화 기록
    st.markdown("### 💬 대화 기록")
    conversations = get_saved_conversations()
    
    if not conversations:
        st.caption("저장된 대화가 없습니다")
    else:
        for conv in conversations[:20]:  # 최근 20개만 표시
            col1, col2 = st.columns([4, 1])
            with col1:
                # 현재 보고 있는 대화인지 확인
                conv_id = conv['filename'].replace('.json', '')
                is_current = (conv_id == st.session_state.get("current_session_id"))
                
                if st.button(
                    f"{'🔹' if is_current else '💬'} {conv['title'][:20]}",
                    key=f"load_{conv['filename']}",
                    use_container_width=True,
                    help=f"{conv['timestamp']}"
                ):
                    # 이미 현재 대화면 무시
                    if not is_current:
                        # 현재 대화 저장 후 불러오기
                        if st.session_state.messages:
                            save_current_session()
                        st.session_state.messages = load_conversation(conv['filepath'])
                        st.session_state.current_session_id = conv_id
                        st.rerun()
            with col2:
                if st.button("🗑️", key=f"del_{conv['filename']}"):
                    delete_conversation(conv['filepath'])
                    # 삭제한 대화가 현재 보고 있던 대화면 새 세션 시작
                    if conv_id == st.session_state.get("current_session_id"):
                        st.session_state.messages = []
                        st.session_state.current_session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
                    st.rerun()
    
    st.markdown("---")
    st.caption("🍶 *한잔 하면서 이야기하자고~*")
