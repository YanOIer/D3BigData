-- D3BigData 数据库初始化脚本
-- 基于已有数据文件设计的表结构

CREATE DATABASE IF NOT EXISTS d3bigdata CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE d3bigdata;

-- ==================== 维度表 ====================

-- 主机信息表
DROP TABLE IF EXISTS host_detail;
CREATE TABLE host_detail (
    hostid VARCHAR(20) PRIMARY KEY COMMENT '主机ID',
    hostname VARCHAR(100) COMMENT '主机名',
    owner VARCHAR(50) COMMENT '负责人',
    model VARCHAR(50) COMMENT '服务器型号',
    location1 VARCHAR(50) COMMENT '机房',
    location2 VARCHAR(50) COMMENT '机柜'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='主机信息维度表';

-- 监控指标定义表
DROP TABLE IF EXISTS mod_detail;
CREATE TABLE mod_detail (
    metric_name VARCHAR(50) PRIMARY KEY COMMENT '指标名',
    metric_type VARCHAR(20) COMMENT '指标类型(disk/pref)',
    description VARCHAR(200) COMMENT '指标描述',
    unit VARCHAR(20) COMMENT '单位',
    tag VARCHAR(50) COMMENT '指标标签'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='监控指标定义表';

-- ==================== 事实表 ====================

-- 磁盘时序采样表
DROP TABLE IF EXISTS disk_tsar;
CREATE TABLE disk_tsar (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    ts BIGINT NOT NULL COMMENT '时间戳(毫秒)',
    hostid VARCHAR(20) NOT NULL COMMENT '主机ID',
    type VARCHAR(20) DEFAULT 'disk' COMMENT '类型',
    metric_name VARCHAR(50) NOT NULL COMMENT '指标名',
    value DECIMAL(15,4) COMMENT '指标值',
    tag VARCHAR(100) COMMENT '标签',
    INDEX idx_ts (ts),
    INDEX idx_hostid (hostid),
    INDEX idx_mod (metric_name),
    INDEX idx_ts_hostid (ts, hostid),
    FOREIGN KEY (hostid) REFERENCES host_detail(hostid),
    FOREIGN KEY (metric_name) REFERENCES mod_detail(metric_name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='磁盘时序采样事实表';

-- 性能时序采样表
DROP TABLE IF EXISTS pref_tsar;
CREATE TABLE pref_tsar (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    ts BIGINT NOT NULL COMMENT '时间戳(毫秒)',
    hostid VARCHAR(20) NOT NULL COMMENT '主机ID',
    type VARCHAR(20) DEFAULT 'pref' COMMENT '类型',
    metric_name VARCHAR(50) NOT NULL COMMENT '指标名',
    value DECIMAL(15,4) COMMENT '指标值',
    tag VARCHAR(100) COMMENT '标签',
    INDEX idx_ts (ts),
    INDEX idx_hostid (hostid),
    INDEX idx_mod (metric_name),
    INDEX idx_ts_hostid (ts, hostid),
    FOREIGN KEY (hostid) REFERENCES host_detail(hostid),
    FOREIGN KEY (metric_name) REFERENCES mod_detail(metric_name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='性能时序采样事实表';

-- ==================== 汇总统计表 ====================

-- 磁盘指标小时汇总表
DROP TABLE IF EXISTS disk_hourly_summary;
CREATE TABLE disk_hourly_summary (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    hostid VARCHAR(20) NOT NULL COMMENT '主机ID',
    metric_name VARCHAR(50) NOT NULL COMMENT '指标名',
    hour_str VARCHAR(16) NOT NULL COMMENT '小时标识',
    avg_value DECIMAL(15,4) COMMENT '平均值',
    max_value DECIMAL(15,4) COMMENT '最大值',
    min_value DECIMAL(15,4) COMMENT '最小值',
    sample_count INT COMMENT '采样数',
    first_ts DATETIME COMMENT '最早时间',
    last_ts DATETIME COMMENT '最晚时间',
    INDEX idx_hostid (hostid),
    INDEX idx_mod (metric_name),
    INDEX idx_hour (hour_str),
    INDEX idx_hostid_hour (hostid, hour_str)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='磁盘指标小时汇总表';

-- 性能指标小时汇总表
DROP TABLE IF EXISTS pref_hourly_summary;
CREATE TABLE pref_hourly_summary (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    hostid VARCHAR(20) NOT NULL COMMENT '主机ID',
    metric_name VARCHAR(50) NOT NULL COMMENT '指标名',
    hour_str VARCHAR(16) NOT NULL COMMENT '小时标识',
    avg_value DECIMAL(15,4) COMMENT '平均值',
    max_value DECIMAL(15,4) COMMENT '最大值',
    min_value DECIMAL(15,4) COMMENT '最小值',
    sample_count INT COMMENT '采样数',
    first_ts DATETIME COMMENT '最早时间',
    last_ts DATETIME COMMENT '最晚时间',
    INDEX idx_hostid (hostid),
    INDEX idx_mod (metric_name),
    INDEX idx_hour (hour_str),
    INDEX idx_hostid_hour (hostid, hour_str)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='性能指标小时汇总表';

-- ==================== 统计视图 ====================

-- 各机房主机分布视图
CREATE OR REPLACE VIEW v_dc_distribution AS
SELECT location1 AS datacenter, COUNT(*) AS host_count
FROM host_detail
GROUP BY location1
ORDER BY host_count DESC;

-- 各型号主机分布视图
CREATE OR REPLACE VIEW v_model_distribution AS
SELECT model, COUNT(*) AS host_count
FROM host_detail
GROUP BY model
ORDER BY host_count DESC;

-- CPU 7日趋势视图 (取所有主机平均值)
CREATE OR REPLACE VIEW v_cpu_trend_daily AS
SELECT 
    DATE_FORMAT(hour_str, '%Y-%m-%d') AS trend_date,
    ROUND(AVG(avg_value), 2) AS avg_cpu_idle
FROM pref_hourly_summary
WHERE metric_name = 'cpu_idle'
GROUP BY DATE_FORMAT(hour_str, '%Y-%m-%d')
ORDER BY trend_date;

-- 告警统计视图
CREATE OR REPLACE VIEW v_alarm_summary AS
SELECT 
    hostid,
    CASE 
        WHEN metric_name LIKE '%await%' AND avg_value > 40 THEN 'critical'
        WHEN metric_name LIKE '%await%' AND avg_value > 20 THEN 'warning'
        WHEN metric_name LIKE '%util%' AND avg_value > 80 THEN 'warning'
        ELSE 'info'
    END AS alarm_level,
    COUNT(*) AS alarm_count
FROM disk_hourly_summary
WHERE metric_name LIKE '%await%' AND avg_value > 20
GROUP BY hostid, alarm_level;

-- 主机风险评分视图
CREATE OR REPLACE VIEW v_host_risk AS
SELECT 
    h.hostid,
    h.hostname,
    h.location1,
    ROUND(
        COALESCE(
            (SELECT AVG(100 - p.avg_value) 
             FROM pref_hourly_summary p 
             WHERE p.hostid = h.hostid AND p.metric_name = 'cpu_idle' 
             ORDER BY p.hour_str DESC LIMIT 24), 50
        ), 2
    ) AS risk_score
FROM host_detail h
ORDER BY risk_score DESC;

-- 磁盘IO TOP10 视图
CREATE OR REPLACE VIEW v_disk_io_top10 AS
SELECT 
    SUBSTRING_INDEX(hostid, 'host', -1) AS host_num,
    ROUND(SUM(CASE WHEN metric_name LIKE '%read%' THEN avg_value ELSE 0 END), 2) AS total_read,
    ROUND(SUM(CASE WHEN metric_name LIKE '%write%' THEN avg_value ELSE 0 END), 2) AS total_write
FROM disk_hourly_summary
WHERE metric_name LIKE '%read%' OR metric_name LIKE '%write%'
GROUP BY hostid
ORDER BY total_read + total_write DESC
LIMIT 10;

-- 网络流量24小时视图
CREATE OR REPLACE VIEW v_net_traffic_24h AS
SELECT 
    hour_str,
    ROUND(AVG(CASE WHEN metric_name = 'net_in' THEN avg_value END), 2) AS avg_net_in,
    ROUND(AVG(CASE WHEN metric_name = 'net_out' THEN avg_value END), 2) AS avg_net_out
FROM pref_hourly_summary
WHERE metric_name IN ('net_in', 'net_out')
AND hour_str >= DATE_FORMAT(NOW() - INTERVAL 24 HOUR, '%Y-%m-%d %H:00')
GROUP BY hour_str
ORDER BY hour_str;