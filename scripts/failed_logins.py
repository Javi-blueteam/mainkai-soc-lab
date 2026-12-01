# failed_logins.py
# Counts failed Windows logons (event 4625) per user and per source IP,
# and flags users by number of failures (OK / WATCH / ALERT).
# Input: CSV exported by Get-FailedLogons.ps1 (columns: Time, User, LogonType, SourceIP)
# Usage: python3 failed_logins.py [path/to/file.csv]

import csv
import sys

filename = sys.argv[1] if len(sys.argv) > 1 else "sample-data/failed-logons-sample.csv"

def count(filename):
    user_counts = {}
    ip_counts = {}
    with open(filename, encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            user_counts[row['User']] = user_counts.get(row['User'],0) + 1
            ip_counts[row['SourceIP']] = ip_counts.get(row['SourceIP'],0) + 1
        return user_counts,ip_counts

def top5(pairs):
    return sorted(pairs, key=lambda pair: pair[1], reverse=True)[:5]

def classify(failed):
    if failed >= 5:
        return 'ALERT'
    elif failed > 2:
        return 'WATCH'
    else:
        return 'OK'

user_counts, ip_counts = count(filename)
user_counts = top5(user_counts.items())
ip_counts = top5(ip_counts.items())

print('== Top 5 users by failed logons ==')
print(f"{'User':<20} {'Count':>5}  Status")
for name, n in user_counts:
    print(f'{name:<20} {n:>5} {classify(n)}')

print('== Top 5 source IPs ==')
print(f"{'Source IP':<20} {'Count':>5}")
for ip, n in ip_counts:
    print(f'{ip:<20} {n:>5}')