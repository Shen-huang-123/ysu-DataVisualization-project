#!/usr/bin/env python3
import argparse
from datetime import datetime, timedelta, timezone
import json
import ntpath
from pathlib import Path
import re
import sqlite3
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
FILES = ('README.md', 'README.html')
TOTAL = re.compile(r'(AI 协作累计用量（本机可核对）[^0-9]{0,20})([0-9][0-9,]*)( token)'.encode('utf-8'))
DATE = re.compile('统计于 [0-9]{4}-[0-9]{2}-[0-9]{2}'.encode('utf-8'))


def git(*args, data=None):
    return subprocess.check_output(['git', *args], cwd=ROOT, input=data)


def windows_path(value):
    return ntpath.normcase(ntpath.normpath(value.removeprefix('\\\\?\\')))


def read_usage():
    db = Path.home()/'.codex/state_5.sqlite'
    root = windows_path(str(ROOT))
    with sqlite3.connect(db.as_uri()+'?mode=ro', uri=True, timeout=2) as conn:
        rows = conn.execute('SELECT cwd, source, tokens_used FROM threads WHERE tokens_used > 0')
        total = 0
        for cwd, source, used in rows:
            if not cwd:
                continue
            path = windows_path(cwd)
            if path != root and not path.startswith(root+'\\'):
                continue
            origin = json.loads(source) if source and source.startswith('{') else source
            if origin in ('vscode', 'cli') or isinstance(origin, dict) and 'subagent' in origin:
                total += used
    return total


def update(data, total, date):
    lines = data.splitlines(keepends=True)
    hits = [index for index,line in enumerate(lines) if TOTAL.search(line)]
    if len(hits) != 1:
        raise ValueError('README usage marker not found or repeated')
    index = hits[0]
    match = TOTAL.search(lines[index])
    previous = int(match[2].replace(b',',b''))
    if total <= previous:
        return data,previous
    lines[index] = TOTAL.sub(lambda m:m[1]+f'{total:,}'.encode()+m[3],lines[index],count=1)
    for position in range(index,min(index+4,len(lines))):
        lines[position],count=DATE.subn('统计于 '.encode()+date.encode(),lines[position],count=1)
        if count:
            return b''.join(lines),previous
    raise ValueError('README usage date not found')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--check',action='store_true',help='Print the aggregate without changing files.')
    args = parser.parse_args()
    total = read_usage()
    if args.check:
        print(f'{total:,} token')
        return
    date = datetime.now(timezone(timedelta(hours=8))).date().isoformat()
    originals, working, index_rows = {}, {}, []
    for name in FILES:
        path = ROOT/name
        staged = git('show',f':{name}')
        changed,prior = update(staged,total,date)
        if not total or total < prior:
            print('README usage: skipped because this local total is below the recorded total.',file=sys.stderr)
            return
        if changed == staged:
            continue
        mode, _, stage_and_path = git('ls-files','-s','--',name).split(b' ',2)
        if not stage_and_path.startswith(b'0\t'):
            raise ValueError(f'{name} does not have an ordinary index entry')
        old = path.read_bytes()
        new,_ = update(old,total,date)
        blob = git('hash-object','-w','--stdin',data=changed).strip()
        index_rows.append(mode+b' '+blob+b'\t'+name.encode()+b'\n')
        originals[path],working[path] = old,new
    written = []
    try:
        for path,new in working.items():
            if path.read_bytes() != originals[path]:
                raise ValueError(f'{path.name} changed while refreshing usage')
            path.write_bytes(new)
            written.append(path)
        if index_rows:
            git('update-index','--index-info',data=b''.join(index_rows))
    except (OSError,ValueError,subprocess.CalledProcessError):
        for path in written:
            if path.read_bytes() == working[path]:
                path.write_bytes(originals[path])
        raise


if __name__ == '__main__':
    try:
        main()
    except (OSError,ValueError,sqlite3.Error,subprocess.CalledProcessError) as error:
        print(f'README usage: skipped ({type(error).__name__}).',file=sys.stderr)
