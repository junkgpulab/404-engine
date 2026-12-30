#!/usr/bin/env python3
"""profile404.py DATA_DIR [--long | --chats]: takes the settings that setup.sh wrote and saves them with 404 Engine's.
(nothing)  one chat, 64K tokens of context, pictures: profile-404.json. The fastest.
--long     one chat, 256K tokens of context instead of 64K: profile-404-long.json (about 7 GB more RAM).
--chats    up to four chats at once, 768K tokens of context together: profile-404-chats.json."""
import json, os, sys
args = [x for x in sys.argv[1:] if not x.startswith('--')]; opt = [x for x in sys.argv[1:] if x.startswith('--')]
if len(args) != 1 or len(opt) > 1 or not set(opt) <= {'--long', '--chats'}: sys.exit(__doc__)
kind = opt[0][2:] if opt else ''
d = os.path.abspath(args[0]); src = os.path.join(d, 'profile.json' if kind == 'chats' else 'profile-one.json')
if not os.path.exists(src): sys.exit(f'{src} not found: run setup.sh first')
c = json.load(open(src)); a = c['args']
ON = 'qhead,rec,att1,joint,gdns,leap,leapflow@1-5,mix5,moez,solo,ehw,khead,dhead,kdense,kple,i2f@2-8,routerw,ehtwo,couple'
c.setdefault('env', {}).update(Q4E_ON=ON, Q4E_COUPLE='1', Q4E_DRAFT_RATE='1')
for k, v in {'--spec': '7', '--lookup': '4', '--max-context': {'': '65536', 'long': '262144', 'chats': '786432'}[kind]}.items():
    if k in a: a[a.index(k) + 1] = v
    else: a += [k, v]
out = os.path.join(d, f'profile-404{"-" + kind if kind else ""}.json'); json.dump(c, open(out, 'w'), indent=1)
print('wrote', out + ('' if 'vision' in c else ' (no pictures: run setup.sh again without --no-pictures to add them)'))
