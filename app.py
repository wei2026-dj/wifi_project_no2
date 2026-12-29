# app.py
import streamlit as st
import altair as alt

from config import COLLECTION_INTERVAL_MINUTES
from collector import CsvReplayCollector
from processor import process_data

st.set_page_config(page_title="区域人数实时统计",page_icon="🤖", layout="wide")
st.title("沈阳工程学院各区域当前人数实时统计")


@st.cache_resource
def get_collector():
    return CsvReplayCollector('probe_5ap_800data.csv', chunk_size=200)


collector = get_collector()


@st.fragment(run_every=f"{COLLECTION_INTERVAL_MINUTES}m")
def render_panel():
    raw = collector.fetch()
    if raw.empty:
        return

    stats = process_data(raw)
    if stats.empty:
        return

    st.caption(f"更新时间：{stats['统计时间'].iloc[0]}")

    # ================= 开始画图 =================
    # 居中控制：左右各占 2 份，中间占 6 份
    col1, col2, col3 = st.columns([2, 6, 2])

    with col2:
        # 创建 Altair 图表
        chart = alt.Chart(stats).mark_bar(color="#1f77b4").encode(
            x=alt.X('区域名称', sort=None, axis=alt.Axis(labelAngle=0)),  # labelAngle=0 让文字横向显示
            y=alt.Y('当前人数', scale=alt.Scale(domain=(0, 200))),  # 强制 Y 轴刻度为 0 到 200
            tooltip=['区域名称', '当前人数', '饱和度(%)']  # 鼠标悬浮显示更多信息
        ).properties(
            height=400,
            title='各区域当前人数统计'
        )

        # 渲染图表，取消容器宽度撑满
        st.altair_chart(chart, use_container_width=True)
    # ================= 画图结束 =================

    # 表格
    st.dataframe(stats, use_container_width=True)


if st.button("立即刷新"):
    st.rerun()

render_panel()