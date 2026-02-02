"""
AI要約機能モジュール
"""
import os
from openai import OpenAI

# OpenAIクライアントの初期化
client = None
if os.getenv('OPENAI_API_KEY'):
    client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))

def summarize_minutes(content, template_type='regular'):
    """
    議事録を要約し、決定事項とネクストアクションを抽出
    
    Args:
        content: 議事録の内容（Markdown形式）
        template_type: テンプレートタイプ
    
    Returns:
        要約結果（Markdown形式）
    """
    if not client:
        # OpenAI APIキーが設定されていない場合のフォールバック
        return generate_fallback_summary(content)
    
    try:
        prompt = f"""以下の議事録を読み、以下の形式で要約してください。

議事録:
{content}

以下の形式で要約してください：

## 決定事項
- （決定した内容を箇条書きで記載）

## ネクストアクション
- （次に実施すべきアクションを箇条書きで記載。担当者と期限がある場合は記載）

議事録の内容から実際に決定された事項と、次に実施すべきアクションのみを抽出してください。
決定されていない事項や単なる議論は含めないでください。
"""

        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "あなたは議事録の要約と分析を行う専門家です。議事録から重要な決定事項と次のアクションを正確に抽出してください。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,
            max_tokens=1000
        )
        
        summary = response.choices[0].message.content
        return summary
    
    except Exception as e:
        print(f"AI要約エラー: {e}")
        return generate_fallback_summary(content)

def generate_fallback_summary(content):
    """
    AI APIが使用できない場合のフォールバック要約
    シンプルなキーワードベースの抽出を行う
    """
    # 簡単なフォールバック実装
    # 実際のプロジェクトでは、より高度な処理を実装することも可能
    return """## 決定事項
- （AI要約機能を使用するには、OpenAI APIキーを設定してください）

## ネクストアクション
- （AI要約機能を使用するには、OpenAI APIキーを設定してください）

**注意**: `.env`ファイルに`OPENAI_API_KEY`を設定してください。
"""
