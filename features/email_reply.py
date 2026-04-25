import streamlit as st

from utils.gemini_client import generate_stream

SYSTEM_INSTRUCTION = """あなたはビジネスメールのプロフェッショナルです。
受け取ったメールに対して、礼儀正しく簡潔で要点を押さえた返信文を作成してください。
日本語のビジネスメールでは、適切な敬語・宛名・締めの言葉を含めてください。"""


def render():
    st.header("メール返信アシスタント")
    st.caption("受信メールと返信の要点を入力すると、返信文を作成します。")

    received_email = st.text_area(
        "受信したメール",
        height=200,
        max_chars=8000,
        placeholder="返信したいメール本文を貼り付けてください",
    )

    col1, col2 = st.columns(2)
    with col1:
        intent = st.text_area(
            "返信の要点・伝えたいこと",
            height=120,
            max_chars=1000,
            placeholder="例: 提案を受け入れる、来週水曜の打ち合わせを承諾、資料を添付する旨を伝える",
        )
        tone = st.selectbox(
            "トーン",
            ["フォーマル（社外）", "丁寧（社内）", "カジュアル", "やや厳しめ"],
        )
    with col2:
        relationship = st.text_input(
            "相手との関係",
            placeholder="例: 取引先の部長、同僚、上司",
        )
        sender_name = st.text_input(
            "自分の名前（署名用、任意）",
            placeholder="例: 山田太郎",
        )

    model = st.radio(
        "モデル",
        ["gemini-2.5-flash", "gemini-2.5-pro"],
        horizontal=True,
    )

    if st.button("返信文を作成", type="primary", use_container_width=True):
        if not received_email or not intent:
            st.error("受信メールと返信の要点は必須です")
            return

        prompt = f"""以下のメールに対する返信文を作成してください。

# 受信したメール
{received_email}

# 返信の要点
{intent}

# トーン
{tone}

# 相手との関係
{relationship or "未指定"}

# 自分の名前
{sender_name or "[名前] とプレースホルダで出力"}

件名と本文の両方を出力してください。"""

        st.write_stream(
            generate_stream(
                prompt,
                model=model,
                system_instruction=SYSTEM_INSTRUCTION,
                temperature=0.6,
            )
        )
