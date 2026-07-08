# D3BigData - 服务器监控数据可视化大屏

## 项目简介

基于 MySQL 数据库的服务器监控数据可视化大屏，展示机房分布、硬件型号、CPU/内存/磁盘趋势、网络流量、磁盘IO、主机风险等信息。

## 技术栈

- **数据库**: MySQL 8.0 (Docker)
- **后端**: Python + Flask + PyMySQL
- **前端**: HTML + ECharts 5
- **管理界面**: phpMyAdmin

## 快速开始

### 1. 启动 MySQL 数据库

```bash
# 启动 MySQL 和 phpMyAdmin 容器
docker-compose up -d

# 等待 MySQL 初始化完成 (约30秒)
docker-compose ps
```

### 2. 导入数据

```bash
# 安装依赖
pip install pymysql flask flask-cors

# 导入数据到 MySQL
python import_data.py
```

### 3. 启动 API 服务器

```bash
python app.py
```

### 4. 访问大屏

- **可视化大屏**: http://localhost:5000
- **phpMyAdmin**: http://localhost:8080 (root / root123456)

## 数据库结构

### 维度表
| 表名 | 说明 | 记录数 |
|------|------|--------|
| host_detail | 主机信息 | 20 |
| mod_detail | 指标定义 | 55 |

### 事实表
| 表名 | 说明 | 记录数 |
|------|------|--------|
| disk_tsar | 磁盘时序采样 | 12,000 |
| pref_tsar | 性能时序采样 | 67,200 |

### 汇总表
| 表名 | 说明 |
|------|------|
| disk_hourly_summary | 磁盘指标小时汇总 |
| pref_hourly_summary | 性能指标小时汇总 |

### 视图
| 视图名 | 说明 |
|--------|------|
| v_dc_distribution | 机房主机分布 |
| v_model_distribution | 型号主机分布 |
| v_cpu_trend_daily | CPU 7日趋势 |
| v_alarm_summary | 告警统计 |
| v_host_risk | 主机风险评分 |
| v_disk_io_top10 | 磁盘IO TOP10 |
| v_net_traffic_24h | 网络流量24小时 |

## 大屏模块

| 位置 | 模块 | 说明 |
|------|------|------|
| 左上 | 机房健康分布 | 环形图展示A/B/C/D/E机房主机数量 |
| 左中 | 硬件型号分布 | 环形图展示Dell/HP/Huawei/Lenovo分布 |
| 左下 | 主机风险排行 | 水平条形图TOP10 |
| 中上 | 核心指标7日走势 | CPU/内存/磁盘三条折线 |
| 中下左 | 健康仪表盘 | 半圆仪表盘评分 |
| 中下右 | 主机健康矩阵 | 4×5网格状态 |
| 右上 | 网络流量24H | 堆叠柱状图 |
| 右中 | 磁盘读写TOP10 | 双向条形图 |
| 右下 | 实时告警滚动 | 告警信息流 |

## 文件说明

| 文件 | 说明 |
|------|------|
| docker-compose.yml | Docker 容器编排配置 |
| init.sql | 数据库初始化脚本 |
| import_data.py | 数据导入脚本 |
| app.py | Flask API 服务器 |
| dashboard_mysql.html | MySQL数据源大屏前端 |
| dashboard.html | 静态数据版大屏前端 |

## 数据来源

基于已有数据文件:
- `host_detail.dat` - 主机信息 (TSV)
- `mod_detail.dat` - 指标定义 (TSV)
- `disk_tsar.dat` - 磁盘时序数据 (TSV)
- `pref_tsar.dat` - 性能时序数据 (TSV)
- `disk_hourly_summary.csv` - 磁盘小时汇总
- `pref_hourly_summary.csv` - 性能小时汇总

## 停止服务

```bash
docker-compose down