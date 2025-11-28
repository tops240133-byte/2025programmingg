import os
import random
import re
from typing import Dict, List

import streamlit as st
from openai import OpenAI


st.set_page_config(
    page_title="AI 캐릭터 백스토리 생성기",
    page_icon="📚",
    layout="centered",
)

CHAR_FIELDS: Dict[str, str] = {
    "name": "char_name",
    "personality": "char_personality",
    "job": "char_job",
    "traits": "char_traits",
}

DEFAULT_FALLBACKS: Dict[str, str] = {
    "char_name": "미정",
    "char_personality": "호기심이 많고 다정하다",
    "char_job": "방랑하는 이야기꾼",
    "char_traits": "사람들의 감정을 빠르게 읽어내는 능력이 있다",
}

RANDOM_PRESETS: Dict[str, List[str]] = {
    "char_name": [
        "하린", "도윤", "세라", "지환", "엘라", "민서", "연우", "시온", "다은", "준호",
        "예린", "서현", "태준", "유나", "현우", "소은", "민준", "지우", "수빈", "은혜",
        "태현", "하은", "윤서", "건우", "채원", "민혁", "서윤", "지혜", "동현", "나연",
        "성민", "예지", "준영", "지은", "영수", "미래", "정우", "수진", "혁준", "혜진",
        "재영", "서연", "민영", "영희", "준혁", "은지", "성현", "지민", "동욱", "유진",
        "승우", "혜원", "현석", "나영", "민규", "서진", "태영", "지안", "준서", "소연",
        "영재", "유정", "상우", "민지", "현진", "예나", "재혁", "지연", "동우", "수영",
        "태민", "서영", "준호", "혜나", "민수", "예원", "성준", "나은", "지율", "영민",
    ],
    "char_personality": [
        "명랑하고 공감 능력이 뛰어나다",
        "차분하고 섬세하며 계획적이다",
        "대담하고 모험심이 강하다",
        "사려 깊고 현실적인 사고를 한다",
        "독창적이며 호기심이 많다",
        "낙천적이고 긍정적인 에너지를 발산한다",
        "신중하고 신뢰할 수 있는 성격이다",
        "열정적이며 목표 지향적이다",
        "냉정하고 논리적인 판단력을 가진다",
        "친절하고 다정하며 배려심이 깊다",
        "내성적이지만 깊이 있는 사고를 한다",
        "외향적이고 사교성이 뛰어나다",
        "예술적 감각이 뛰어나다",
        "실용적이고 효율을 중시한다",
        "낭만적이고 이상주의적 성향이 있다",
        "현실적이고 실무에 능하다",
        "철학적 사고를 즐긴다",
        "활발하고 에너지가 넘친다",
        "조용하지만 강한 의지를 가진다",
        "유머 감각이 뛰어나다",
        "진지하고 책임감이 강하다",
        "자유로운 영혼을 추구한다",
        "안정감을 중시하고 보수적이다",
        "혁신적이고 변화를 즐긴다",
        "전통을 중시하고 보존하려 한다",
        "도전 정신이 강하고 새로운 것을 좋아한다",
        "인내심이 많고 꾸준하다",
        "즉흥적이고 순간을 즐긴다",
        "완벽주의적 성향이 있다",
        "유연하고 적응력이 뛰어나다",
        "고집이 세지만 확고한 신념을 가진다",
        "겸손하고 배움을 즐긴다",
        "당당하고 리더십이 있다",
        "협조적이고 팀워크를 중시한다",
        "독립적이고 자립적이다",
        "의존적이지만 충성심이 강하다",
        "분석적이고 객관적이다",
        "직관적이고 감성적이다",
        "체계적이고 정리정돈을 좋아한다",
        "자유분방하고 틀에 얽매이지 않는다",
        "규칙을 지키고 질서를 중시한다",
        "창의적이고 독특한 아이디어가 많다",
        "안전을 중시하고 신중하다",
        "위험을 감수하고 도전한다",
        "낙천적이지만 현실 인식도 명확하다",
    ],
    "char_job": [
        "제빵사",
        "고고학자",
        "도시 수호 기사",
        "독립 서점 주인",
        "연금술사",
        "항공 정비사",
        "천체 관측 연구원",
        "도예가",
        "번역가",
        "약초 채집인",
        "고서 복원 전문가",
        "무용수",
        "식물학자",
        "독립 영화 감독",
        "커피 로스터",
        "목수",
        "경매사",
        "수학 교수",
        "해양 생물학자",
        "치유사",
        "유리공예가",
        "철학자",
        "재즈 음악가",
        "만화가",
        "향수 조향사",
        "건축가",
        "표본 제작자",
        "사진 작가",
        "언어학자",
        "정원사",
        "복서",
        "철학 상담사",
        "와인 소믈리에",
        "탐험가",
        "동물 행동학자",
        "시계 제작자",
        "천문학자",
        "기상학자",
        "피아니스트",
        "화가",
        "소설가",
        "의사",
        "변호사",
        "요리사",
        "마술사",
        "발레리나",
        "조향사",
        "디자이너",
        "기자",
        "프로그래머",
        "심리 상담사",
        "수의사",
        "건축 엔지니어",
        "음악 프로듀서",
        "애니메이터",
        "패션 디자이너",
        "인테리어 디자이너",
        "요가 강사",
        "무용 지도자",
        "스튜어디스",
        "파일럿",
        "법관",
        "검사",
        "경찰",
        "소방관",
        "간호사",
        "약사",
        "교사",
        "연구원",
        "과학자",
        "공학자",
        "경영 컨설턴트",
        "마케터",
        "광고 기획자",
        "웹 개발자",
        "그래픽 디자이너",
        "일러스트레이터",
        "음악가",
        "배우",
        "연극 감독",
        "큐레이터",
        "미술관 관리자",
        "도서관 사서",
        "역사학자",
        "인류학자",
        "사회학자",
        "심리학자",
        "경제학자",
        "물리학자",
        "화학자",
        "생물학자",
        "지질학자",
    ],
    "char_traits": [
        "새로운 맛을 찾는 탐구심이 강하다",
        "사소한 소리에도 민감하게 반응한다",
        "낡은 물건을 모으는 취미가 있다",
        "별빛을 보면 예지몽을 꾸는 특성이 있다",
        "일기를 꼬박꼬박 쓰며 자신을 돌아본다",
        "새벽에 일어나 조용한 시간을 즐긴다",
        "구름 모양을 보며 상상력을 발휘한다",
        "계절의 변화를 매우 세밀하게 감지한다",
        "오래된 책 냄새를 좋아한다",
        "비 오는 날을 특히 좋아한다",
        "손으로 만든 것을 매우 소중히 여긴다",
        "자신만의 독특한 손글씨를 가지고 있다",
        "커피나 차의 다양한 맛을 구분할 수 있다",
        "새벽에 가장 창의적인 아이디어가 떠오른다",
        "옛날 이야기를 듣는 것을 좋아한다",
        "손으로 직접 그리는 것을 선호한다",
        "고요한 자연 속에서 힐링을 받는다",
        "작은 일에도 감사하는 마음을 가진다",
        "음악을 들으면 몸이 저절로 움직인다",
        "특정 색깔을 보면 특별한 감정을 느낀다",
        "손으로 만든 음식을 즐긴다",
        "오래된 음악을 듣는 것을 좋아한다",
        "자신만의 고정된 일과가 있다",
        "조용한 카페에서 독서하는 것을 좋아한다",
        "손으로 편지를 쓰는 것을 즐긴다",
        "자신만의 특별한 취향이 명확하다",
        "새로운 장소를 탐험하는 것을 좋아한다",
        "옛날 사진을 모으는 취미가 있다",
        "손으로 만든 선물을 특히 좋아한다",
        "자신만의 독특한 라이프스타일을 가지고 있다",
        "특정 향기를 맡으면 특별한 기억이 떠오른다",
        "자연 현상을 관찰하는 것을 좋아한다",
        "손으로 만든 공예품을 수집한다",
        "조용한 산책을 즐긴다",
        "옛날 문구를 모으는 취미가 있다",
        "자신만의 독특한 취향을 가지고 있다",
        "손으로 만든 음악을 만드는 것을 좋아한다",
        "특정 시간대에 가장 생산적이다",
        "자연의 소리를 듣고 편안함을 느낀다",
        "손으로 만든 그림을 그리는 것을 즐긴다",
        "옛날 일기를 다시 읽는 것을 좋아한다",
        "자신만의 특별한 습관이 있다",
        "손으로 만든 요리를 특히 좋아한다",
        "조용한 독서를 즐긴다",
        "옛날 영화를 보는 것을 좋아한다",
        "자연 속에서 명상을 즐긴다",
        "손으로 만든 인테리어를 선호한다",
        "특정 계절을 특히 좋아한다",
        "자신만의 독특한 취향이 있다",
        "손으로 만든 소품을 수집한다",
        "조용한 밤을 즐긴다",
        "옛날 이야기를 다시 읽는 것을 좋아한다",
        "자연의 아름다움을 감상하는 것을 즐긴다",
        "손으로 만든 음악을 듣는 것을 좋아한다",
        "특정 분위기를 좋아한다",
        "자신만의 독특한 취미가 있다",
        "손으로 만든 작품을 감상하는 것을 즐긴다",
        "조용한 아침을 즐긴다",
        "옛날 추억을 회상하는 것을 좋아한다",
        "자연의 신비로움에 매료된다",
        "손으로 만든 것을 만드는 것을 즐긴다",
        "특정 감정을 자주 느낀다",
        "자신만의 특별한 관심사가 있다",
        "손으로 만든 액세서리를 착용하는 것을 좋아한다",
        "조용한 공간에서 작업하는 것을 선호한다",
        "옛날 감성을 좋아한다",
        "자연과 함께하는 시간을 소중히 여긴다",
        "손으로 만든 선물을 주는 것을 좋아한다",
        "특정 패턴을 좋아한다",
        "자신만의 독특한 스타일을 가지고 있다",
        "손으로 만든 장식품을 좋아한다",
        "조용한 환경에서 집중력이 높아진다",
        "옛날 추억을 사진으로 남기는 것을 좋아한다",
        "자연의 리듬을 느낀다",
        "손으로 만든 공예를 배우는 것을 즐긴다",
        "특정 순간을 기록하는 것을 좋아한다",
        "자신만의 특별한 가치관을 가지고 있다",
        "손으로 만든 소품을 선물하는 것을 좋아한다",
        "조용한 명상을 즐긴다",
        "옛날 정취를 즐긴다",
        "자연의 소리를 녹음하는 취미가 있다",
        "손으로 만든 작품을 전시하는 것을 좋아한다",
        "특정 분위기의 장소를 찾아다닌다",
        "자신만의 독특한 철학이 있다",
        "손으로 만든 장신구를 좋아한다",
        "조용한 환경에서 영감을 받는다",
        "옛날 감성을 현대적으로 재해석하는 것을 즐긴다",
        "자연의 색깔을 좋아한다",
        "손으로 만든 기념품을 수집한다",
        "특정 시간에 가장 창의적이다",
        "자신만의 특별한 세계관을 가지고 있다",
        "손으로 만든 소품을 소중히 여긴다",
    ],
}


def get_api_key() -> str:
    """API 키를 파일에서 읽어옵니다."""
    try:
        # Streamlit secrets에서 읽기
        if hasattr(st, "secrets") and "openai" in st.secrets and "api_key" in st.secrets["openai"]:
            return st.secrets["openai"]["api_key"]
    except Exception:
        pass
    
    # 환경 변수에서 읽기
    api_key = os.getenv("OPENAI_API_KEY", "")
    if api_key:
        return api_key
    
    # 파일에서 직접 읽기 (fallback)
    try:
        secrets_path = os.path.join(".streamlit", "secrets.toml")
        if os.path.exists(secrets_path):
            with open(secrets_path, "r", encoding="utf-8") as f:
                content = f.read()
                # 간단한 TOML 파싱 (api_key 추출)
                match = re.search(r'api_key\s*=\s*"([^"]+)"', content)
                if match:
                    return match.group(1)
    except Exception:
        pass
    
    return ""


def ensure_session_state() -> None:
    # API 키는 매번 확인 (파일에서 읽어올 수 있으므로)
    if "api_key" not in st.session_state:
        st.session_state["api_key"] = get_api_key()
    else:
        # API 키가 없으면 다시 읽어오기
        current_key = st.session_state.get("api_key", "")
        if not current_key:
            st.session_state["api_key"] = get_api_key()
    
    # 캐릭터 정보는 이미 있으면 유지, 없으면 기본값 설정
    for key, fallback in DEFAULT_FALLBACKS.items():
        if key not in st.session_state:
            st.session_state[key] = fallback
    
    # 스토리와 에러는 기본값만 설정 (이미 있으면 유지)
    if "story" not in st.session_state:
        st.session_state["story"] = ""
    if "error" not in st.session_state:
        st.session_state["error"] = ""
    if "initialized" not in st.session_state:
        st.session_state["initialized"] = False


def apply_random_profile() -> None:
    for key, candidates in RANDOM_PRESETS.items():
        new_value = random.choice(candidates)
        st.session_state[key] = new_value


def sanitize_inputs(raw_inputs: Dict[str, str]) -> Dict[str, str]:
    sanitized: Dict[str, str] = {}
    for key, fallback in DEFAULT_FALLBACKS.items():
        value = raw_inputs.get(key, "").strip()
        sanitized[key] = value if value else fallback
    return sanitized


def build_prompt(inputs: Dict[str, str]) -> str:
    return f"""
다음 캐릭터의 배경 이야기를 한국어로 작성해 주세요.

이름: {inputs['char_name']}
성격: {inputs['char_personality']}
직업: {inputs['char_job']}
특징: {inputs['char_traits']}

요구사항:
- 감정과 서사가 있는 3단락 구조로 작성하되, 각 단락은 2~3문장으로 간결하게 유지합니다.
- 캐릭터의 현재 상황 → 과거의 결정적 사건 → 앞으로의 다짐 순서로 구성합니다.
- 200~260단어 이내로 제한합니다.
- 장황한 수식어는 피하고 명확한 묘사 위주로 작성합니다.
- 캐릭터 설정과 모순되지 않도록 합니다.
"""


def request_story(prompt: str, api_key: str) -> str:
    client = OpenAI(api_key=api_key)
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are a creative writer who crafts immersive yet concise character backstories."},
            {"role": "user", "content": prompt},
        ],
        max_tokens=480,
        temperature=0.8,
        top_p=0.9,
    )
    return response.choices[0].message.content.strip()


def render_story_card(text: str) -> None:
    safe_text = text.replace("\n", "<br>")
    st.markdown(
        f"""
        <div style="
            background-color: #1F3C88;
            color: #F4F6FC;
            border-radius: 16px;
            padding: 24px 28px;
            margin-top: 24px;
            box-shadow: 0 12px 24px rgba(31, 60, 136, 0.3);
            max-width: 720px;
            margin-left: auto;
            margin-right: auto;
        ">
            <h3 style="margin-bottom: 12px; text-align: center;">AI가 만든 백스토리</h3>
            <p style="line-height: 1.7; font-size: 1.05rem;">{safe_text}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def reset_state() -> None:
    for key, fallback in DEFAULT_FALLBACKS.items():
        st.session_state[key] = fallback
    st.session_state["story"] = ""
    st.session_state["error"] = ""


def main() -> None:
    ensure_session_state()

    if not st.session_state["initialized"]:
        apply_random_profile()
        st.session_state["initialized"] = True

    st.title("AI 캐릭터 백스토리 생성기")
    st.caption("입력 → 생성 → 결과 확인까지 한 번에 정리되는 스토리 제작 도구입니다.")

    with st.container():
        st.subheader("랜덤 캐릭터 정보")
        st.caption("버튼을 눌러 새로운 조합을 받아보세요.")
        st.markdown(
            f"""
            - **이름**: {st.session_state['char_name']}
            - **성격**: {st.session_state['char_personality']}
            - **직업**: {st.session_state['char_job']}
            - **특징**: {st.session_state['char_traits']}
            """
        )

        api_key = st.session_state["api_key"]

        col1, col2 = st.columns(2)
        with col1:
            if st.button("랜덤 생성", use_container_width=True):
                apply_random_profile()
                st.session_state["story"] = ""
        with col2:
            if st.button("스토리 생성", use_container_width=True):
                if not api_key:
                    st.session_state["error"] = "OpenAI API Key가 설정되지 않았습니다. .streamlit/secrets.toml 파일을 확인하세요."
                    st.session_state["story"] = ""
                else:
                    try:
                        user_inputs = sanitize_inputs(
                            {
                                "char_name": st.session_state["char_name"],
                                "char_personality": st.session_state["char_personality"],
                                "char_job": st.session_state["char_job"],
                                "char_traits": st.session_state["char_traits"],
                            }
                        )
                        prompt = build_prompt(user_inputs)
                        with st.spinner("감정이 담긴 백스토리를 만드는 중입니다..."):
                            story = request_story(prompt, api_key)
                        st.session_state["story"] = story
                        st.session_state["error"] = ""
                    except Exception as exc:  # pylint: disable=broad-except
                        if "OpenAI" in str(type(exc).__name__) or "openai" in str(exc).lower():
                            st.session_state["error"] = f"OpenAI 오류가 발생했습니다: {exc}"
                        else:
                            st.session_state["error"] = f"예상치 못한 오류가 발생했습니다: {exc}"
                        st.session_state["story"] = ""

    if st.session_state["error"]:
        st.warning(st.session_state["error"])
        if st.button("초기화", key="reset_error"):
            reset_state()

    if st.session_state["story"]:
        render_story_card(st.session_state["story"])
        if st.button("다시 생성하기"):
            if not st.session_state["api_key"]:
                st.session_state["error"] = "OpenAI API Key가 설정되지 않았습니다. .streamlit/secrets.toml 파일을 확인하세요."
                st.session_state["story"] = ""
            else:
                try:
                    current_inputs = sanitize_inputs(
                        {
                            "char_name": st.session_state["char_name"],
                            "char_personality": st.session_state["char_personality"],
                            "char_job": st.session_state["char_job"],
                            "char_traits": st.session_state["char_traits"],
                        }
                    )
                    prompt = build_prompt(current_inputs)
                    with st.spinner("새로운 관점으로 백스토리를 다시 쓰는 중입니다..."):
                        story = request_story(prompt, st.session_state["api_key"])
                    st.session_state["story"] = story
                    st.session_state["error"] = ""
                except Exception as exc:  # pylint: disable=broad-except
                    if "OpenAI" in str(type(exc).__name__) or "openai" in str(exc).lower():
                        st.session_state["error"] = f"OpenAI 오류가 발생했습니다: {exc}"
                    else:
                        st.session_state["error"] = f"예상치 못한 오류가 발생했습니다: {exc}"
                    st.session_state["story"] = ""


if __name__ == "__main__":
    main()



