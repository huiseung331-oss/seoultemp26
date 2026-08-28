import streamlit as st
import pandas as pd
import numpy as np
import datetime

# ------------------------------
# 페이지 설정 & 화려한 핑크 테마 스타일
# ------------------------------
st.set_page_config(
    page_title="서울 기온 랭킹 🌸",
    page_icon="🌡️",
    layout="centered"
)

st.markdown("""
    <style>
    .stApp {
        background: linear-gradient(135deg, #ffe6f0 0%, #ffd6e8 40%, #ffc2dd 100%);
    }
    .main-title {
        text-align: center;
        background: linear-gradient(90deg, #ff4d94, #ff85c0, #d6336c);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 48px;
        font-weight: 900;
        margin-bottom: 0px;
        text-shadow: 2px 2px 10px rgba(255,105,180,0.3);
    }
    .sub-title {
        text-align: center;
        color: #a6336c;
        font-size: 18px;
        margin-bottom: 25px;
    }
    .result-box {
        background: linear-gradient(145deg, #ffffff, #fff0f6);
        border: 3px solid #f783ac;
        border-radius: 24px;
        padding: 35px;
        text-align: center;
        box-shadow: 0px 8px 25px rgba(214, 51, 108, 0.35);
        margin-top: 20px;
        animation: popIn 0.6s ease-out;
    }
    @keyframes popIn {
        0% { transform: scale(0.85); opacity: 0; }
        100% { transform: scale(1); opacity: 1; }
    }
    .rank-number {
        font-size: 70px;
        font-weight: 900;
        background: linear-gradient(90deg, #ff4d94, #d6336c);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .rank-text {
        font-size: 20px;
        color: #495057;
        margin-top: 8px;
    }
    .badge {
        display: inline-block;
        background: #ff4d94;
        color: white;
        padding: 6px 16px;
        border-radius: 20px;
        font-weight: bold;
        font-size: 14px;
        margin-top: 10px;
    }
    div.stButton > button {
        background: linear-gradient(90deg, #ff85c0, #ff4d94);
        color: white;
        border-radius: 14px;
        border: none;
        padding: 12px 28px;
        font-weight: bold;
        font-size: 16px;
        box-shadow: 0px 4px 12px rgba(255, 77, 148, 0.4);
        transition: all 0.2s ease-in-out;
    }
    div.stButton > button:hover {
        background: linear-gradient(90deg, #d6336c, #ff4d94);
        transform: scale(1.05);
    }
    .xmas-card {
        background: linear-gradient(145deg, #ffffff, #fff0f6);
        border: 2px dashed #ff85c0;
        border-radius: 18px;
        padding: 18px;
        margin-bottom: 10px;
        box-shadow: 2px 2px 10px rgba(214, 51, 108, 0.2);
    }
    .xmas-title {
        text-align: center;
        font-size: 34px;
        font-weight: 900;
        color: #d6336c;
        margin-bottom: 10px;
    }
    </style>
""", unsafe_allow_html=True)

st.markdown('<p class="main-title">🌸 서울 기온 랭킹 🌸</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-title">✨ 기간을 선택하면, 역대 기온 중 몇 위인지 알려드려요! ✨</p>', unsafe_allow_html=True)


# ------------------------------
# 데이터 불러오기 & 전처리
# ------------------------------
@st.cache_data
def load_data():
    df = pd.read_csv("seoul.csv")

    df.columns = [c.strip() for c in df.columns]
    df["날짜"] = df["날짜"].astype(str).str.strip()

    df = df[df["날짜"] != ""]
    df = df[df["날짜"] != "nan"]

    df["날짜"] = pd.to_datetime(df["날짜"], errors="coerce")
    df = df.dropna(subset=["날짜"])

    for col in ["평균기온", "최저기온", "최고기온"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna(subset=["평균기온", "최저기온", "최고기온"])
    df = df.sort_values("날짜").reset_index(drop=True)

    return df


df = load_data()

min_date = df["날짜"].min().date()
max_date = df["날짜"].max().date()

# ------------------------------
# 탭 구성
# ------------------------------
tab1, tab2 = st.tabs(["📅 기간 랭킹 조회", "🎄 크리스마스 기온 모아보기"])

# ==============================
# TAB 1: 기간 랭킹 조회
# ==============================
with tab1:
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
        "🌡️ 비교할 기온 종류를 선택하세요",
        ["평균기온", "최고기온", "최저기온"],
        horizontal=True
    )

    analyze = st.button("🔍 랭킹 확인하기")

    if analyze:
        if start_date > end_date:
            st.error("⚠️ 시작 날짜가 종료 날짜보다 늦을 수 없습니다.")
        else:
            mask = (df["날짜"].dt.date >= start_date) & (df["날짜"].dt.date <= end_date)
            selected = df.loc[mask]

            if selected.empty:
                st.warning("선택하신 기간에 해당하는 데이터가 없습니다.")
            else:
                n_days = len(selected)
                selected_avg = selected[metric].mean()

                values = df[metric].values
                window_means = pd.Series(values).rolling(window=n_days).mean().dropna().values

                rank = (window_means > selected_avg).sum() + 1
                total = len(window_means)
                percentile = round((1 - (rank - 1) / total) * 100, 2)

                if percentile >= 90:
                    emoji_badge = "🔥 역대급 더위 구간!"
                elif percentile <= 10:
                    emoji_badge = "❄️ 역대급 추위 구간!"
                else:
                    emoji_badge = "🌤️ 평범한 구간"

                st.markdown(f"""
                    <div class="result-box">
                        <div class="rank-text">📅 {start_date} ~ {end_date} ({n_days}일간)</div>
                        <div class="rank-text">선택한 지표: <b>{metric}</b> 평균 <b>{selected_avg:.2f}℃</b></div>
                        <div class="rank-number">{rank}위</div>
                        <div class="rank-text">전체 {total}개 구간 중 상위 {percentile}%</div>
                        <div class="badge">{emoji_badge}</div>
                    </div>
                """, unsafe_allow_html=True)

                st.write("")
                st.info("💡 순위는 '선택한 기간과 같은 일수'를 가진 역대 모든 연속 구간과 비교한 결과입니다. (온도가 높을수록 1위에 가까움)")

                with st.expander("📊 선택한 기간의 상세 데이터 보기"):
                    st.dataframe(
                        selected[["날짜", "평균기온", "최저기온", "최고기온"]].reset_index(drop=True)
                    )

# ==============================
# TAB 2: 크리스마스 기온 모아보기
# ==============================
with tab2:
    st.markdown('<p class="xmas-title">🎄 역대 크리스마스(12월 25일) 기온 🎅</p>', unsafe_allow_html=True)

    xmas_df = df[(df["날짜"].dt.month == 12) & (df["날짜"].dt.day == 25)].copy()
    xmas_df["연도"] = xmas_df["날짜"].dt.year
    xmas_df = xmas_df.sort_values("연도", ascending=False)

    if xmas_df.empty:
        st.warning("크리스마스 데이터가 없습니다.")
    else:
        hottest = xmas_df.loc[xmas_df["평균기온"].idxmax()]
        coldest = xmas_df.loc[xmas_df["평균기온"].idxmin()]

        col1, col2 = st.columns(2)
        with col1:
            st.markdown(f"""
                <div class="xmas-card">
                    <b>🔥 역대 가장 따뜻한 크리스마스</b><br>
                    {int(hottest['연도'])}년 · 평균 {hottest['평균기온']}℃<br>
                    (최고 {hottest['최고기온']}℃ / 최저 {hottest['최저기온']}℃)
                </div>
            """, unsafe_allow_html=True)
        with col2:
            st.markdown(f"""
                <div class="xmas-card">
                    <b>❄️ 역대 가장 추운 크리스마스</b><br>
                    {int(coldest['연도'])}년 · 평균 {coldest['평균기온']}℃<br>
                    (최고 {coldest['최고기온']}℃ / 최저 {coldest['최저기온']}℃)
                </div>
            """, unsafe_allow_html=True)

        st.write("")
        st.markdown("#### 📈 연도별 크리스마스 평균기온 변화")
        chart_data = xmas_df.sort_values("연도")[["연도", "평균기온"]].set_index("연도")
        st.line_chart(chart_data)

        st.write("")
        st.markdown("#### 📋 연도별 전체 기록")
        st.dataframe(
            xmas_df[["연도", "평균기온", "최저기온", "최고기온"]].reset_index(drop=True)
        )
 
