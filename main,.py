import streamlit as st
import pandas as pd
import numpy as np
import datetime

# ------------------------------
# 페이지 설정 & 핑크 테마 스타일
# ------------------------------
st.set_page_config(
    page_title="서울 기온 랭킹 🌸",
    page_icon="🌡️",
    layout="centered"
)

st.markdown("""
    <style>
    .stApp {
        background-color: #ffe6f0;
    }
    .main-title {
        text-align: center;
        color: #d6336c;
        font-size: 42px;
        font-weight: 800;
        margin-bottom: 0px;
    }
    .sub-title {
        text-align: center;
        color: #a6336c;
        font-size: 18px;
        margin-bottom: 30px;
    }
    .result-box {
        background-color: #ffffff;
        border: 3px solid #f783ac;
        border-radius: 20px;
        padding: 30px;
        text-align: center;
        box-shadow: 3px 3px 15px rgba(214, 51, 108, 0.3);
        margin-top: 20px;
    }
    .rank-number {
        font-size: 60px;
        font-weight: 900;
        color: #d6336c;
    }
    .rank-text {
        font-size: 22px;
        color: #495057;
        margin-top: 10px;
    }
    div.stButton > button {
        background-color: #f783ac;
        color: white;
        border-radius: 12px;
        border: none;
        padding: 10px 24px;
        font-weight: bold;
        font-size: 16px;
    }
    div.stButton > button:hover {
        background-color: #d6336c;
        color: white;
    }
    </style>
""", unsafe_allow_html=True)

st.markdown('<p class="main-title">🌸 서울 기온 랭킹 🌸</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-title">기간을 선택하면, 역대 기온 중 몇 위인지 알려드려요!</p>', unsafe_allow_html=True)


# ------------------------------
# 데이터 불러오기 & 전처리
# ------------------------------
@st.cache_data
def load_data():
    df = pd.read_csv("seoul.csv")

    # 컬럼명 공백 제거
    df.columns = [c.strip() for c in df.columns]

    # 날짜 컬럼의 탭 문자, 공백 제거
    df["날짜"] = df["날짜"].astype(str).str.strip()

    # 빈 날짜(예: 마지막 이상행) 제거
    df = df[df["날짜"] != ""]
    df = df[df["날짜"] != "nan"]

    # 날짜 형식으로 변환 (변환 안되는 행은 제거)
    df["날짜"] = pd.to_datetime(df["날짜"], errors="coerce")
    df = df.dropna(subset=["날짜"])

    # 숫자형 변환
    for col in ["평균기온", "최저기온", "최고기온"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna(subset=["평균기온", "최저기온", "최고기온"])
    df = df.sort_values("날짜").reset_index(drop=True)

    return df


df = load_data()

min_date = df["날짜"].min().date()
max_date = df["날짜"].max().date()

st.write("")

# ------------------------------
# 날짜 선택 (달력 UI)
# ------------------------------
col1, col2 = st.columns(2)
with col1:
    start_date = st.date_input(
        "시작 날짜",
        value=max_date - datetime.timedelta(days=6),
        min_value=min_date,
        max_value=max_date
    )
with col2:
    end_date = st.date_input(
        "종료 날짜",
        value=max_date,
        min_value=min_date,
        max_value=max_date
    )

metric = st.radio(
    "비교할 기온 종류를 선택하세요",
    ["평균기온", "최고기온", "최저기온"],
    horizontal=True
)

analyze = st.button("🔍 랭킹 확인하기")

# ------------------------------
# 랭킹 계산 & 결과 출력
# ------------------------------
if analyze:
    if start_date > end_date:
        st.error("⚠️ 시작 날짜가 종료 날짜보다 늦을 수 없습니다.")
    else:
        # 선택한 기간의 데이터
        mask = (df["날짜"].dt.date >= start_date) & (df["날짜"].dt.date <= end_date)
        selected = df.loc[mask]

        if selected.empty:
            st.warning("선택하신 기간에 해당하는 데이터가 없습니다.")
        else:
            n_days = len(selected)
            selected_avg = selected[metric].mean()

            # 역대 모든 구간(같은 일수 길이)의 평균값 계산 (슬라이딩 윈도우)
            values = df[metric].values
            window_means = pd.Series(values).rolling(window=n_days).mean().dropna().values

            # 겹치지 않게(중복 방지) 하려면 아래처럼 하되, 여기서는 전체 슬라이딩 구간 기준으로 비교
            # 높은 온도일수록 순위가 높다고 가정 (더위 랭킹). 추울 경우 반대로 보고 싶으면 ascending 조정 가능.
            rank = (window_means > selected_avg).sum() + 1
            total = len(window_means)
            percentile = round((1 - (rank - 1) / total) * 100, 2)

            st.markdown(f"""
                <div class="result-box">
                    <div class="rank-text">📅 {start_date} ~ {end_date} ({n_days}일간)</div>
                    <div class="rank-text">선택한 지표: <b>{metric}</b> 평균 <b>{selected_avg:.2f}℃</b></div>
                    <div class="rank-number">{rank}위</div>
                    <div class="rank-text">전체 {total}개 구간 중 상위 {percentile}%</div>
                </div>
            """, unsafe_allow_html=True)

            st.write("")
            st.info("💡 순위는 '선택한 기간과 같은 일수'를 가진 역대 모든 연속 구간과 비교한 결과입니다. (온도가 높을수록 1위에 가까움)")

            with st.expander("📊 선택한 기간의 상세 데이터 보기"):
                st.dataframe(
                    selected[["날짜", "평균기온", "최저기온", "최고기온"]].reset_index(drop=True)
                )
