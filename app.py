import streamlit as st

from features import blog_writer, email_reply, summarizer

st.set_page_config(
    page_title="AI Writing Tool",
    layout="wide",
)

PAGES = {
    "ブログ記事ライター": blog_writer.render,
    "メール返信アシスタント": email_reply.render,
    "文章要約": summarizer.render,
}

st.sidebar.title("AI Writing Tool")
choice = st.sidebar.radio("機能を選択", list(PAGES.keys()))
st.sidebar.markdown("---")
st.sidebar.caption("Powered by Gemini API")

PAGES[choice]()
