#!/usr/bin/env python3
"""Counts of whether threads follow rig's rules, from Claude Code session logs. Numbers only.

  drift.py [--days N] [--no-gh]
"""
import argparse, collections as C, datetime as D, glob, json, os, re, subprocess, time

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('--days', type=int, default=3)
ap.add_argument('--no-gh', action='store_true')
a = ap.parse_args()
cut = (D.datetime.now(D.timezone.utc) - D.timedelta(days=a.days)).strftime('%Y-%m-%dT%H:%M:%S')
ROLES = ('pr-watcher', 'organizer', 'lane', 'judge')
FIX = re.compile(r'review (comment|finding)|red (check|leg)|failing check|coderabbit|merge (main|master)', re.I)
POLL = re.compile(r'--watch\b|\b(while|until)\b[\s\S]*\bsleep\b|\bsleep\s+([3-9]\d|\d{3,})\b|Start-Sleep\s+(-s\w*\s+)?([3-9]\d|\d{3,})', re.I)
LOG = re.compile(r'gh (run view|api [^|]*logs)|--log|\btail\b|\bcat\b')

def family(model):
    m = re.search(r'opus|sonnet|haiku|fable|gpt|gemini', model or '', re.I)
    return m.group(0).lower() if m else 'unnamed'

def pct(n, d):
    return f'{round(100 * n / d)}%' if d else '-'

def mix(counter):
    total = sum(counter.values())
    return ' '.join(f'{k} {pct(v, total)}' for k, v in counter.most_common(4)) or '-'

threads, seen = [], set()
for path in glob.glob(os.path.expanduser('~/.claude/projects/**/*.jsonl'), recursive=True):
    if os.path.getmtime(path) < time.time() - a.days * 86400:
        continue
    t = dict(sub='subagents' in path, first=None, start=None, end=None, ctx=0, calls=C.Counter(),
             effort=C.Counter(), skills=set(), sends=0, peeks=0, polls=0, reads=0, again=0, launches=[])
    had = set()
    for line in open(path, encoding='utf-8', errors='ignore'):
        try:
            d = json.loads(line)
        except ValueError:
            continue
        when, m = d.get('timestamp'), d.get('message') or {}
        if not when:
            continue
        t['start'] = min(t['start'] or when, when)
        body = m.get('content')
        if d.get('type') == 'user' and t['first'] is None and not d.get('isMeta'):
            t['first'] = body if isinstance(body, str) else ' '.join(
                x.get('text', '') for x in body or [] if isinstance(x, dict))
        if when < cut:
            continue
        t['end'] = max(t['end'] or when, when)
        u = m.get('usage')
        # A resumed or forked session copies its history, so ids count once across files.
        if u and m.get('id') not in seen and family(m.get('model')) != 'unnamed':
            seen.add(m.get('id'))
            t['calls'][family(m.get('model'))] += 1
            t['effort'][d.get('effort') or 'unset'] += 1
            t['ctx'] = max(t['ctx'], sum(u.get(k) or 0 for k in
                           ('input_tokens', 'cache_creation_input_tokens', 'cache_read_input_tokens')))
        for x in body if isinstance(body, list) else []:
            if not isinstance(x, dict) or x.get('type') != 'tool_use' or x.get('id') in seen:
                continue
            seen.add(x.get('id'))
            name, i = x.get('name', '').split('__')[-1], x.get('input') or {}
            if name == 'Skill':
                t['skills'].add(str(i.get('skill', '')).split(':')[-1])
            elif name == 't3_thread_send':
                t['sends'] += 1
            elif name == 't3_thread_read':
                t['peeks'] += 1
            elif name in ('t3_thread_launch', 'delegate_task', 'Agent'):
                pick = i.get('modelSelection') or i.get('target') or {}
                model = i.get('model') or pick.get('model')
                t['launches'].append((name, family(model), str(i.get('message') or i.get('task') or i.get('prompt') or '')))
            elif name in ('Bash', 'PowerShell'):
                cmd = str(i.get('command', ''))
                t['polls'] += bool(POLL.search(cmd))
                if LOG.search(cmd):
                    t['reads'] += 1
                    t['again'] += cmd in had
                    had.add(cmd)
            elif name == 'ScheduleWakeup' or name == 'task_status':
                t['polls'] += 1
            elif name == 'Read':
                key = (i.get('file_path'), i.get('offset'), i.get('limit'))
                t['reads'] += 1
                t['again'] += key in had
                had.add(key)
            elif name in ('Edit', 'Write'):
                had = {k for k in had if not (isinstance(k, tuple) and k[0] == i.get('file_path'))}
    # Harness one-shots (titles, summaries) are not threads.
    if t['calls'] and not (set(t['calls']) == {'haiku'} and sum(t['calls'].values()) <= 3):
        head = (t['first'] or '')[:400].lower()
        named = re.search(r'(?:role:\s*|load (?:the )?)[`*]*(?:rig:)?(' + '|'.join(ROLES) + ')', head)
        t['named'] = bool(named)
        t['briefed'] = head.startswith('[t3 code: the agent in')
        t['scheduled'] = head.startswith('[t3 code: scheduled')
        t['role'] = named.group(1) if named else next((r for r in ROLES if r in t['skills']), 'none')
        t['model'] = t['calls'].most_common(1)[0][0]
        threads.append(t)

main = [t for t in threads if not t['sub']]
role = {r: [t for t in main if t['role'] == r] for r in ROLES + ('none',)}
def total(key, rows=threads):
    return sum((t[key] for t in rows), C.Counter())
launches = [l for t in threads for l in t['launches']]
opus = [l for l in launches if l[1] == 'opus']
fixes = [t for t in role['lane'] if FIX.search((t['first'] or '')[:1500])]

print(f'drift, last {a.days}d: {len(main)} threads, {len(threads) - len(main)} sub-agents')
print('threads by role: ' + ', '.join(f'{r} {len(v)}' for r, v in role.items()) + f', scheduled runs {sum(t["scheduled"] for t in main)}')
briefed = [t for t in main if t['briefed']]
print(f'agent-briefed threads with no role in the brief: {sum(not t["named"] for t in briefed)}/{len(briefed)}, '
      f'on opus {sum(not t["named"] and t["model"] == "opus" for t in briefed)}')
print('calls by model: ' + mix(total('calls')))
for r in ('lane', 'pr-watcher', 'organizer'):
    print(f'{r} threads by model: ' + mix(C.Counter(t['model'] for t in role[r])))
print(f'review/red-check lanes on opus: {sum(t["model"] == "opus" for t in fixes)}/{len(fixes)}')
print('effort of calls: ' + mix(total('effort')))
print('role named in brief, skill loaded: ' + (', '.join(f'{r} {sum(r in t["skills"] for t in v)}/{len(v)}' for r in ROLES
                                                  if (v := [t for t in role[r] if t['named']])) or '-'))
print('feature skill loaded by: ' + ', '.join(f'{r} {sum("feature" in t["skills"] for t in v)}' for r, v in role.items()))
print(f'launches and delegates: {len(launches)}, model named {pct(sum(l[1] != "unnamed" for l in launches), len(launches))}, '
      f'to haiku or gpt {pct(sum(l[1] in ("haiku", "gpt") for l in launches), len(launches))}, '
      f'opus with reason {sum("opus because:" in l[2].lower() for l in opus)}/{len(opus)}')
print('thread sends per thread: ' + ', '.join(f'{r} {sum(t["sends"] for t in v) / len(v):.0f}' for r, v in role.items() if v)
      + '; threads read by organizers: ' + str(sum(t['peeks'] for t in role['organizer'])))
def hours(t):
    return (D.datetime.fromisoformat(t['end'].replace('Z', '+00:00')) - D.datetime.fromisoformat(t['start'].replace('Z', '+00:00'))).total_seconds() / 3600
print(f'threads over 24h old: {sum(hours(t) > 24 for t in main)}, over 200K context: {sum(t["ctx"] > 200000 for t in main)}, '
      f'lanes over 24h: {sum(hours(t) > 24 for t in role["lane"])}/{len(role["lane"])}')
print(f'polling calls: {sum(t["polls"] for t in threads)} in {sum(t["polls"] > 0 for t in threads)} threads; ' + ', '.join(f'{r} {sum(t["polls"] for t in v)}' for r, v in role.items() if v))
reads = sum(t['reads'] for t in threads)
print(f'same file or log read again: {pct(sum(t["again"] for t in threads), reads)} of {reads}')
if not a.no_gh:
    q = ('{search(query:"is:pr is:open author:@me archived:false",type:ISSUE,first:100){nodes{... on PullRequest'
         '{isDraft updatedAt commits(last:1){nodes{commit{statusCheckRollup{state}}}}}}}}')
    try:
        prs = json.loads(subprocess.run(['gh', 'api', 'graphql', '-f', 'query=' + q], capture_output=True, text=True,
                                        check=True, timeout=60).stdout)['data']['search']['nodes']
        day = (D.datetime.now(D.timezone.utc) - D.timedelta(days=1)).strftime('%Y-%m-%dT%H:%M:%S')
        red = sum(((p['commits']['nodes'] or [{}])[0].get('commit', {}).get('statusCheckRollup') or {}).get('state') in ('FAILURE', 'ERROR') for p in prs)
        print(f'open PRs: {len(prs)}, red {red}, ready {sum(not p["isDraft"] for p in prs)}, idle over 24h {sum(p["updatedAt"] < day for p in prs)}')
    except Exception as e:
        print(f'open PRs: not read ({type(e).__name__})')
