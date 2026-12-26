#!/usr/bin/env python3
import concurrent.futures
import json
import os
import subprocess
import threading
import time
from pathlib import Path
from urllib.parse import quote

OUT = Path(os.environ.get("SEARCH_OUT", "deep_gap_search"))
OUT.mkdir(parents=True, exist_ok=True)
RESULTS = OUT / 'results.json'

tasks = []

def add(kind, host, ident, query=None, endpoint=None, url=None):
    tasks.append({'id': ident, 'kind': kind, 'host': host, 'query': query, 'endpoint': endpoint, 'url': url})

github_queries = [
    'nifty options 2026',
    'nifty option chain parquet',
    'nifty intraday options 1minute',
    'zerodha options data',
    'upstox nifty options 2026',
    'india index options 1m',
    'nifty50 stocks 1min 2026',
    'NSE options historical data',
    'ThetaData historical options',
    'small cap options historical quotes',
    'NIFTY November 2026 options',
    'option chain snapshots 2026',
    'NIFTY options October 2026',
    'NIFTY options September 2026',
]
hf_queries = [
    'nifty options 2026',
    'nifty option chain',
    'nifty intraday options',
    'zerodha options',
    'upstox intraday NIFTY',
    'india index options',
    'nifty50 stocks 1min',
    'NSE options 2026',
    'NIFTY November 2026',
    'option chain parquet',
    'nifty raw ticks',
    'stock options historical quotes',
    'NIFTY options October 2026',
    'NIFTY options September 2026',
]
kaggle_queries = [
    'nifty options 2026',
    'nifty option chain parquet',
    'nifty intraday options',
    'zerodha options data',
    'upstox nifty options 2026',
    'india index options 1m',
    'nifty50 stocks 1min 2026',
    'NSE options historical data',
    'ThetaData historical options',
    'small cap options historical quotes',
    'NIFTY November 2026 options',
    'option chain snapshots 2026',
    'NIFTY options October 2026',
    'NIFTY options September 2026',
]
for i, query in enumerate(github_queries, 1):
    add('github_search', 'github', f'github-{i:02d}', query=query)
for i, query in enumerate(hf_queries, 1):
    add('hf_search', 'huggingface', f'hf-{i:02d}', query=query,
        url='https://huggingface.co/api/datasets?search=' + quote(query) + '&limit=100')
for i, query in enumerate(kaggle_queries, 1):
    add('kaggle_search', 'kaggle', f'kaggle-{i:02d}', query=query,
        url='https://www.kaggle.com/api/v1/datasets/list?search=' + quote(query) + '&page_size=50')
add('github_releases', 'github', 'addyfu-releases', endpoint='repos/addyfu/zerodha-data/releases?per_page=100')
add('github_contents', 'github', 'addyfu-contents', endpoint='repos/addyfu/zerodha-data/contents')
for ident, date in [('fo-20261116', '20261116'), ('eq-20261116', '20261116'), ('eq-20260525', '20260525'), ('eq-20260601', '20260601'), ('eq-20260608', '20260608'), ('eq-20260615', '20260615')]:
    if ident.startswith('fo-'):
        url = f'https://nsearchives.nseindia.com/content/fo/BhavCopy_NSE_FO_0_0_0_{date}_F_0000.csv.zip'
    else:
        url = f'https://nsearchives.nseindia.com/content/echo/eqd/EQUITY_LB_{date}.csv.zip'
    add('nse_head', 'nse', ident, url=url)

assert len(tasks) == 50, len(tasks)
locks = {name: threading.BoundedSemaphore(value) for name, value in {'github': 4, 'huggingface': 4, 'kaggle': 4, 'nse': 2}.items()}
write_lock = threading.Lock()
results = []


def parse_body(kind, body):
    if kind == 'github_search':
        data = json.loads(body)
        items = data.get('items', [])
        return {
            'total_count': data.get('total_count'),
            'items': [{'name': x.get('full_name'), 'url': x.get('html_url'), 'description': x.get('description'), 'updated_at': x.get('updated_at')} for x in items[:10]],
        }
    if kind == 'hf_search':
        data = json.loads(body)
        return {'count': len(data), 'items': [{'id': x.get('id'), 'gated': x.get('gated'), 'lastModified': x.get('lastModified')} for x in data[:100]]}
    if kind == 'kaggle_search':
        data = json.loads(body)
        return {'count': len(data), 'items': [{'ref': x.get('ref'), 'title': x.get('title'), 'subtitle': x.get('subtitleNullable'), 'totalBytes': x.get('totalBytes')} for x in data[:50]]}
    if kind == 'github_releases':
        data = json.loads(body)
        releases = []
        for release in data:
            assets = [{'name': a.get('name'), 'size': a.get('size')} for a in release.get('assets', [])]
            releases.append({'tag': release.get('tag_name'), 'assets': assets})
        return {'releases': releases}
    if kind == 'github_contents':
        data = json.loads(body)
        return {'items': [{'name': x.get('name'), 'type': x.get('type'), 'size': x.get('size')} for x in data]}
    return {}


def run(task):
    started = time.time()
    result = {'id': task['id'], 'kind': task['kind'], 'query': task.get('query'), 'url': task.get('url'), 'endpoint': task.get('endpoint')}
    body_path = OUT / (task['id'] + '.json')
    try:
        with locks[task['host']]:
            if task['kind'] in ('github_search', 'github_releases', 'github_contents'):
                if task['kind'] == 'github_search':
                    cmd = ['gh', 'api', '--method', 'GET', 'search/repositories', '-f', 'q=' + task['query'], '-f', 'per_page=10']
                else:
                    cmd = ['gh', 'api', '--method', 'GET', task['endpoint']]
                proc = subprocess.run(cmd, capture_output=True, text=True, timeout=25)
                result['http_status'] = proc.returncode
                result['bytes'] = len(proc.stdout.encode())
                if proc.returncode == 0:
                    body_path.write_text(proc.stdout)
                    result.update(parse_body(task['kind'], proc.stdout))
                else:
                    result['error'] = (proc.stderr or proc.stdout)[-500:]
            elif task['kind'] == 'nse_head':
                cmd = ['curl', '-L', '-I', '--max-time', '15', '-sS', '-o', '/dev/null', '-w', '%{http_code}', task['url']]
                proc = subprocess.run(cmd, capture_output=True, text=True, timeout=20)
                result['http_status'] = proc.stdout.strip() or proc.returncode
                result['bytes'] = 0
                if proc.returncode != 0:
                    result['error'] = (proc.stderr or '')[-500:]
            else:
                cmd = ['curl', '-L', '--max-time', '15', '--max-filesize', '3000000', '-sS', '-o', str(body_path), '-w', '%{http_code}', task['url']]
                proc = subprocess.run(cmd, capture_output=True, text=True, timeout=20)
                result['http_status'] = proc.stdout.strip() or proc.returncode
                result['bytes'] = body_path.stat().st_size if body_path.exists() else 0
                if proc.returncode == 0 and result['http_status'] == '200':
                    result.update(parse_body(task['kind'], body_path.read_text()))
                else:
                    result['error'] = (proc.stderr or '')[-500:]
    except Exception as exc:
        result['error'] = f'{type(exc).__name__}: {exc}'[-500:]
    result['seconds'] = round(time.time() - started, 2)
    with write_lock:
        results.append(result)
        RESULTS.write_text(json.dumps(results, indent=2) + '\n')
    return result

with concurrent.futures.ThreadPoolExecutor(max_workers=20) as pool:
    futures = [pool.submit(run, task) for task in tasks]
    for future in concurrent.futures.as_completed(futures):
        result = future.result()
        print(result['id'], result.get('http_status'), result.get('total_count', result.get('count', '')), result.get('error', ''), flush=True)

print('WROTE', RESULTS, 'TASKS', len(results))
