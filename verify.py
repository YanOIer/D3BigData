#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Verify er_diagram.html"""

with open('er_diagram.html', 'rb') as f:
    data = f.read()

data.decode('utf-8')
print('Valid UTF-8, size:', len(data), 'bytes')

checks = ['stat-card', 'info-grid', 'header', 'badge', 'Noto Sans SC', 'linear-gradient']
for c in checks:
    found = c.encode('utf-8') in data
    status = 'OK' if found else 'MISSING'
    print('  {}: {}'.format(c, status))