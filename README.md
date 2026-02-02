# 議事録テンプレート作成&AI要約レビューWebアプリ

## 目次
- [概要](#概要)
- [要件定義](#要件定義)
- [事前準備](#事前準備)
- [インストール](#インストール)
- [設定](#設定)
- [実行方法](#実行方法)
- [フォルダ階層](#フォルダ階層)
- [コード解説](#コード解説)
- [改善ポイント](#改善ポイント)
- [デプロイと運用](#デプロイと運用)

---

## 概要

議事録の構造化と、AIによる自動要約・添削を行うWebアプリケーションです。

### 主な機能
- 会議種別ごとのテンプレート選択（定例会、経営会議、商談）
- Markdown形式のエディタ
- OpenAI API（GPT-3.5-turbo）による「決定事項」「ネクストアクション」の自動抽出・要約
- 議事録のデータベース保存
- 完成形の議事録のMarkdownダウンロード

### 技術スタック
| カテゴリ | 技術 |
|----------|------|
| バックエンド | Python 3.x, Flask 3.0 |
| フロントエンド | HTML5, CSS3, Vanilla JavaScript |
| データベース | SQLite |
| AI | OpenAI API (gpt-3.5-turbo) |
| その他 | Flask-CORS, python-dotenv |

---

## 要件定義

### 機能要件

| ID | 機能 | 説明 |
|----|------|------|
| F01 | テンプレート選択 | 定例会・経営会議・商談の3種類から選択 |
| F02 | テンプレート読込 | 選択したテンプレートをエディタに展開 |
| F03 | 議事録編集 | Markdown形式で議事録を記入・編集 |
| F04 | AI要約 | 議事録から決定事項・ネクストアクションを自動抽出 |
| F05 | 保存 | 議事録をSQLiteデータベースに保存 |
| F06 | ダウンロード | 議事録をMarkdownファイルとしてダウンロード |

### 非機能要件

| ID | 項目 | 要件 |
|----|------|------|
| NF01 | 対応ブラウザ | Chrome, Firefox, Safari, Edge（最新版） |
| NF02 | レスポンシブ | モバイル・タブレット対応 |
| NF03 | 文字コード | UTF-8 |
| NF04 | API応答時間 | AI要約は10秒以内（ネットワーク状況による） |

### APIエンドポイント一覧

| パス | メソッド | 機能 | リクエスト | レスポンス |
|------|----------|------|------------|------------|
| `/` | GET | メインページ表示 | - | HTML |
| `/api/templates` | GET | テンプレート一覧取得 | - | `{templates: [{id, name}]}` |
| `/api/templates/<type>` | GET | テンプレート内容取得 | - | `{template: string}` |
| `/api/summarize` | POST | AI要約実行 | `{content, template_type}` | `{summary: string}` |
| `/api/save` | POST | 議事録保存 | `{template_type, content, summary}` | `{id, message}` |
| `/api/download` | POST | Markdownダウンロード | `{template_type, content, summary}` | ファイル |

### データベーススキーマ

```sql
CREATE TABLE minutes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    template_type TEXT NOT NULL,      -- テンプレート種別
    content TEXT NOT NULL,            -- 議事録本文
    summary TEXT,                     -- AI要約結果
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

---

## 事前準備

### 必要な環境
- Python 3.8以上
- pip（Pythonパッケージマネージャー）
- OpenAI APIキー（AI要約機能を使用する場合）

### OpenAI APIキーの取得方法
1. [OpenAI Platform](https://platform.openai.com/) にアクセス
2. アカウントを作成またはログイン
3. API Keys ページで新しいAPIキーを生成
4. 生成されたキーを安全な場所に保存

---

## インストール

### 1. リポジトリのクローン（または展開）
```bash
cd /path/to/your/projects
git clone <repository-url> minutes-recorder
cd minutes-recorder
```

### 2. 仮想環境の作成と有効化

**Windows (PowerShell)**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**Windows (コマンドプロンプト)**
```cmd
python -m venv venv
.\venv\Scripts\activate.bat
```

**macOS / Linux**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. 依存パッケージのインストール
```bash
pip install -r requirements.txt
```

### 依存パッケージ一覧
| パッケージ | バージョン | 用途 |
|------------|------------|------|
| Flask | 3.0.0 | Webフレームワーク |
| flask-cors | 4.0.0 | CORS対応 |
| openai | 1.3.0 | OpenAI API クライアント |
| python-dotenv | 1.0.0 | 環境変数管理 |
| markdown | 3.5.1 | Markdown処理（将来の拡張用） |

---

## 設定

### 環境変数の設定

1. `.env.example` をコピーして `.env` を作成
```bash
cp .env.example .env
```

2. `.env` ファイルを編集してAPIキーを設定
```env
OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

### 設定ファイル一覧

| ファイル | 説明 |
|----------|------|
| `.env` | 環境変数（APIキーなど）※Git管理外 |
| `.env.example` | 環境変数のサンプル |
| `.gitignore` | Git管理対象外ファイルの指定 |

---

## 実行方法

### 開発サーバーの起動
```bash
python app.py
```

### アクセス
ブラウザで以下のURLにアクセス：
```
http://localhost:5000
```

### 使い方
1. 「会議種別を選択」から会議タイプを選択（定例会/経営会議/商談）
2. 「テンプレートを読み込む」ボタンをクリック
3. エディタにテンプレートが展開されるので、議事録を記入
4. 「AI要約」ボタンをクリックして自動要約を実行
5. 「保存」でデータベースに保存、「ダウンロード」でMarkdownファイルを取得

---

## フォルダ階層

```
minutes-recorder/
├── app.py                 # メインアプリケーション（Flask）
├── templates.py           # 議事録テンプレート定義
├── ai_summarizer.py       # AI要約機能モジュール
├── requirements.txt       # 依存パッケージ一覧
├── README.md              # 本ドキュメント
├── .env                   # 環境変数（※Git管理外）
├── .env.example           # 環境変数サンプル
├── .gitignore             # Git管理対象外設定
├── minutes.db             # SQLiteデータベース（自動生成）
│
├── templates/             # HTMLテンプレート
│   └── index.html         # メインページ
│
├── static/                # 静的ファイル
│   ├── css/
│   │   └── style.css      # スタイルシート
│   └── js/
│       └── app.js         # フロントエンドJavaScript
│
├── downloads/             # ダウンロードファイル出力先（自動生成）
│
└── venv/                  # Python仮想環境（※Git管理外）
```

### 各フォルダの役割

| フォルダ | 説明 |
|----------|------|
| `templates/` | Flaskが使用するJinja2 HTMLテンプレート |
| `static/` | CSS, JavaScript, 画像などの静的ファイル |
| `static/css/` | スタイルシート |
| `static/js/` | クライアントサイドJavaScript |
| `downloads/` | ダウンロード用一時ファイルの保存先 |
| `venv/` | Python仮想環境（依存パッケージ） |

---

## コード解説

### app.py（メインアプリケーション）

Flaskアプリケーションのエントリーポイント。

```python
# 主要な処理フロー
1. 環境変数の読み込み（load_dotenv）
2. Flaskアプリ初期化、CORS設定
3. データベース初期化（init_db）
4. 各APIエンドポイントの定義
5. 開発サーバー起動
```

**主要関数**
| 関数 | 説明 |
|------|------|
| `init_db()` | SQLiteデータベースとテーブルを初期化 |
| `index()` | メインページをレンダリング |
| `get_templates()` | テンプレート一覧をJSON形式で返却 |
| `get_template_content()` | 指定テンプレートの内容を返却 |
| `summarize()` | AI要約APIを呼び出し結果を返却 |
| `save_minutes()` | 議事録をデータベースに保存 |
| `download_minutes()` | Markdownファイルを生成しダウンロード |

---

### templates.py（テンプレート管理）

議事録テンプレートを定義・管理するモジュール。

```python
TEMPLATE_TYPES = {
    'regular': '定例会',
    'management': '経営会議',
    'sales': '商談'
}
```

**主要関数**
| 関数 | 説明 |
|------|------|
| `get_template(template_type)` | 指定されたタイプのMarkdownテンプレートを返却 |

**テンプレート構成**
- 定例会：会議情報、議題、議事内容、決定事項、ネクストアクション
- 経営会議：上記＋承認欄、次回会議予定
- 商談：商談情報、顧客課題、提案内容、顧客反応、次回予定

---

### ai_summarizer.py（AI要約機能）

OpenAI APIを使用した要約機能を提供。

**主要関数**
| 関数 | 説明 |
|------|------|
| `summarize_minutes(content, template_type)` | 議事録をAIで要約し、決定事項・ネクストアクションを抽出 |
| `generate_fallback_summary(content)` | APIキー未設定時のフォールバック応答 |

**AI要約のプロンプト設計**
- システムロール：議事録の要約・分析専門家
- 出力形式：決定事項とネクストアクションを箇条書きで抽出
- 温度設定：0.3（安定した出力のため低めに設定）
- 最大トークン：1000

---

### static/js/app.js（フロントエンド）

クライアントサイドの状態管理とAPI通信を担当。

**状態管理変数**
```javascript
let currentTemplateType = '';  // 選択中のテンプレートタイプ
let currentContent = '';       // エディタの内容
let currentSummary = '';       // AI要約結果
```

**主要関数**
| 関数 | 説明 |
|------|------|
| `loadTemplates()` | 初期化時にテンプレート一覧を取得しセレクトボックスに設定 |
| `loadTemplate()` | 選択されたテンプレートをエディタに読み込み |
| `summarizeContent()` | AI要約APIを呼び出し結果を表示 |
| `saveMinutes()` | 議事録を保存APIに送信 |
| `downloadMinutes()` | ダウンロードAPIを呼び出しファイルを取得 |

---

### static/css/style.css（スタイル）

モノトーン基調のシンプルなデザイン。

**主要スタイル構成**
- リセットCSS・ベーススタイル
- ヘッダー（ダークグレー背景）
- テンプレートセレクター（Flexboxレイアウト）
- エディタセクション（等幅フォント、最小高さ500px）
- 要約セクション（左ボーダーでアクセント）
- レスポンシブ対応（768px以下でモバイルレイアウト）

---

### templates/index.html（HTMLテンプレート）

Jinja2テンプレートを使用したメインページ。

**構成**
```html
<div class="container">
    <header>タイトル</header>
    <main>
        <div class="template-selector">テンプレート選択UI</div>
        <div class="editor-section">Markdownエディタ</div>
        <div class="summary-section">AI要約結果表示</div>
    </main>
</div>
```

---

## 改善ポイント

### セキュリティ

| 優先度 | 項目 | 現状 | 改善案 |
|--------|------|------|--------|
| 高 | 入力検証 | なし | サーバーサイドでのサニタイズ処理追加 |
| 高 | CSRF対策 | なし | Flask-WTFによるCSRFトークン導入 |
| 中 | レート制限 | なし | Flask-Limiterでリクエスト制限 |
| 中 | 認証機能 | なし | ユーザー認証・セッション管理 |

### 機能拡張

| 優先度 | 項目 | 説明 |
|--------|------|------|
| 高 | 議事録一覧表示 | 保存済み議事録の閲覧・検索機能 |
| 高 | 編集・削除機能 | 保存済み議事録の編集・削除 |
| 中 | Markdownプレビュー | リアルタイムプレビュー表示 |
| 中 | テンプレートカスタマイズ | ユーザー独自テンプレートの作成・保存 |
| 中 | エクスポート形式追加 | PDF、Word形式での出力 |
| 低 | AIモデル選択 | GPT-4などの上位モデル選択オプション |

### パフォーマンス

| 項目 | 改善案 |
|------|--------|
| ダウンロードファイル | 一時ファイルの定期削除処理（cron/スケジューラ） |
| データベース | 大量データ対応のためPostgreSQLへの移行検討 |
| フロントエンド | ビルドツール導入（Vite等）によるバンドル最適化 |

### コード品質

| 項目 | 改善案 |
|------|--------|
| テスト | pytest によるユニットテスト・統合テスト追加 |
| 型ヒント | Python型ヒント（typing）の追加 |
| ログ | logging モジュールによる適切なログ出力 |
| エラーハンドリング | カスタム例外クラスとグローバルエラーハンドラー |

---

## デプロイと運用

### デプロイオプション

#### 1. Gunicorn + Nginx（推奨：本番環境）

```bash
# Gunicornのインストール
pip install gunicorn

# 起動
gunicorn -w 4 -b 0.0.0.0:8000 app:app
```

**Nginx設定例**
```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    location /static {
        alias /path/to/minutes-recorder/static;
    }
}
```

#### 2. Docker

```dockerfile
# Dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt gunicorn

COPY . .

EXPOSE 8000
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:8000", "app:app"]
```

```bash
# ビルド・起動
docker build -t minutes-recorder .
docker run -d -p 8000:8000 --env-file .env minutes-recorder
```

#### 3. クラウドサービス

| サービス | 特徴 |
|----------|------|
| Heroku | 簡単デプロイ、無料枠あり |
| Railway | Git連携で自動デプロイ |
| Render | 無料枠あり、SSL自動設定 |
| AWS EC2 | 柔軟な設定、スケーラビリティ |
| Google Cloud Run | サーバーレス、従量課金 |

---

### 運用面のネクストアクション

#### 短期（1-2週間）

- [ ] 本番環境用の設定ファイル作成（`config.py`）
- [ ] 環境変数の整理（DEBUG, SECRET_KEY等）
- [ ] `downloads/`フォルダの定期クリーンアップスクリプト作成
- [ ] 基本的なエラーページ（404, 500）の追加

#### 中期（1-2ヶ月）

- [ ] ユーザー認証機能の実装
- [ ] 議事録一覧・検索機能の追加
- [ ] PostgreSQLへの移行検討
- [ ] CI/CDパイプライン構築（GitHub Actions等）
- [ ] 自動テストの追加

#### 長期（3ヶ月以上）

- [ ] マルチテナント対応（組織・チーム機能）
- [ ] APIドキュメント整備（OpenAPI/Swagger）
- [ ] モニタリング・アラート設定
- [ ] バックアップ・リストア手順の整備
- [ ] SLA策定とインシデント対応フロー

---

### 監視・ログ

```python
# ログ設定例（app.pyに追加）
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('app.log'),
        logging.StreamHandler()
    ]
)
```

### バックアップ

```bash
# SQLiteデータベースのバックアップ
cp minutes.db "backups/minutes_$(date +%Y%m%d_%H%M%S).db"
```

---

## ライセンス

MIT License

## 作者

Shirasu
