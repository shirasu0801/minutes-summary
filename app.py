#!/usr/bin/env python3
"""
議事録テンプレート作成&要約レビューwebアプリ
メインアプリケーションファイル
"""
import os
from flask import Flask, render_template, request, jsonify, send_file
from flask_cors import CORS
from dotenv import load_dotenv
import sqlite3
from datetime import datetime
import json

from templates import get_template, TEMPLATE_TYPES
from ai_summarizer import summarize_minutes

# 環境変数の読み込み
load_dotenv()

app = Flask(__name__)
CORS(app)

# データベースの初期化
DB_PATH = 'minutes.db'

def init_db():
    """データベースを初期化"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS minutes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            template_type TEXT NOT NULL,
            content TEXT NOT NULL,
            summary TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

@app.route('/')
def index():
    """メインページ"""
    return render_template('index.html')

@app.route('/api/templates', methods=['GET'])
def get_templates():
    """テンプレート一覧を取得"""
    return jsonify({
        'templates': [
            {'id': t, 'name': TEMPLATE_TYPES[t]} 
            for t in TEMPLATE_TYPES.keys()
        ]
    })

@app.route('/api/templates/<template_type>', methods=['GET'])
def get_template_content(template_type):
    """指定されたテンプレートの内容を取得"""
    if template_type not in TEMPLATE_TYPES:
        return jsonify({'error': 'Invalid template type'}), 400
    
    template = get_template(template_type)
    return jsonify({'template': template})

@app.route('/api/summarize', methods=['POST'])
def summarize():
    """議事録を要約"""
    data = request.json
    content = data.get('content', '')
    template_type = data.get('template_type', '')
    
    if not content:
        return jsonify({'error': 'Content is required'}), 400
    
    try:
        summary = summarize_minutes(content, template_type)
        return jsonify({'summary': summary})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/save', methods=['POST'])
def save_minutes():
    """議事録を保存"""
    data = request.json
    template_type = data.get('template_type', '')
    content = data.get('content', '')
    summary = data.get('summary', '')
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO minutes (template_type, content, summary)
        VALUES (?, ?, ?)
    ''', (template_type, content, summary))
    conn.commit()
    minutes_id = cursor.lastrowid
    conn.close()
    
    return jsonify({'id': minutes_id, 'message': 'Saved successfully'})

@app.route('/api/download', methods=['POST'])
def download_minutes():
    """議事録をMarkdownファイルとしてダウンロード"""
    data = request.json
    content = data.get('content', '')
    summary = data.get('summary', '')
    template_type = data.get('template_type', 'meeting')
    
    # 完成形の議事録を作成
    full_content = content
    if summary:
        full_content += '\n\n---\n\n## AI要約\n\n' + summary
    
    # 一時ファイルとして保存
    filename = f'minutes_{datetime.now().strftime("%Y%m%d_%H%M%S")}.md'
    filepath = os.path.join('downloads', filename)
    os.makedirs('downloads', exist_ok=True)
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(full_content)
    
    return send_file(filepath, as_attachment=True, download_name=filename)

if __name__ == '__main__':
    init_db()
    os.makedirs('downloads', exist_ok=True)
    app.run(debug=True, host='0.0.0.0', port=5000)
