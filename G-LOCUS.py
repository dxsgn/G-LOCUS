import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go

# 페이지 설정
st.set_page_config(layout="wide", page_title="G-LOCUS 최종 매칭 엔진")

# 1. 데이터 로드 (요청하신 5대 항목 기준)
@st.cache_data
def get_data():
    data = {
        '도시': ['도쿄 (일본)', '싱가포르', '런던 (영국)', '시드니 (호주)', '뉴욕 (미국)', '방콕 (태국)', '토론토 (캐나다)'],
        '기후': [85, 70, 60, 75, 80, 90, 55],
        '정책': [85, 90, 80, 75, 85, 65, 75],
        '외교': [80, 75, 90, 85, 95, 70, 80],
        '경제': [95, 80, 85, 75, 90, 60, 70],
        '재난': [60, 80, 50, 70, 40, 90, 50]
    }
    return pd.DataFrame(data)

df = get_data()

# 2. UI 레이아웃
st.title("🌍 G-LOCUS: 도시 맞춤형 5대 핵심 가치 매칭")
st.markdown("---")

with st.sidebar:
    st.header("⚙️ 매칭 설정")
    my_city = st.selectbox("현재 나의 위치 (도시 선택)", ['서울', '부산', '강릉'])
    
    st.subheader("1. 해결하고 싶은 기후 문제")
    selected_climate_issues = st.multiselect("최대 3개 선택 (기후 점수 보정)", 
                                             ["기온 상승 대응", "해수면 상승 방어", "에너지 효율화", "강수량 관리"])
    
    st.subheader("2. 5대 가중치 설정")
    w_climate = st.slider("기후 중요도", 0, 100, 20)
    w_policy = st.slider("정책 중요도", 0, 100, 20)
    w_diplomacy = st.slider("외교 중요도", 0, 100, 20)
    w_economy = st.slider("경제 중요도", 0, 100, 20)
    w_disaster = st.slider("재난 관리 중요도", 0, 100, 20)
    
    num_recommend = st.slider("추천할 도시 개수", 1, 5, 3)

# 3. 매칭 로직 처리
df_filtered = df.copy()

# 기후 문제 선택에 따른 '기후' 점수 보정
if selected_climate_issues:
    df_filtered['기후'] = df_filtered['기후'] + (len(selected_climate_issues) * 10)
    df_filtered['기후'] = df_filtered['기후'].clip(0, 100)

# 가중 합산 점수 계산
df_filtered['총점'] = (df_filtered['기후'] * (w_climate/100) + 
                       df_filtered['정책'] * (w_policy/100) + 
                       df_filtered['외교'] * (w_diplomacy/100) + 
                       df_filtered['경제'] * (w_economy/100) + 
                       df_filtered['재난'] * (w_disaster/100))

# 상위 N개 추출
df_final = df_filtered.sort_values(by='총점', ascending=False).head(num_recommend).reset_index(drop=True)

# 4. 결과 출력
st.subheader(f"🏆 {my_city}시를 위한 최적 해외 파트너 도시")

col1, col2 = st.columns([1, 2])

with col1:
    st.write("### 매칭 리스트")
    df_display = df_final[['도시', '총점']].copy()
    df_display.index = range(1, len(df_display) + 1)
    df_display.index.name = '순위'
    st.table(df_display)

with col2:
    fig = go.Figure()
    for i, row in df_final.iterrows():
        fig.add_trace(go.Scatterpolar(
            r=[row['기후'], row['정책'], row['외교'], row['경제'], row['재난']],
            theta=['기후', '정책', '외교', '경제', '재난'],
            fill='toself',
            name=row['도시']
        ))
    fig.update_layout(polar=dict(radialaxis=dict(visible=True, range=[0, 100])), showlegend=True)
    st.plotly_chart(fig)

st.markdown("---")
st.subheader("🏢 상세 협력 제안")

for i, row in df_final.iterrows():
    with st.expander(f"{i+1}위: {row['도시']} 협력 상세 정보"):
        st.write(f"**추천 이유:** {row['도시']}는 {my_city}시가 설정한 5대 가중치(기후, 정책, 외교, 경제, 재난) 기반 분석에서 가장 높은 적합도를 보입니다.")
        st.write(f"- 📈 **지표 점수:** 기후({row['기후']}), 정책({row['정책']}), 외교({row['외교']}), 경제({row['경제']}), 재난({row['재난']})")