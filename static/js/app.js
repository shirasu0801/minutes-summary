// アプリケーションの状態管理
let currentTemplateType = '';
let currentContent = '';
let currentSummary = '';

// DOM要素の取得
const templateSelect = document.getElementById('template-type');
const loadTemplateBtn = document.getElementById('load-template-btn');
const editor = document.getElementById('editor');
const summarizeBtn = document.getElementById('summarize-btn');
const saveBtn = document.getElementById('save-btn');
const downloadBtn = document.getElementById('download-btn');
const summarySection = document.getElementById('summary-section');
const summaryContent = document.getElementById('summary-content');

// 初期化
document.addEventListener('DOMContentLoaded', () => {
    loadTemplates();
    setupEventListeners();
});

// テンプレート一覧を読み込む
async function loadTemplates() {
    try {
        const response = await fetch('/api/templates');
        const data = await response.json();
        
        data.templates.forEach(template => {
            const option = document.createElement('option');
            option.value = template.id;
            option.textContent = template.name;
            templateSelect.appendChild(option);
        });
    } catch (error) {
        console.error('テンプレートの読み込みに失敗しました:', error);
        alert('テンプレートの読み込みに失敗しました');
    }
}

// イベントリスナーの設定
function setupEventListeners() {
    loadTemplateBtn.addEventListener('click', loadTemplate);
    summarizeBtn.addEventListener('click', summarizeContent);
    saveBtn.addEventListener('click', saveMinutes);
    downloadBtn.addEventListener('click', downloadMinutes);
    
    // エディタの内容変更を追跡
    editor.addEventListener('input', () => {
        currentContent = editor.value;
    });
}

// テンプレートを読み込む
async function loadTemplate() {
    const templateType = templateSelect.value;
    
    if (!templateType) {
        alert('会議種別を選択してください');
        return;
    }
    
    try {
        const response = await fetch(`/api/templates/${templateType}`);
        const data = await response.json();
        
        editor.value = data.template;
        currentContent = data.template;
        currentTemplateType = templateType;
        
        // 要約セクションを非表示にする
        summarySection.style.display = 'none';
        currentSummary = '';
    } catch (error) {
        console.error('テンプレートの読み込みに失敗しました:', error);
        alert('テンプレートの読み込みに失敗しました');
    }
}

// AI要約を実行
async function summarizeContent() {
    const content = editor.value.trim();
    
    if (!content) {
        alert('議事録の内容を入力してください');
        return;
    }
    
    if (!currentTemplateType) {
        alert('テンプレートを選択してください');
        return;
    }
    
    // ボタンを無効化
    summarizeBtn.disabled = true;
    summarizeBtn.textContent = '要約中...';
    
    // 要約セクションを表示
    summarySection.style.display = 'block';
    summaryContent.textContent = '要約を生成しています...';
    
    try {
        const response = await fetch('/api/summarize', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                content: content,
                template_type: currentTemplateType
            })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            currentSummary = data.summary;
            summaryContent.textContent = data.summary;
        } else {
            throw new Error(data.error || '要約の生成に失敗しました');
        }
    } catch (error) {
        console.error('要約の生成に失敗しました:', error);
        summaryContent.textContent = `エラー: ${error.message}`;
        alert('要約の生成に失敗しました');
    } finally {
        summarizeBtn.disabled = false;
        summarizeBtn.textContent = 'AI要約';
    }
}

// 議事録を保存
async function saveMinutes() {
    const content = editor.value.trim();
    
    if (!content) {
        alert('議事録の内容を入力してください');
        return;
    }
    
    if (!currentTemplateType) {
        alert('テンプレートを選択してください');
        return;
    }
    
    try {
        const response = await fetch('/api/save', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                template_type: currentTemplateType,
                content: content,
                summary: currentSummary
            })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            alert('保存しました');
        } else {
            throw new Error(data.error || '保存に失敗しました');
        }
    } catch (error) {
        console.error('保存に失敗しました:', error);
        alert('保存に失敗しました');
    }
}

// 議事録をダウンロード
async function downloadMinutes() {
    const content = editor.value.trim();
    
    if (!content) {
        alert('議事録の内容を入力してください');
        return;
    }
    
    if (!currentTemplateType) {
        alert('テンプレートを選択してください');
        return;
    }
    
    try {
        const response = await fetch('/api/download', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                template_type: currentTemplateType,
                content: content,
                summary: currentSummary
            })
        });
        
        if (response.ok) {
            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `minutes_${new Date().toISOString().slice(0, 10)}.md`;
            document.body.appendChild(a);
            a.click();
            window.URL.revokeObjectURL(url);
            document.body.removeChild(a);
        } else {
            const data = await response.json();
            throw new Error(data.error || 'ダウンロードに失敗しました');
        }
    } catch (error) {
        console.error('ダウンロードに失敗しました:', error);
        alert('ダウンロードに失敗しました');
    }
}
