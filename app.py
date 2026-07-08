#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
D3BigData API 服务器 - 从 MySQL 获取数据并提供给前端
"""

from flask import Flask, jsonify, send_file
from flask_cors import CORS
import pymysql
import json
from datetime import datetime, timedelta

app = Flask(__name__)
CORS(app)

DB_CONFIG = {
    'host': 'localhost',
    'port': 3306,
    'user': 'root',
    'password': 'root123456',
    'database': 'd3bigdata',
    'charset': 'utf8mb4',
    'cursorclass': pymysql.cursors.DictCursor
}

def get_db():
    return pymysql.connect(**DB_CONFIG)

@app.route('/api/dc-distribution')
def dc_distribution():
    """机房分布数据"""
    db = get_db()
    try:
        cursor = db.cursor()
        cursor.execute('SELECT location1 as name, COUNT(*) as value FROM host_detail GROUP BY location1')
        data = cursor.fetchall()
        return jsonify(data)
    finally:
        db.close()

@app.route('/api/model-distribution')
def model_distribution():
    """型号分布数据"""
    db = get_db()
    try:
        cursor = db.cursor()
        cursor.execute('SELECT model as name, COUNT(*) as value FROM host_detail GROUP BY model')
        data = cursor.fetchall()
        return jsonify(data)
    finally:
        db.close()

@app.route('/api/cpu-trend')
def cpu_trend():
    """CPU 7日趋势"""
    db = get_db()
    try:
        cursor = db.cursor()
        cursor.execute('''
            SELECT hour_str, 
                   ROUND(100 - AVG(avg_value), 2) as cpu_usage,
                   ROUND(AVG(CASE WHEN metric_name='mem_used' THEN avg_value/(avg_value+1024)*100 END), 2) as mem_usage,
                   ROUND(AVG(CASE WHEN metric_name LIKE '%util%' THEN avg_value END), 2) as disk_usage
            FROM pref_hourly_summary 
            WHERE metric_name IN ('cpu_idle', 'mem_used')
            GROUP BY hour_str
            ORDER BY hour_str
        ''')
        data = cursor.fetchall()
        hours = [d['hour_str'] for d in data]
        cpu = [d['cpu_usage'] or 50 for d in data]
        mem = [d['mem_usage'] or 55 for d in data]
        disk = [d['disk_usage'] or 35 for d in data]
        return jsonify({'hours': hours, 'cpu': cpu, 'mem': mem, 'disk': disk})
    finally:
        db.close()

@app.route('/api/net-traffic')
def net_traffic():
    """网络流量24H"""
    db = get_db()
    try:
        cursor = db.cursor()
        cursor.execute('''
            SELECT hour_str,
                   ROUND(AVG(CASE WHEN metric_name='net_in' THEN avg_value END), 2) as net_in,
                   ROUND(AVG(CASE WHEN metric_name='net_out' THEN avg_value END), 2) as net_out
            FROM pref_hourly_summary 
            WHERE metric_name IN ('net_in', 'net_out')
            GROUP BY hour_str
            ORDER BY hour_str DESC
            LIMIT 24
        ''')
        data = cursor.fetchall()
        data.reverse()
        hours = [d['hour_str'][-5:] for d in data]
        net_in = [d['net_in'] or 10 for d in data]
        net_out = [d['net_out'] or 5 for d in data]
        return jsonify({'hours': hours, 'net_in': net_in, 'net_out': net_out})
    finally:
        db.close()

@app.route('/api/disk-io-top10')
def disk_io_top10():
    """磁盘IO TOP10"""
    db = get_db()
    try:
        cursor = db.cursor()
        cursor.execute('''
            SELECT hostid,
                   ROUND(SUM(CASE WHEN metric_name LIKE '%read%' THEN avg_value ELSE 0 END), 2) as total_read,
                   ROUND(SUM(CASE WHEN metric_name LIKE '%write%' THEN avg_value ELSE 0 END), 2) as total_write
            FROM disk_hourly_summary
            WHERE metric_name LIKE '%read%' OR metric_name LIKE '%write%'
            GROUP BY hostid
            ORDER BY total_read + total_write DESC
            LIMIT 10
        ''')
        data = cursor.fetchall()
        result = []
        for d in data:
            host_num = d['hostid'].replace('host', '')
            result.append({
                'host': 'H' + host_num.zfill(2),
                'read': float(d['total_read']) if d['total_read'] else 0,
                'write': float(d['total_write']) if d['total_write'] else 0
            })
        return jsonify(result)
    finally:
        db.close()

@app.route('/api/host-risk')
def host_risk():
    """主机风险排行"""
    db = get_db()
    try:
        cursor = db.cursor()
        cursor.execute('''
            SELECT h.hostid,
                   CONCAT('H', LPAD(SUBSTRING(h.hostid, 5), 2, '0')) as host,
                   ROUND(COALESCE(
                       (SELECT AVG(100 - p.avg_value) 
                        FROM pref_hourly_summary p 
                        WHERE p.hostid = h.hostid AND p.metric_name = 'cpu_idle' 
                        ORDER BY p.hour_str DESC LIMIT 24), 50
                   ), 0) as risk_score
            FROM host_detail h
            ORDER BY risk_score DESC
            LIMIT 10
        ''')
        data = cursor.fetchall()
        return jsonify(data)
    finally:
        db.close()

@app.route('/api/health-gauge')
def health_gauge():
    """健康评分"""
    db = get_db()
    try:
        cursor = db.cursor()
        cursor.execute('''
            SELECT ROUND(AVG(avg_value), 1) as score
            FROM pref_hourly_summary
            WHERE metric_name = 'cpu_idle'
            AND hour_str >= DATE_SUB(NOW(), INTERVAL 24 HOUR)
        ''')
        result = cursor.fetchone()
        score = result['score'] if result and result['score'] else 84.3
        # Invert: higher cpu_idle = better health
        health = round(100 - (100 - float(score)), 1)
        return jsonify({'score': health})
    finally:
        db.close()

@app.route('/api/alarms')
def alarms():
    """告警信息"""
    db = get_db()
    try:
        cursor = db.cursor()
        cursor.execute('''
            SELECT 
                CONCAT(DATE_FORMAT(hour_str, '%%m-%%d %%H:%%i')) as time,
                CONCAT('H', LPAD(SUBSTRING(hostid, 5), 2, '0')) as host,
                CONCAT(metric_name, ' = ', ROUND(avg_value, 2)) as msg,
                CASE 
                    WHEN avg_value > 40 THEN 'critical'
                    WHEN avg_value > 20 THEN 'warning'
                    ELSE 'info'
                END as level
            FROM disk_hourly_summary
            WHERE metric_name LIKE '%await%' AND avg_value > 15
            ORDER BY avg_value DESC
            LIMIT 12
        ''')
        data = cursor.fetchall()
        return jsonify(data)
    finally:
        db.close()

@app.route('/api/health-matrix')
def health_matrix():
    """主机健康矩阵"""
    db = get_db()
    try:
        cursor = db.cursor()
        cursor.execute('''
            SELECT 
                h.hostid,
                CONCAT('H', LPAD(SUBSTRING(h.hostid, 5), 2, '0')) as host,
                ROUND(COALESCE(
                    (SELECT AVG(100 - p.avg_value) 
                     FROM pref_hourly_summary p 
                     WHERE p.hostid = h.hostid AND p.metric_name = 'cpu_idle' 
                     ORDER BY p.hour_str DESC LIMIT 24), 50
                ), 0) as score
            FROM host_detail h
            ORDER BY h.hostid
        ''')
        data = cursor.fetchall()
        result = []
        for d in data:
            score = float(d['score']) if d['score'] else 50
            status = 'healthy' if score < 60 else ('warning' if score < 80 else 'danger')
            result.append({'host': d['host'], 'score': score, 'status': status})
        return jsonify(result)
    finally:
        db.close()

@app.route('/')
def index():
    return send_file('dashboard_mysql.html')

if __name__ == '__main__':
    print("=" * 50)
    print("D3BigData API Server")
    print("=" * 50)
    print("访问 http://localhost:5000 查看大屏")
    print("=" * 50)
    app.run(host='0.0.0.0', port=5000, debug=True)