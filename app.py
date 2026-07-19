import streamlit as st
import pandas as pd

st.set_page_config(page_title="汉字部件语料库", layout="wide")

st.title("📚 汉字常用部件语料库")
st.markdown("包含 **艹、亻、钅、口、木、女、日、氵、忄、扌** 十个部件的汉字数据")

# ---------- 自动识别编码加载数据 ----------
@st.cache_data
def load_data():
    encodings_to_try = ['gb18030', 'gbk', 'utf-8-sig', 'utf-8']
    for enc in encodings_to_try:
        try:
            df = pd.read_csv("十个部件库.csv", encoding=enc, on_bad_lines='skip')
            df = df.dropna(axis=1, how='all')
            if not df.empty:
                return df
        except:
            continue
    st.error("❌ 无法读取数据文件，请检查编码。")
    return pd.DataFrame()

df = load_data()
if df.empty:
    st.warning("⚠️ 数据文件为空或格式有误，请检查 CSV 文件。")
    st.stop()

# ---------- 侧边栏筛选 ----------
st.sidebar.header("🔍 筛选条件")

# 部件多选（默认全选）
parts = df["部件"].unique().tolist()
selected_parts = st.sidebar.multiselect("选择部件（可多选）", parts, default=parts)

# 等级多选（默认全选）
levels = df["汉字等级"].unique().tolist()
selected_levels = st.sidebar.multiselect("选择汉字等级（可多选）", levels, default=levels)

# 搜索框
search_term = st.sidebar.text_input("🔎 搜索汉字或拼音（全库搜索）", "").strip()

# ---------- 核心筛选逻辑 ----------
# 如果搜索框有内容，直接在全部数据中搜索（完全忽略部件和等级）
if search_term:
    mask = (
        df["汉字"].astype(str).str.contains(search_term, case=False, na=False) |
        df["部件名称"].astype(str).str.contains(search_term, case=False, na=False) |
        df["部件含义"].astype(str).str.contains(search_term, case=False, na=False) |
        df["汉字拼音"].astype(str).str.contains(search_term, case=False, na=False)
    )
    filtered_df = df[mask]
else:
    # 否则按部件和等级筛选
    filtered_df = df[df["部件"].isin(selected_parts) & df["汉字等级"].isin(selected_levels)]

# ---------- 统计卡片 ----------
total_hanzi = len(df)
total_parts = df["部件"].nunique()
total_levels = df["汉字等级"].nunique()
filtered_count = len(filtered_df)

col1, col2, col3, col4 = st.columns(4)
col1.metric("📊 总汉字数（全部）", total_hanzi)
col2.metric("🧩 总部件数（全部）", total_parts)
col3.metric("🏷️ 总等级数（全部）", total_levels)
col4.metric("🔍 当前筛选结果", filtered_count)

st.markdown("---")

# ---------- 数据表格 ----------
st.subheader("📋 数据浏览")
if filtered_df.empty:
    st.info("没有匹配的数据，请调整筛选条件或搜索词。")
else:
    st.dataframe(
        filtered_df,
        use_container_width=True,
        height=600,
        column_config={
            "部件": st.column_config.TextColumn("部件"),
            "部件名称": st.column_config.TextColumn("部件名称"),
            "部件含义": st.column_config.TextColumn("部件含义"),
            "汉字": st.column_config.TextColumn("汉字"),
            "汉字拼音": st.column_config.TextColumn("拼音"),
            "汉字等级": st.column_config.TextColumn("等级"),
        }
    )

# ---------- 下载按钮 ----------
csv = filtered_df.to_csv(index=False, encoding="utf-8-sig")
st.download_button(
    label="📥 下载筛选结果 (CSV)",
    data=csv,
    file_name="筛选结果.csv",
    mime="text/csv",
)

# ---------- 随机一条（侧边栏） ----------
st.sidebar.markdown("---")
if st.sidebar.button("🎲 随机一条"):
    if not filtered_df.empty:
        row = filtered_df.sample(n=1).iloc[0]
        st.sidebar.success(
            f"**汉字**：{row['汉字']}（{row['汉字拼音']}）\n\n"
            f"**部件**：{row['部件']}（{row['部件名称']}）\n\n"
            f"**含义**：{row['部件含义']}\n\n"
            f"**等级**：{row['汉字等级']}"
        )
    else:
        st.sidebar.warning("当前筛选结果为空")

st.sidebar.caption("💡 提示：搜索时自动忽略部件和等级筛选，全局匹配。")