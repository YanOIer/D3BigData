#!/usr/bin/env python
# -*- coding: utf-8 -*-

import pymysql
import csv

DB_CONFIG = {
    'host': 'localhost',
    'port': 3306,
    'user': 'root',
    'password': 'root123456',
    'database': 'd3bigdata',
    'charset': 'utf8mb4',
    'cursorclass': pymysql.cursors.DictCursor
}

def get_connection():
    return pymysql.connect(**DB_CONFIG)

def import_host_detail(conn):
    print("Importing host_detail.dat ...")
    cursor = conn.cursor()
    with open('host_detail.dat', 'r', encoding='utf-8') as f:
        reader = csv.reader(f, delimiter='\t')
        next(reader)
        for row in reader:
            if len(row) >= 6:
                cursor.execute(
                    "INSERT INTO host_detail (hostid, hostname, owner, model, location1, location2) VALUES (%s, %s, %s, %s, %s, %s)",
                    row[:6])
    conn.commit()
    cursor.execute('SELECT COUNT(*) as cnt FROM host_detail')
    count = cursor.fetchone()
    print(f"  Imported {count['cnt']} host records")

def import_mod_detail(conn):
    print("Importing mod_detail.dat ...")
    cursor = conn.cursor()
    with open('mod_detail.dat', 'r', encoding='utf-8') as f:
        reader = csv.reader(f, delimiter='\t')
        next(reader)
        for row in reader:
            if len(row) >= 5:
                cursor.execute(
                    "INSERT INTO mod_detail (metric_name, metric_type, description, unit, tag) VALUES (%s, %s, %s, %s, %s)",
                    row[:5])
    conn.commit()
    cursor.execute('SELECT COUNT(*) as cnt FROM mod_detail')
    count = cursor.fetchone()
    print(f"  Imported {count['cnt']} metric definitions")

def import_disk_tsar(conn):
    print("Importing disk_tsar.dat ...")
    cursor = conn.cursor()
    batch = []
    batch_size = 1000
    with open('disk_tsar.dat', 'r', encoding='utf-8') as f:
        reader = csv.reader(f, delimiter='\t')
        next(reader)
        for row in reader:
            if len(row) >= 6:
                try:
                    batch.append((
                        int(row[0]), row[1], row[2], row[3],
                        float(row[4]) if row[4] else 0.0, row[5]
                    ))
                except (ValueError, IndexError):
                    continue
                if len(batch) >= batch_size:
                    cursor.executemany(
                        "INSERT INTO disk_tsar (ts, hostid, type, metric_name, value, tag) VALUES (%s, %s, %s, %s, %s, %s)",
                        batch)
                    conn.commit()
                    batch = []
    if batch:
        cursor.executemany(
            "INSERT INTO disk_tsar (ts, hostid, type, metric_name, value, tag) VALUES (%s, %s, %s, %s, %s, %s)",
            batch)
        conn.commit()
    cursor.execute('SELECT COUNT(*) as cnt FROM disk_tsar')
    count = cursor.fetchone()
    print(f"  Imported {count['cnt']} disk samples")

def import_pref_tsar(conn):
    print("Importing pref_tsar.dat ...")
    cursor = conn.cursor()
    batch = []
    batch_size = 1000
    with open('pref_tsar.dat', 'r', encoding='utf-8') as f:
        reader = csv.reader(f, delimiter='\t')
        next(reader)
        for row in reader:
            if len(row) >= 6:
                try:
                    batch.append((
                        int(row[0]), row[1], row[2], row[3],
                        float(row[4]) if row[4] else 0.0, row[5]
                    ))
                except (ValueError, IndexError):
                    continue
                if len(batch) >= batch_size:
                    cursor.executemany(
                        "INSERT INTO pref_tsar (ts, hostid, type, metric_name, value, tag) VALUES (%s, %s, %s, %s, %s, %s)",
                        batch)
                    conn.commit()
                    batch = []
    if batch:
        cursor.executemany(
            "INSERT INTO pref_tsar (ts, hostid, type, metric_name, value, tag) VALUES (%s, %s, %s, %s, %s, %s)",
            batch)
        conn.commit()
    cursor.execute('SELECT COUNT(*) as cnt FROM pref_tsar')
    count = cursor.fetchone()
    print(f"  Imported {count['cnt']} perf samples")

def import_disk_hourly(conn):
    print("Importing disk_hourly_summary.csv ...")
    cursor = conn.cursor()
    with open('disk_hourly_summary.csv', 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        next(reader)
        for row in reader:
            if len(row) >= 8:
                cursor.execute(
                    "INSERT INTO disk_hourly_summary (hostid, metric_name, hour_str, avg_value, max_value, min_value, sample_count, first_ts, last_ts) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)",
                    (row[0], row[1], row[2],
                     float(row[3]), float(row[4]), float(row[5]),
                     int(row[6]), row[7], row[8]))
    conn.commit()
    cursor.execute('SELECT COUNT(*) as cnt FROM disk_hourly_summary')
    count = cursor.fetchone()
    print(f"  Imported {count['cnt']} disk summary records")

def import_pref_hourly(conn):
    print("Importing pref_hourly_summary.csv ...")
    cursor = conn.cursor()
    with open('pref_hourly_summary.csv', 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        next(reader)
        for row in reader:
            if len(row) >= 8:
                cursor.execute(
                    "INSERT INTO pref_hourly_summary (hostid, metric_name, hour_str, avg_value, max_value, min_value, sample_count, first_ts, last_ts) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)",
                    (row[0], row[1], row[2],
                     float(row[3]), float(row[4]), float(row[5]),
                     int(row[6]), row[7], row[8]))
    conn.commit()
    cursor.execute('SELECT COUNT(*) as cnt FROM pref_hourly_summary')
    count = cursor.fetchone()
    print(f"  Imported {count['cnt']} perf summary records")

def show_stats(conn):
    print("\n" + "=" * 50)
    print("Database Statistics")
    print("=" * 50)
    cursor = conn.cursor()
    tables = ['host_detail', 'mod_detail', 'disk_tsar', 'pref_tsar',
              'disk_hourly_summary', 'pref_hourly_summary']
    for table in tables:
        cursor.execute(f'SELECT COUNT(*) as cnt FROM {table}')
        result = cursor.fetchone()
        count = result['cnt']
        print(f"  {table}: {count} records")
    print("=" * 50)

def main():
    print("=" * 50)
    print("D3BigData Data Import Tool")
    print("=" * 50)
    try:
        conn = get_connection()
        print("Connected to MySQL")
        import_host_detail(conn)
        import_mod_detail(conn)
        import_disk_tsar(conn)
        import_pref_tsar(conn)
        import_disk_hourly(conn)
        import_pref_hourly(conn)
        show_stats(conn)
        conn.close()
        print("Data import completed!")
    except pymysql.Error as e:
        print(f"Database error: {e}")
    except FileNotFoundError as e:
        print(f"File not found: {e}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == '__main__':
    main()