"""
高考报考规划师AI赋能问卷调查系统
"""
import json
import os
from datetime import datetime
from flask import Flask, request, jsonify, render_template_string, send_from_directory
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

DATA_FILE = 'survey_data.json'

def load_data():
    """加载数据"""
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return []

def save_data(data):
    """保存数据"""
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def calculate_stats():
    """计算统计数据"""
    all_data = load_data()
    total = len(all_data)

    if total == 0:
        return {'total': 0, 'questions': {}}

    stats = {
        'total': total,
        'questions': {}
    }

    question_stats = {
        'q1': {'options': {}, 'total': 0},
        'q2': {'options': {}, 'total': 0},
        'q3': {'options': {}, 'total': 0},
        'q4': {'values': [], 'total': 0},
        'q5': {'options': {}, 'total': 0},
        'q6': {'options': {}, 'total': 0},
        'q7': {'options': {}, 'total': 0},
        'q8': {'options': {}, 'total': 0},
        'q9': {'options': {}, 'total': 0},
        'q10': {'options': {}, 'total': 0},
        'q14': {'options': {}, 'total': 0},
        'q15': {'options': {}, 'total': 0},
    }

    for submission in all_data:
        for q_id, answer in submission.items():
            if q_id in question_stats:
                if q_id == 'q4':
                    if answer:
                        question_stats['q4']['values'].append(int(answer))
                        question_stats['q4']['total'] += 1
                elif isinstance(answer, list):
                    question_stats[q_id]['total'] += len(answer)
                    for opt in answer:
                        question_stats[q_id]['options'][opt] = question_stats[q_id]['options'].get(opt, 0) + 1
                elif answer:
                    question_stats[q_id]['options'][answer] = question_stats[q_id]['options'].get(answer, 0) + 1

    for q_id in question_stats:
        if q_id == 'q4' and question_stats[q_id]['values']:
            question_stats[q_id]['average'] = sum(question_stats[q_id]['values']) / len(question_stats[q_id]['values'])
        else:
            question_stats[q_id]['total'] = sum(question_stats[q_id]['options'].values())

    stats['questions'] = question_stats
    stats['recent_submissions'] = all_data[-10:][::-1]
    return stats

@app.route('/')
def index():
    """问卷页面"""
    return send_from_directory('.', '问卷调查.html')

@app.route('/admin')
def admin():
    """管理后台"""
    stats = calculate_stats()

    html = '''
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>问卷数据后台 - 高报规划师AI赋能调查</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: "PingFang SC", "Microsoft YaHei", sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        .container { max-width: 1200px; margin: 0 auto; }
        .header {
            background: white;
            border-radius: 16px;
            padding: 30px;
            margin-bottom: 24px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.1);
            text-align: center;
        }
        .header h1 { color: #333; margin-bottom: 10px; }
        .header .subtitle { color: #666; }
        .stats-cards {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-bottom: 24px;
        }
        .stat-card {
            background: white;
            border-radius: 16px;
            padding: 24px;
            text-align: center;
            box-shadow: 0 10px 40px rgba(0,0,0,0.1);
        }
        .stat-card .number {
            font-size: 48px;
            font-weight: 700;
            background: linear-gradient(135deg, #667eea, #764ba2);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        .stat-card .label { color: #666; margin-top: 8px; }
        .section {
            background: white;
            border-radius: 16px;
            padding: 30px;
            margin-bottom: 24px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.1);
        }
        .section h2 {
            color: #333;
            margin-bottom: 24px;
            padding-bottom: 12px;
            border-bottom: 2px solid #f0f0f0;
        }
        .question-block {
            margin-bottom: 32px;
        }
        .question-block h3 {
            color: #555;
            font-size: 16px;
            margin-bottom: 16px;
        }
        .option-bar {
            display: flex;
            align-items: center;
            margin-bottom: 12px;
        }
        .option-label {
            width: 200px;
            font-size: 14px;
            color: #555;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }
        .bar-container {
            flex: 1;
            height: 24px;
            background: #f5f5f5;
            border-radius: 12px;
            margin: 0 12px;
            overflow: hidden;
        }
        .bar {
            height: 100%;
            background: linear-gradient(90deg, #667eea, #764ba2);
            border-radius: 12px;
            transition: width 0.5s ease;
        }
        .option-count {
            width: 60px;
            text-align: right;
            font-weight: 600;
            color: #667eea;
        }
        .average-box {
            display: inline-block;
            background: linear-gradient(135deg, #667eea, #764ba2);
            color: white;
            padding: 20px 40px;
            border-radius: 12px;
            text-align: center;
        }
        .average-box .num { font-size: 48px; font-weight: 700; }
        .average-box .text { font-size: 14px; opacity: 0.9; }
        .recent-list {
            max-height: 400px;
            overflow-y: auto;
        }
        .recent-item {
            padding: 16px;
            border-bottom: 1px solid #f0f0f0;
        }
        .recent-item:last-child { border-bottom: none; }
        .recent-item .time { color: #999; font-size: 13px; }
        .recent-item .data { margin-top: 8px; font-size: 14px; color: #555; }
        .refresh-btn {
            background: linear-gradient(135deg, #667eea, #764ba2);
            color: white;
            border: none;
            padding: 12px 24px;
            border-radius: 8px;
            cursor: pointer;
            font-size: 14px;
            margin-top: 20px;
        }
        .refresh-btn:hover { opacity: 0.9; }
        @media (max-width: 768px) {
            .option-label { width: 120px; font-size: 12px; }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📊 问卷数据统计后台</h1>
            <p class="subtitle">高考报考规划师AI赋能问卷调查 - 数据汇总</p>
            <p class="subtitle">数据更新时间：''' + datetime.now().strftime('%Y-%m-%d %H:%M:%S') + '''</p>
        </div>

        <div class="stats-cards">
            <div class="stat-card">
                <div class="number">''' + str(stats['total']) + '''</div>
                <div class="label">总提交人数</div>
            </div>
            <div class="stat-card">
                <div class="number">''' + str(len(stats.get('recent_submissions', []))) + '''</div>
                <div class="label">最近10条</div>
            </div>
        </div>

        <div class="section">
            <h2>📈 各题目统计结果</h2>

            <div class="question-block">
                <h3>Q1: 您使用过哪些AI工具？</h3>
                <div id="q1-stats"></div>
            </div>

            <div class="question-block">
                <h3>Q2: 您平时使用AI工具的频率是？</h3>
                <div id="q2-stats"></div>
            </div>

            <div class="question-block">
                <h3>Q3: 您最了解AI工具的哪些功能？</h3>
                <div id="q3-stats"></div>
            </div>

            <div class="question-block">
                <h3>Q4: AI对高考报考规划工作的帮助程度</h3>
                <div id="q4-stats"></div>
            </div>

            <div class="question-block">
                <h3>Q5: 您目前服务的高考报考学生数量大约是？</h3>
                <div id="q5-stats"></div>
            </div>

            <div class="question-block">
                <h3>Q6: 您目前的招生情况如何？</h3>
                <div id="q6-stats"></div>
            </div>

            <div class="question-block">
                <h3>Q7: 您目前主要的获客渠道有哪些？</h3>
                <div id="q7-stats"></div>
            </div>

            <div class="question-block">
                <h3>Q8: 与去年相比，您的招生情况如何？</h3>
                <div id="q8-stats"></div>
            </div>

            <div class="question-block">
                <h3>Q9: 您觉得目前工作中最大的挑战是什么？</h3>
                <div id="q9-stats"></div>
            </div>

            <div class="question-block">
                <h3>Q10: 在日常工作中，哪个环节最耗费您的时间和精力？</h3>
                <div id="q10-stats"></div>
            </div>

            <div class="question-block">
                <h3>Q14: 您希望我们分享内容的频率是？</h3>
                <div id="q14-stats"></div>
            </div>

            <div class="question-block">
                <h3>Q15: 您最感兴趣的分享主题是？</h3>
                <div id="q15-stats"></div>
            </div>
        </div>

        <div class="section">
            <h2>📝 最近提交的问卷</h2>
            <div class="recent-list" id="recent-list">
                ''' + ('暂无数据' if not stats.get('recent_submissions') else '') + '''
            </div>
        </div>

        <div style="text-align: center;">
            <button class="refresh-btn" onclick="location.reload()">🔄 刷新数据</button>
        </div>
    </div>

    <script>
        const stats = ''' + json.dumps(stats, ensure_ascii=False) + ''';

        const optionLabels = {
            q1: {
                'global_llm': 'ChatGPT/Claude/Gemini 等国外大模型',
                'china_llm': 'Kimi/豆包/Deepseek等国内大模型',
                'advanced_app': '小龙虾/扣子/Trae/WorkBuddy等进阶应用',
                'not_used': '目前还没有使用过AI工具'
            },
            q2: {
                'daily': '每天都在用',
                'weekly': '每周几次',
                'monthly': '每月偶尔用',
                'rarely': '基本不用'
            },
            q5: {
                'under_10': '10人以下',
                '11_30': '11-30人',
                '31_50': '31-50人',
                'above_50': '50人以上'
            },
            q6: {
                'none': '还没有收到',
                'few': '刚收了几个',
                'half': '收了一半左右',
                'almost_full': '快收满了',
                'full': '已经收满了'
            },
            q8: {
                'increase': '有明显增长',
                'stable': '基本持平',
                'decrease': '有所下降',
                'worried': '比较担忧，压力较大'
            },
            q14: {
                'daily': '每天分享实用技巧',
                'weekly': '每周2-3次专题分享',
                'weekend': '每周六或日集中分享',
                'monthly': '每月几次重要内容'
            },
            q4_labels: ['完全没用', '有点帮助', '中等帮助', '很有帮助', '革命性变革']
        };

        function renderBarChart(qId, data) {
            const container = document.getElementById(qId + '-stats');
            if (!data || Object.keys(data).length === 0) {
                container.innerHTML = '<p style="color: #999;">暂无数据</p>';
                return;
            }

            let html = '';
            const maxCount = Math.max(...Object.values(data));

            for (const [key, count] of Object.entries(data)) {
                const label = optionLabels[qId]?.[key] || key;
                const percent = maxCount > 0 ? (count / maxCount) * 100 : 0;
                html += `
                    <div class="option-bar">
                        <div class="option-label" title="${label}">${label}</div>
                        <div class="bar-container">
                            <div class="bar" style="width: ${percent}%"></div>
                        </div>
                        <div class="option-count">${count}人</div>
                    </div>
                `;
            }
            container.innerHTML = html;
        }

        function renderScale(data) {
            const container = document.getElementById('q4-stats');
            if (!data || !data.values || data.values.length === 0) {
                container.innerHTML = '<p style="color: #999;">暂无数据</p>';
                return;
            }

            const avg = data.average.toFixed(1);
            const label = optionLabels.q4_labels[Math.round(data.average) - 1] || '';

            container.innerHTML = `
                <div class="average-box">
                    <div class="num">${avg}</div>
                    <div class="text">平均分（${data.values.length}人评价）</div>
                </div>
                <p style="text-align: center; margin-top: 12px; color: #666;">综合评价：${label}</p>
            `;
        }

        function renderRecent() {
            const container = document.getElementById('recent-list');
            if (!stats.recent_submissions || stats.recent_submissions.length === 0) {
                container.innerHTML = '<p style="color: #999; text-align: center;">暂无数据</p>';
                return;
            }

            let html = '';
            stats.recent_submissions.forEach(sub => {
                const time = new Date(sub.submittedAt).toLocaleString('zh-CN');
                html += `
                    <div class="recent-item">
                        <div class="time">提交时间：${time}</div>
                    </div>
                `;
            });
            container.innerHTML = html;
        }

        // 渲染所有图表
        renderBarChart('q1', stats.questions.q1?.options);
        renderBarChart('q2', stats.questions.q2?.options);
        renderBarChart('q3', stats.questions.q3?.options);
        renderScale(stats.questions.q4);
        renderBarChart('q5', stats.questions.q5?.options);
        renderBarChart('q6', stats.questions.q6?.options);
        renderBarChart('q7', stats.questions.q7?.options);
        renderBarChart('q8', stats.questions.q8?.options);
        renderBarChart('q9', stats.questions.q9?.options);
        renderBarChart('q10', stats.questions.q10?.options);
        renderBarChart('q14', stats.questions.q14?.options);
        renderBarChart('q15', stats.questions.q15?.options);
        renderRecent();
    </script>
</body>
</html>
    '''
    return html

@app.route('/api/submit', methods=['POST'])
def submit():
    """提交问卷"""
    data = request.json
    data['submittedAt'] = datetime.now().isoformat()

    all_data = load_data()
    all_data.append(data)
    save_data(all_data)

    return jsonify({'success': True, 'message': '提交成功'})

@app.route('/api/stats')
def get_stats():
    """获取统计数据"""
    return jsonify(calculate_stats())

@app.route('/api/clear', methods=['POST'])
def clear_data():
    """清空数据（带密码保护）"""
    password = request.json.get('password', '')
    if password != 'admin123':  # 默认密码
        return jsonify({'success': False, 'message': '密码错误'}), 401

    save_data([])
    return jsonify({'success': True, 'message': '数据已清空'})

if __name__ == '__main__':
    print('=' * 50)
    print('🚀 高考报考规划师AI赋能问卷系统启动中...')
    print('=' * 50)
    print('📝 问卷地址：http://localhost:5000/')
    print('📊 后台地址：http://localhost:5000/admin')
    print('🔑 后台密码：admin123')
    print('=' * 50)
    app.run(host='0.0.0.0', port=5000, debug=True)
