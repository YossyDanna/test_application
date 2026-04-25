import streamlit as st

from utils.gemini_client import generate_stream

SYSTEM_INSTRUCTION = """あなたは文章要約のスペシャリストです。
原文の重要な情報を漏らさず、指定された形式と分量で簡潔にまとめてください。
原文にない情報を勝手に追加してはいけません。"""


def render():
    st.header("文章要約")
    st.caption("長文を貼り付けると、指定形式で要約します。")

    source_text = st.text_area(
        "要約したい文章",
        height=300,
        max_chars=20000,
        placeholder="記事、議事録、書籍の章など、要約したい文章を貼り付けてください",
    )

    col1, col2, col3 = st.columns(3)
    with col1:
        summary_type = st.selectbox(
            "要約形式",
            ["3行サマリ", "箇条書き", "短い段落", "中程度の段落", "詳細サマリ"],
        )
    with col2:
        purpose = st.selectbox(
            "用途",
            ["概要把握", "プレゼン用", "議事録要約", "学習メモ", "SNSシェア用"],
        )
    with col3:
        language = st.selectbox("出力言語", ["日本語", "英語"])

    model = st.radio(
        "モデル",
        ["gemini-2.5-flash", "gemini-2.5-pro"],
        horizontal=True,
    )

    if st.button("要約する", type="primary", use_container_width=True):
        if not source_text:
            st.error("要約する文章を入力してください")
            return

        prompt = f"""以下の文章を要約してください。

# 要約形式
{summary_type}

# 用途
{purpose}

# 出力言語
{language}

# 原文
{source_text}"""

        st.write_stream(
            generate_stream(
                prompt,
                model=model,
                system_instruction=SYSTEM_INSTRUCTION,
                temperature=0.4,
            )
        )
