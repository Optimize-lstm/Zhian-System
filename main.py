import streamlit as st
import pandas as pd
import numpy as np
import pydeck as pdk
import time

# 页面配置
st.set_page_config(page_title="智安先锋-南昌应急调度系统", layout="wide")


# --- 1. 模拟南昌市大人才库数据 (500人规模) ---
@st.cache_data
def load_nanchang_data():
    np.random.seed(42)
    # 南昌八一广场坐标：28.6757, 115.8916
    center_lat, center_lon = 28.6757, 115.8916
    n_volunteers = 500

    data = pd.DataFrame({
        '姓名': [f"先锋-{i:03d}" for i in range(1, n_volunteers + 1)],
        'lat': np.random.normal(center_lat, 0.005, n_volunteers),
        'lon': np.random.normal(center_lon, 0.005, n_volunteers),
        '技能': np.random.choice(['医疗急救', '消防灭火', '心理疏导', '技术支援', '物资调配'], n_volunteers),
        '职级': np.random.choice(['初级', '中级', '高级', '专家'], n_volunteers, p=[0.5, 0.3, 0.15, 0.05]),
        '历史响应': np.random.uniform(0.7, 1.0, n_volunteers),
        '心理韧性': np.random.randint(60, 100, n_volunteers),
        '当前状态': np.random.choice(['一级待命', '忙碌', '休假'], n_volunteers, p=[0.7, 0.2, 0.1])
    })
    return data, center_lat, center_lon


df, c_lat, c_lon = load_nanchang_data()

# --- 2. 侧边栏：精准控制与权重 ---
st.sidebar.header("📊 调度指挥控制台")
dispatch_count = st.sidebar.slider("🚨 拟征调先锋人数", 1, 15, 5)

st.sidebar.markdown("---")
st.sidebar.subheader("⚖️ HR-数智算法权重")
w_skill = st.sidebar.slider("核心技能匹配", 0.0, 1.0, 0.5)
w_dist = st.sidebar.slider("地理距离近便", 0.0, 1.0, 0.3)
w_rank = st.sidebar.slider("专业职级权重", 0.0, 1.0, 0.2)

# --- 3. 主界面 ---
st.title("🛡️ 智安先锋：基层应急人力资源智能调度系统")
st.caption("演示区域：南昌市东湖区/西湖区 (八一广场片区)")

col1, col2 = st.columns([1, 2.5])

with col1:
    st.markdown("### 01 事件触发")
    event_type = st.selectbox("事件类型", ["急性呼吸道急救", "老旧小区火警", "突发心理危机", "电网突发故障"])
    # 模拟事件发生点
    event_lat, event_lon = 28.677, 115.893

    st.error(f"**当前警情：** {event_type}\n\n**地理位置：** 南昌百货大楼周边")

    trigger_btn = st.button("🔴 执行算法匹配", use_container_width=True, type="primary")

# --- 4. 核心调度算法逻辑 ---
if trigger_btn:
    with st.spinner('算法检索中...'):
        time.sleep(0.8)

        # 内部逻辑：指标计算
        skill_req = {"急性呼吸道急救": "医疗急救", "老旧小区火警": "消防灭火", "突发心理危机": "心理疏导",
                     "电网突发故障": "技术支援"}[event_type]

        # 距离计算
        df['dist'] = np.sqrt((df['lat'] - event_lat) ** 2 + (df['lon'] - event_lon) ** 2)
        df['skill_score'] = df['技能'].apply(lambda x: 1 if x == skill_req else 0)

        # 复合评分 Score
        df['final_score'] = (
                w_skill * df['skill_score'] +
                w_dist * (1 - df['dist'] / df['dist'].max()) +
                w_rank * (df['心理韧性'] / 100)
        )

        # 筛选符合条件且在岗的人
        ready_df = df[df['当前状态'] == '一级待命'].copy()
        top_candidates = ready_df.sort_values(by='final_score', ascending=False).head(dispatch_count)
        other_volunteers = df[~df['姓名'].isin(top_candidates['姓名'])]

    with col2:
        st.markdown(f"### 02&03 精准匹配与编组 (共检测到 {len(df)} 名先锋)")

        # 地图高亮逻辑
        view_state = pdk.ViewState(latitude=event_lat, longitude=event_lon, zoom=15, pitch=45)

        # 图层1：背景志愿者 (大量，灰色，半透明)
        layer_back = pdk.Layer(
            "ScatterplotLayer", data=other_volunteers, get_position='[lon, lat]',
            get_color='[200, 200, 200, 100]', get_radius=15,
        )

        # 图层2：高亮最符合人员 (大，蓝色，高亮)
        layer_high = pdk.Layer(
            "ScatterplotLayer", data=top_candidates, get_position='[lon, lat]',
            get_color='[0, 100, 255, 255]', get_radius=40, pickable=True
        )

        # 图层3：事件点 (红色)
        layer_event = pdk.Layer(
            "ScatterplotLayer", data=pd.DataFrame({'lat': [event_lat], 'lon': [event_lon]}),
            get_position='[lon, lat]', get_color='[255, 0, 0, 255]', get_radius=60
        )

        st.pydeck_chart(pdk.Deck(layers=[layer_back, layer_high, layer_event], initial_view_state=view_state))

        st.success(f"✅ 系统已锁定距离最近、技能最匹配的 {dispatch_count} 名先锋！")
        st.dataframe(top_candidates[['姓名', '职级', '技能', '心理韧性', 'final_score']], use_container_width=True)

    # --- 5. 政策与激励闭环 ---
    st.markdown("---")
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("### 04 响应路径")
        if st.button("📤 发送强制征调令 (5G消息)", use_container_width=True):
            st.toast("指令已下达，南昌应急指挥中心同步监控中...")
            st.info("手机端反馈：3名先锋已过八一广场中山路口，预计抵达：120秒")
            st.balloons()

    with c2:
        st.markdown("### 05 激励政策闭环 (HR专业赋能)")
        with st.expander("查看本次任务『硬核』奖励清单", expanded=True):
            st.write("💰 **经济激励：** 应急岗位津贴 ¥120 (实时结算至数字人民币钱包)")
            st.write("📈 **职业发展：** 计入『智安职级』年度考评，本次权重 +15%")
            st.write("🏛️ **政策红利：** 纳入江西省『社会治理贡献荣誉人才』，考编优先推荐")
            st.write("🏥 **福利保障：** 任务期间自动触发 500 万额度专属人身意外险")

else:
    st.warning("👈 请在左侧控制台配置派单规模并点击『执行算法匹配』。")