#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
D3BigData 数据分析脚本
任务1: 画出 ER 关系图
任务2: 时间戳解析（毫秒 → 年月日 时分）
任务3: 按小时汇总指标（平均值、最大值、采样数）
"""

import pandas as pd
from datetime import datetime, timezone, timedelta
import os

# ============================================================
# 数据加载
# ============================================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

host_detail = pd.read_csv(os.path.join(BASE_DIR, "host_detail.dat"), sep="\t")
mod_detail = pd.read_csv(os.path.join(BASE_DIR, "mod_detail.dat"), sep="\t")
disk_tsar = pd.read_csv(os.path.join(BASE_DIR, "disk_tsar.dat"), sep="\t")
pref_tsar = pd.read_csv(os.path.join(BASE_DIR, "pref_tsar.dat"), sep="\t")

print("=" * 70)
print("数据加载完成")
print("=" * 70)
print(f"host_detail : {host_detail.shape[0]} 行 × {host_detail.shape[1]} 列")
print(f"mod_detail  : {mod_detail.shape[0]} 行 × {mod_detail.shape[1]} 列")
print(f"disk_tsar   : {disk_tsar.shape[0]} 行 × {disk_tsar.shape[1]} 列")
print(f"pref_tsar   : {pref_tsar.shape[0]} 行 × {pref_tsar.shape[1]} 列")
print()


# ============================================================
# 任务1: ER 关系图
# ============================================================
print("=" * 70)
print("任务1: ER 关系图")
print("=" * 70)

er_diagram = """
erDiagram
    HOST_DETAIL ||--o{ DISK_TSAR : "hostid (1:N)"
    HOST_DETAIL ||--o{ PREF_TSAR : "hostid (1:N)"
    MOD_DETAIL  ||--o{ DISK_TSAR : "mod (1:N)"
    MOD_DETAIL  ||--o{ PREF_TSAR : "mod (1:N)"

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
        string type     "指标类型(disk/pref)"
        string desc     "指标描述"
        string unit     "单位"
        string tag      "指标标签"
    }

    DISK_TSAR {
        bigint ts       "时间戳(毫秒)"
        string hostid  FK "主机ID"
        string type        "固定=disk"
        string mod      FK "指标名"
        float value        "指标值"
        string tag         "指标标签"
    }

    PREF_TSAR {
        bigint ts       "时间戳(毫秒)"
        string hostid  FK "主机ID"
        string type        "固定=pref"
        string mod      FK "指标名"
        float value        "指标值"
        string tag         "指标标签"
    }
"""

print(er_diagram)

# 将 ER 图保存为文件
with open(os.path.join(BASE_DIR, "er_diagram.mmd"), "w", encoding="utf-8") as f:
    f.write(er_diagram.strip())

print("ER 图已保存至 er_diagram.mmd (Mermaid 格式)")
print()

# 展示关联关系示例
print("--- 关联关系验证 ---")
print(f"host_detail 中的 hostid 数量: {host_detail['hostid'].nunique()}")
print(f"disk_tsar 引用的 hostid 数量: {disk_tsar['hostid'].nunique()}")
print(f"pref_tsar 引用的 hostid 数量: {pref_tsar['hostid'].nunique()}")
print(f"mod_detail 中的 mod 数量: {mod_detail['mod'].nunique()}")
print(f"disk_tsar 引用的 mod 数量: {disk_tsar['mod'].nunique()}")
print(f"pref_tsar 引用的 mod 数量: {pref_tsar['mod'].nunique()}")

# 检查外键完整性
disk_hosts = set(disk_tsar["hostid"].unique())
pref_hosts = set(pref_tsar["hostid"].unique())
detail_hosts = set(host_detail["hostid"].unique())
disk_mods = set(disk_tsar["mod"].unique())
pref_mods = set(pref_tsar["mod"].unique())
detail_mods = set(mod_detail["mod"].unique())

print(f"\ndisk_tsar 中 hostid 是否都在 host_detail 中: {disk_hosts.issubset(detail_hosts)}")
print(f"pref_tsar 中 hostid 是否都在 host_detail 中: {pref_hosts.issubset(detail_hosts)}")
print(f"disk_tsar 中 mod 是否都在 mod_detail 中:     {disk_mods.issubset(detail_mods)}")
print(f"pref_tsar 中 mod 是否都在 mod_detail 中:     {pref_mods.issubset(detail_mods)}")
print()


# ============================================================
# 任务2: 时间戳解析
# ============================================================
print("=" * 70)
print("任务2: 时间戳解析")
print("=" * 70)

# 北京时间时区 UTC+8
TZ_BEIJING = timezone(timedelta(hours=8))

def parse_ts(ts_ms):
    """将毫秒级时间戳解析为北京时间字符串"""
    ts_sec = ts_ms / 1000
    dt = datetime.fromtimestamp(ts_sec, tz=TZ_BEIJING)
    return dt

# 解析函数（向量化）
def parse_ts_vectorized(ts_series):
    """向量化时间戳解析，返回 DataFrame 包含多个时间维度"""
    ts_sec = ts_series.astype("int64") // 1000
    dt = pd.to_datetime(ts_sec, unit="s", utc=True).dt.tz_convert(TZ_BEIJING)
    result = pd.DataFrame({
        "ts_ms": ts_series,
        "datetime": dt,
        "year": dt.dt.year,
        "month": dt.dt.month,
        "day": dt.dt.day,
        "hour": dt.dt.hour,
        "minute": dt.dt.minute,
        "date_str": dt.dt.strftime("%Y-%m-%d"),
        "time_str": dt.dt.strftime("%H:%M:%S"),
        "datetime_str": dt.dt.strftime("%Y-%m-%d %H:%M:%S"),
    })
    return result

# 示例：解析 disk_tsar 的时间戳
print("\n--- disk_tsar 时间戳解析示例（前10条）---")
disk_ts_parsed = parse_ts_vectorized(disk_tsar["ts"])
print(disk_ts_parsed[["ts_ms", "datetime_str", "year", "month", "day", "hour", "minute"]].head(10).to_string(index=False))

# 示例：解析 pref_tsar 的时间戳
print("\n--- pref_tsar 时间戳解析示例（前10条）---")
pref_ts_parsed = parse_ts_vectorized(pref_tsar["ts"])
print(pref_ts_parsed[["ts_ms", "datetime_str", "year", "month", "day", "hour", "minute"]].head(10).to_string(index=False))

# 时间范围
print(f"\ndisk_tsar 时间范围: {disk_ts_parsed['datetime_str'].min()} ~ {disk_ts_parsed['datetime_str'].max()}")
print(f"pref_tsar 时间范围: {pref_ts_parsed['datetime_str'].min()} ~ {pref_ts_parsed['datetime_str'].max()}")

# 采样间隔分析
disk_ts_sorted = disk_tsar["ts"].sort_values().unique()
diffs = pd.Series(disk_ts_sorted[1:] - disk_ts_sorted[:-1])
print(f"\ndisk_tsar 采样间隔统计:")
print(f"  最小间隔: {diffs.min()/1000:.0f} 秒 ({diffs.min()/60000:.1f} 分钟)")
print(f"  最大间隔: {diffs.max()/1000:.0f} 秒 ({diffs.max()/60000:.1f} 分钟)")
print(f"  中位数:   {diffs.median()/1000:.0f} 秒 ({diffs.median()/60000:.1f} 分钟)")
print()


# ============================================================
# 任务3: 按小时汇总指标
# ============================================================
print("=" * 70)
print("任务3: 按小时汇总指标")
print("=" * 70)

def hourly_aggregation(df, label=""):
    """
    按小时汇总指标
    返回按 (hostid, mod, hour_bucket) 分组的统计结果
    """
    # 解析时间戳并提取小时桶
    ts_sec = df["ts"].astype("int64") // 1000
    dt = pd.to_datetime(ts_sec, unit="s", utc=True).dt.tz_convert(TZ_BEIJING)
    hour_bucket = dt.dt.floor("h")  # 截断到小时

    df = df.copy()
    df["hour_bucket"] = hour_bucket
    df["datetime_str"] = dt.dt.strftime("%Y-%m-%d %H:%M:%S")
    df["hour_str"] = hour_bucket.dt.strftime("%Y-%m-%d %H:00")

    # 按 hostid + mod + hour 汇总
    result = df.groupby(["hostid", "mod", "hour_str"]).agg(
        avg_value=("value", "mean"),
        max_value=("value", "max"),
        min_value=("value", "min"),
        sample_count=("value", "count"),
        first_ts=("datetime_str", "min"),
        last_ts=("datetime_str", "max"),
    ).reset_index()

    # 四舍五入
    result["avg_value"] = result["avg_value"].round(2)
    result["max_value"] = result["max_value"].round(2)
    result["min_value"] = result["min_value"].round(2)

    return result

# --- 3.1 磁盘指标按小时汇总 ---
print("\n--- 3.1 磁盘指标(disk_tsar)按小时汇总 ---")
disk_hourly = hourly_aggregation(disk_tsar, "disk")
print(f"汇总结果: {disk_hourly.shape[0]} 行")
print("\n示例（host003 的磁盘指标）:")
disk_host003 = disk_hourly[disk_hourly["hostid"] == "host003"].head(20)
print(disk_host003.to_string(index=False))

# 保存完整结果
disk_hourly.to_csv(os.path.join(BASE_DIR, "disk_hourly_summary.csv"), index=False, encoding="utf-8-sig")
print(f"\n完整磁盘指标汇总已保存至 disk_hourly_summary.csv ({disk_hourly.shape[0]} 行)")

# --- 3.2 性能指标按小时汇总 ---
print("\n--- 3.2 性能指标(pref_tsar)按小时汇总 ---")
pref_hourly = hourly_aggregation(pref_tsar, "pref")
print(f"汇总结果: {pref_hourly.shape[0]} 行")
print("\n示例（host001 的 CPU 使用率指标）:")
pref_host001_cpu = pref_hourly[
    (pref_hourly["hostid"] == "host001") &
    (pref_hourly["mod"] == "cpu_usage")
].head(20)
print(pref_host001_cpu.to_string(index=False))

# 保存完整结果
pref_hourly.to_csv(os.path.join(BASE_DIR, "pref_hourly_summary.csv"), index=False, encoding="utf-8-sig")
print(f"\n完整性能指标汇总已保存至 pref_hourly_summary.csv ({pref_hourly.shape[0]} 行)")

# --- 3.3 汇总统计概览 ---
print("\n--- 3.3 按小时汇总概览 ---")
print(f"\n磁盘指标:")
print(f"  涉及主机数: {disk_hourly['hostid'].nunique()}")
print(f"  涉及指标数: {disk_hourly['mod'].nunique()}")
print(f"  涉及小时数: {disk_hourly['hour_str'].nunique()}")
print(f"  每小时采样数范围: {disk_hourly['sample_count'].min()} ~ {disk_hourly['sample_count'].max()}")
print(f"  每小时采样数均值: {disk_hourly['sample_count'].mean():.1f}")

print(f"\n性能指标:")
print(f"  涉及主机数: {pref_hourly['hostid'].nunique()}")
print(f"  涉及指标数: {pref_hourly['mod'].nunique()}")
print(f"  涉及小时数: {pref_hourly['hour_str'].nunique()}")
print(f"  每小时采样数范围: {pref_hourly['sample_count'].min()} ~ {pref_hourly['sample_count'].max()}")
print(f"  每小时采样数均值: {pref_hourly['sample_count'].mean():.1f}")

# --- 3.4 按小时全局汇总（所有主机+指标合并看整体趋势）---
print("\n--- 3.4 全局按小时趋势（所有主机合并）---")

# 磁盘利用率全局趋势
print("\n磁盘利用率(sda_util)全局每小时趋势:")
disk_util_hourly = disk_hourly[disk_hourly["mod"] == "sda_util"].groupby("hour_str").agg(
    avg_value=("avg_value", "mean"),
    max_value=("max_value", "max"),
    total_samples=("sample_count", "sum"),
).reset_index()
disk_util_hourly["avg_value"] = disk_util_hourly["avg_value"].round(2)
print(disk_util_hourly.to_string(index=False))

# CPU使用率全局趋势
print("\nCPU使用率(cpu_usage)全局每小时趋势:")
pref_cpu_hourly = pref_hourly[pref_hourly["mod"] == "cpu_usage"].groupby("hour_str").agg(
    avg_value=("avg_value", "mean"),
    max_value=("max_value", "max"),
    total_samples=("sample_count", "sum"),
).reset_index()
pref_cpu_hourly["avg_value"] = pref_cpu_hourly["avg_value"].round(2)
print(pref_cpu_hourly.to_string(index=False))

print("\n" + "=" * 70)
print("所有任务完成！")
print("输出文件:")
print("  1. er_diagram.mmd            - ER关系图(Mermaid格式)")
print("  2. disk_hourly_summary.csv   - 磁盘指标按小时汇总")
print("  3. pref_hourly_summary.csv   - 性能指标按小时汇总")
print("=" * 70)