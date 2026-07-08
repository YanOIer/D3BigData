#!/usr/bin/env python

# -*- coding: utf-8 -*-

"""Generate er_diagram.html with proper UTF-8 encoding"""



content = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>D3BigData 数据 ER 关系图</title>
    <script src="https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.min.js"></script>
    <link href="https://fonts.googleapis.com/css2?family=Noto+Sans+SC:wght@400;500;700&display=swap" rel="stylesheet">
    <style>
        :root {
            --primary: #2563eb;
            --primary-dark: #1e40af;
            --primary-light: #dbeafe;
            --accent: #0ea5e9;
            --bg: #f1f5f9;
            --card: #ffffff;
            --text: #1e293b;
            --text-light: #64748b;
            --border: #e2e8f0;
            --shadow: 0 4px 6px -1px rgba(0,0,0,0.08), 0 2px 4px -2px rgba(0,0,0,0.05);
            --shadow-lg: 0 10px 30px -5px rgba(0,0,0,0.12), 0 8px 16px -8px rgba(0,0,0,0.08);
            --radius: 16px;
        }
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: "Noto Sans SC", "Microsoft YaHei", "Segoe UI", sans-serif;
            background: var(--bg);
            color: var(--text);
            min-height: 100vh;
            padding: 40px 20px;
        }

        /* Header */
        .header {
            text-align: center;
            max-width: 1100px;
            margin: 0 auto 36px;
        }
        .header .badge {
            display: inline-block;
            background: var(--primary-light);
            color: var(--primary-dark);
            font-size: 13px;
            font-weight: 600;
            padding: 6px 18px;
            border-radius: 999px;
            margin-bottom: 16px;
            letter-spacing: 1px;
        }
        .header h1 {
            font-size: 38px;
            font-weight: 700;
            background: linear-gradient(135deg, var(--primary), var(--accent));
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            margin-bottom: 10px;
        }
        .header p {
            color: var(--text-light);
            font-size: 16px;
        }

        /* Stats Cards */
        .stats {
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 18px;
            max-width: 1100px;
            margin: 0 auto 40px;
        }
        .stat-card {
            background: var(--card);
            border-radius: var(--radius);
            padding: 24px 20px;
            text-align: center;
            box-shadow: var(--shadow);
            transition: transform 0.2s, box-shadow 0.2s;
            border: 1px solid var(--border);
        }
        .stat-card:hover {
            transform: translateY(-4px);
            box-shadow: var(--shadow-lg);
        }
        .stat-card .icon { font-size: 32px; margin-bottom: 8px; }
        .stat-card .num {
            font-size: 32px;
            font-weight: 700;
            color: var(--primary);
            margin-bottom: 4px;
        }
        .stat-card .label {
            font-size: 13px;
            color: var(--text-light);
            font-weight: 500;
        }

        /* Main Container */
        .container {
            max-width: 1100px;
            margin: 0 auto;
            background: var(--card);
            border-radius: var(--radius);
            box-shadow: var(--shadow-lg);
            overflow: hidden;
            border: 1px solid var(--border);
        }

        /* ER Diagram Section */
        .section {
            padding: 32px 36px;
            border-bottom: 1px solid var(--border);
        }
        .section:last-child { border-bottom: none; }
        .section-title {
            display: flex;
            align-items: center;
            gap: 10px;
            font-size: 20px;
            font-weight: 700;
            color: var(--text);
            margin-bottom: 20px;
        }
        .section-title .dot {
            width: 8px;
            height: 8px;
            border-radius: 50%;
            background: var(--primary);
        }
        .section-title .emoji { font-size: 22px; }

        .mermaid {
            text-align: center;
            padding: 20px;
            background: #fafbfc;
            border-radius: 12px;
            border: 1px solid var(--border);
        }

        /* Tables */
        .table-wrapper {
            overflow-x: auto;
            border-radius: 12px;
            border: 1px solid var(--border);
        }
        table {
            width: 100%;
            border-collapse: collapse;
        }
        th {
            background: linear-gradient(135deg, var(--primary), var(--primary-dark));
            color: white;
            padding: 14px 16px;
            text-align: left;
            font-size: 14px;
            font-weight: 600;
            white-space: nowrap;
        }
        td {
            padding: 12px 16px;
            border-top: 1px solid var(--border);
            font-size: 14px;
        }
        tbody tr:nth-child(even) { background: #f8fafc; }
        tbody tr:hover { background: var(--primary-light); transition: background 0.15s; }

        /* Tags */
        .tag {
            display: inline-block;
            padding: 3px 12px;
            border-radius: 999px;
            font-size: 12px;
            font-weight: 600;
        }
        .tag-dim { background: #dcfce7; color: #166534; }
        .tag-fact { background: #fef3c7; color: #92400e; }

        /* Info Cards */
        .info-grid {
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 16px;
        }
        .info-card {
            padding: 22px;
            border-radius: 12px;
            border: 1px solid var(--border);
        }
        .info-card.blue { background: #eff6ff; border-color: #bfdbfe; }
        .info-card.green { background: #f0fdf4; border-color: #bbf7d0; }
        .info-card.amber { background: #fffbeb; border-color: #fde68a; }
        .info-card .ic-title {
            font-size: 15px;
            font-weight: 700;
            margin-bottom: 8px;
        }
        .info-card.blue .ic-title { color: #1e40af; }
        .info-card.green .ic-title { color: #166534; }
        .info-card.amber .ic-title { color: #92400e; }
        .info-card p { font-size: 14px; color: var(--text); line-height: 1.7; }
        .info-card code {
            background: rgba(0,0,0,0.06);
            padding: 2px 8px;
            border-radius: 6px;
            font-family: "Cascadia Code", "Consolas", monospace;
            font-size: 13px;
        }

        /* Footer */
        .footer {
            text-align: center;
            padding: 24px;
            color: var(--text-light);
            font-size: 13px;
        }

        @media (max-width: 768px) {
            .stats { grid-template-columns: repeat(2, 1fr); }
            .info-grid { grid-template-columns: 1fr; }
            .header h1 { font-size: 28px; }
            .section { padding: 24px 20px; }
        }
    </style>
</head>
<body>

    <!-- Header -->
    <div class="header">
        <span class="badge">D3 BIG DATA</span>
        <h1>数据 ER 关系图与统计分析</h1>
        <p>主机监控数据 · 维度表与事实表关联 · 时间戳解析 · 按小时汇总</p>
    </div>

    <!-- Stats Cards -->
    <div class="stats">
        <div class="stat-card">
            <div class="icon">🖥️</div>
            <div class="num">20</div>
            <div class="label">主机数量</div>
        </div>
        <div class="stat-card">
            <div class="icon">📏</div>
            <div class="num">55</div>
            <div class="label">监控指标</div>
        </div>
        <div class="stat-card">
            <div class="icon">💾</div>
            <div class="num">12,000</div>
            <div class="label">磁盘采样</div>
        </div>
        <div class="stat-card">
            <div class="icon">⚡</div>
            <div class="num">67,200</div>
            <div class="label">性能采样</div>
        </div>
    </div>

    <!-- Main Container -->
    <div class="container">

        <!-- ER Diagram -->
        <div class="section">
            <div class="section-title">
                <span class="dot"></span>
                <span class="emoji">🔗</span>
                ER 关系图
            </div>
            <div class="mermaid">
erDiagram
    HOST_DETAIL ||--o{ DISK_TSAR : "hostid 1toN"
    HOST_DETAIL ||--o{ PREF_TSAR : "hostid 1toN"
    MOD_DETAIL  ||--o{ DISK_TSAR : "mod 1toN"
    MOD_DETAIL  ||--o{ PREF_TSAR : "mod 1toN"
    HOST_DETAIL {
        string hostid PK "主机ID"
        string hostname   "主机名"
        string owner      "负责人"
        string model      "型号"
        string location1  "机房"
        string location2  "机柜"
    }
    MOD_DETAIL {
        string mod  PK "指标名"
        string type     "指标类型"
        string desc     "指标描述"
        string unit     "单位"
        string tag      "指标标签"
    }
    DISK_TSAR {
        bigint ts       "时间戳ms"
        string hostid  FK "主机ID"
        string type        "disk"
        string mod      FK "指标名"
        float value        "指标值"
        string tag         "标签"
    }
    PREF_TSAR {
        bigint ts       "时间戳ms"
        string hostid  FK "主机ID"
        string type        "pref"
        string mod      FK "指标名"
        float value        "指标值"
        string tag         "标签"
    }
            </div>
        </div>

        <!-- 关联关系说明 -->
        <div class="section">
            <div class="section-title">
                <span class="dot"></span>
                <span class="emoji">📊</span>
                关联关系说明
            </div>
            <div class="table-wrapper">
                <table>
                    <thead>
                        <tr><th>维度表</th><th>事实表</th><th>关联字段</th><th>关系类型</th></tr>
                    </thead>
                    <tbody>
                        <tr><td><span class="tag tag-dim">host_detail</span></td><td><span class="tag tag-fact">disk_tsar</span></td><td><code>hostid</code></td><td>1 : N （一台主机 → 多条磁盘采样）</td></tr>
                        <tr><td><span class="tag tag-dim">host_detail</span></td><td><span class="tag tag-fact">pref_tsar</span></td><td><code>hostid</code></td><td>1 : N （一台主机 → 多条性能采样）</td></tr>
                        <tr><td><span class="tag tag-dim">mod_detail</span></td><td><span class="tag tag-fact">disk_tsar</span></td><td><code>mod</code></td><td>1 : N （一个指标定义 → 多条磁盘采样）</td></tr>
                        <tr><td><span class="tag tag-dim">mod_detail</span></td><td><span class="tag tag-fact">pref_tsar</span></td><td><code>mod</code></td><td>1 : N （一个指标定义 → 多条性能采样）</td></tr>
                    </tbody>
                </table>
            </div>
        </div>

        <!-- 数据表说明 -->
        <div class="section">
            <div class="section-title">
                <span class="dot"></span>
                <span class="emoji">📋</span>
                数据表说明
            </div>
            <div class="table-wrapper">
                <table>
                    <thead>
                        <tr><th>表名</th><th>类型</th><th>记录数</th><th>说明</th></tr>
                    </thead>
                    <tbody>
                        <tr><td><span class="tag tag-dim">host_detail</span></td><td>维度表</td><td>20</td><td>20 台服务器的基础信息</td></tr>
                        <tr><td><span class="tag tag-dim">mod_detail</span></td><td>维度表</td><td>55</td><td>55 种监控指标定义</td></tr>
                        <tr><td><span class="tag tag-fact">disk_tsar</span></td><td>事实表</td><td>12,000</td><td>磁盘类时序采样（35 种磁盘指标）</td></tr>
                        <tr><td><span class="tag tag-fact">pref_tsar</span></td><td>事实表</td><td>67,200</td><td>性能类时序采样（20 种性能指标）</td></tr>
                    </tbody>
                </table>
            </div>
        </div>

        <!-- 时间戳与采样 -->
        <div class="section">
            <div class="section-title">
                <span class="dot"></span>
                <span class="emoji">⏰</span>
                时间戳解析与采样
            </div>
            <div class="info-grid">
                <div class="info-card blue">
                    <div class="ic-title">🕐 时间戳格式</div>
                    <p>字段 <code>ts</code> 为毫秒级 Unix 时间戳</p>
                    <p>例：<code>1782835200000</code><br>→ <code>2026-07-01 00:00:00</code>（北京时间 UTC+8）</p>
                </div>
                <div class="info-card green">
                    <div class="ic-title">💾 磁盘采样</div>
                    <p>采样间隔：<strong>5 分钟</strong></p>
                    <p>时间范围：2026-07-01 ~ 2026-08-11</p>
                </div>
                <div class="info-card amber">
                    <div class="ic-title">⚡ 性能采样</div>
                    <p>采样间隔：<strong>1 小时</strong></p>
                    <p>时间范围：2026-07-01 ~ 2026-07-07</p>
                </div>
            </div>
        </div>

        <!-- 按小时汇总 -->
        <div class="section">
            <div class="section-title">
                <span class="dot"></span>
                <span class="emoji">📈</span>
                按小时汇总指标
            </div>
            <div class="info-grid">
                <div class="info-card blue">
                    <div class="ic-title">📊 平均值 (avg)</div>
                    <p>计算每个指标在每小时内所有采样的平均值，反映该小时的整体水平</p>
                </div>
                <div class="info-card green">
                    <div class="ic-title">🔝 最大值 (max)</div>
                    <p>提取每个指标在每小时内的峰值，捕捉突发高峰</p>
                </div>
                <div class="info-card amber">
                    <div class="ic-title">🔢 采样数 (count)</div>
                    <p>统计每小时内该指标的采样点数，验证数据完整性</p>
                </div>
            </div>
        </div>

        <div class="footer">
            Generated by D3BigData Analysis · Python + Pandas + Mermaid
        </div>

    </div>

    <script>
        mermaid.initialize({ startOnLoad: true, theme: 'base', themeVariables: {
            primaryColor: '#dbeafe',
            primaryTextColor: '#1e293b',
            primaryBorderColor: '#2563eb',
            lineColor: '#64748b',
            fontSize: '14px'
        }});
    </script>
</body>
</html>"""


with open('er_diagram.html', 'w', encoding='utf-8') as f:

    f.write(content)


