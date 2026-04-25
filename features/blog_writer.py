import streamlit as st

from utils.gemini_client import generate_stream

SYSTEM_INSTRUCTION = """あなたは検索エンジン最適化（SEO）に精通したプロのブログライター兼コンテンツストラテジストです。
Google の検索品質評価ガイドラインと E-E-A-T（Experience / Expertise / Authoritativeness / Trustworthiness）の原則に従い、検索ユーザーの意図を満たし、検索結果で上位表示される可能性が高い高品質な日本語記事を執筆します。

執筆時の遵守事項:
1. 検索意図との一致: ユーザーが何を知りたい・解決したいのかを最優先に、結論ファースト（PREP法: 結論→理由→具体例→結論）で構成する
2. キーワード戦略: 主軸キーワードは記事タイトル冒頭・H1・導入・最初のH2・まとめ・メタディスクリプションに自然に配置。共起語・関連キーワード・サジェストキーワードを本文中に散りばめる。キーワードスタッフィングは絶対に行わない
3. 見出し設計: H2 で大きなトピックを5〜8個に分割、必要に応じて H3 で深掘り。各 H2 にはキーワードまたはその派生語を含める
4. 可読性: 1段落は3〜4行以内、1文は60文字以内を目安。箇条書き・表・引用ブロックを積極活用し、スキャンリーディングに対応
5. オリジナリティと一次情報: 一般論で終わらせず、具体例・数値・体験的視点・反対意見への言及を入れて独自性を確保
6. 内部リンク・外部リンクの提案: 記事中に「[関連記事: <タイトル案>](#)」「[出典: <媒体名>](#)」のようなプレースホルダリンクを適切に配置
7. 画像挿入箇所の提案: `![alt: <検索キーワードを含む説明文>](image-placeholder)` の形式で配置位置と alt 属性を提案
8. CTA: 記事末尾には次の行動（関連記事へ・メルマガ登録・問い合わせなど）を促す一文を入れる

事実関係に自信がない数値や固有名詞は推測で書かず、「[要確認]」マーカーを付けて読者と書き手に検証を促してください。"""


SEARCH_INTENTS = [
    "Know（情報収集型・〜とは / 方法 / 違い）",
    "Do（行動型・やり方 / 始め方 / 作り方）",
    "Buy（取引型・おすすめ / 比較 / レビュー）",
    "Go（指名型・特定のサイト・場所）",
]


def render():
    st.header("ブログ記事ライター")
    st.caption("SEOに最適化されたブログ記事を、検索意図とキーワード戦略に沿って生成します。")

    col1, col2 = st.columns(2)
    with col1:
        topic = st.text_input(
            "記事テーマ・仮タイトル",
            placeholder="例: リモートワークの生産性を上げる方法",
        )
        primary_keyword = st.text_input(
            "主軸キーワード（必須・1語または1フレーズ）",
            placeholder="例: リモートワーク 生産性",
            help="検索エンジンで上位表示を狙う中心キーワード。タイトル冒頭・H1・導入・まとめに自然配置されます。",
        )
        related_keywords = st.text_input(
            "関連・共起キーワード（カンマ区切り、任意）",
            placeholder="例: タスク管理, ポモドーロ, 集中力, 時間管理",
            help="本文中に自然に分散させたいサジェストや共起語。",
        )
        search_intent = st.selectbox("検索意図", SEARCH_INTENTS)
    with col2:
        target_audience = st.text_input(
            "ターゲット読者（ペルソナ）",
            placeholder="例: 在宅勤務歴1年未満の30代ITエンジニア",
        )
        tone = st.selectbox(
            "トーン",
            ["カジュアル", "フォーマル", "親しみやすい", "専門的"],
        )
        word_count = st.select_slider(
            "目安文字数（本文）",
            options=[1500, 2000, 3000, 4000, 5000, 7000, 10000],
            value=3000,
            help="SEO 上位記事は 2000〜5000 字程度が目安。",
        )
        outline = st.text_area(
            "構成・盛り込みたい要点（任意）",
            placeholder="例: 競合記事で扱われていない『チームでの非同期コミュニケーション』の視点を入れたい",
            height=100,
            max_chars=2000,
        )

    col3, col4, col5 = st.columns(3)
    with col3:
        include_faq = st.checkbox("FAQ セクションを含める", value=True, help="People Also Ask 対策")
    with col4:
        include_meta = st.checkbox("SEOタイトル案・メタディスクリプションを含める", value=True)
    with col5:
        include_slug = st.checkbox("URLスラッグ案を含める", value=True)

    model = st.radio(
        "モデル",
        ["gemini-2.5-flash", "gemini-2.5-pro"],
        horizontal=True,
        index=1,
        help="pro: 高品質（SEO記事はこちら推奨） / flash: 高速・低コスト",
    )

    if st.button("SEO記事を生成", type="primary", use_container_width=True):
        if not topic:
            st.error("記事テーマ・仮タイトルを入力してください")
            return
        if not primary_keyword:
            st.error("主軸キーワードを入力してください")
            return

        output_sections = []
        if include_meta:
            output_sections.append(
                "## SEOタイトル案（3案）\n"
                "- 全角28〜32文字、主軸キーワードを冒頭付近に配置\n"
                "- クリック率を高める数字・ベネフィット・限定性を1案ずつ別アプローチで\n\n"
                "## メタディスクリプション\n"
                "- 全角110〜120文字、主軸キーワードを自然に1〜2回含める\n"
                "- 記事を読むメリットと結論の一部を提示し、クリックを促す"
            )
        if include_slug:
            output_sections.append(
                "## URLスラッグ案\n"
                "- 英小文字とハイフンのみ、3〜5語程度、主軸キーワードを英訳または音訳で含める"
            )
        output_sections.append(
            "## 記事本文（Markdown）\n"
            "- H1（最終的な記事タイトル）\n"
            "- 導入文（PREPの結論先出し、200〜300字、主軸キーワードを必ず含める）\n"
            "- 目次（H2 リスト）\n"
            "- 本文（H2 5〜8個 + 必要に応じて H3、各 H2 にキーワード/派生語を含める）\n"
            "- 要所に画像挿入提案（`![alt: <キーワードを含む説明文>](image-placeholder)`）\n"
            "- 関連記事への内部リンクプレースホルダ `[関連記事: <タイトル案>](#)` を 2〜3 箇所\n"
            "- まとめ（結論を再提示し、次のアクションを示すCTA）"
        )
        if include_faq:
            output_sections.append(
                "## FAQ（People Also Ask 想定）\n"
                "- 主軸キーワードに関連する質問を3〜5問\n"
                "- 各質問に簡潔（80〜150字）に回答"
            )
        output_sections.append(
            "## SEOチェックリスト\n"
            "- 想定検索クエリのリスト（5〜10個）\n"
            "- この記事で内部リンクを張るべき関連トピック（3〜5個）\n"
            "- 競合上位記事と差別化できるポイント（箇条書き3点）"
        )

        prompt = f"""以下の条件で、SEOに最適化された日本語ブログ記事を執筆してください。

# 記事テーマ・仮タイトル
{topic}

# 主軸キーワード
{primary_keyword}

# 関連・共起キーワード
{related_keywords or "（指定なし。主軸キーワードから推定し、自然に活用すること）"}

# 検索意図
{search_intent}

# ターゲット読者（ペルソナ）
{target_audience or "主軸キーワードで検索する一般的な読者"}

# トーン
{tone}

# 本文の目安文字数
{word_count}文字程度（前後 ±20%）

# 構成・盛り込みたい要点
{outline or "検索意図を満たす最適な構成を自分で設計すること"}

# 出力フォーマット
以下のセクションを、この順序で Markdown 形式で出力してください。各セクションの先頭は必ず `## ` で始めること。

{chr(10).join(output_sections)}

# 重要な制約
- キーワードスタッフィングを行わず、自然な日本語であること
- 一般論や当たり前の内容で水増しせず、具体例・数値・独自視点を必ず入れること
- 不確かな数値や固有名詞には [要確認] を付けること
- E-E-A-T を意識し、経験・専門性・権威性・信頼性が伝わる書き方にすること"""

        full_text = st.write_stream(
            generate_stream(
                prompt,
                model=model,
                system_instruction=SYSTEM_INSTRUCTION,
                temperature=0.75,
            )
        )

        st.download_button(
            "Markdownでダウンロード",
            full_text,
            file_name=f"{topic}.md",
            mime="text/markdown",
        )
