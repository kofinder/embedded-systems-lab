import json
from collections import Counter
from pathlib import Path

def providers(path):
    events=json.loads(Path(path).read_text())
    return Counter(e.get('args',{}).get('provider') for e in events if e.get('cat')=='Node' and e.get('args',{}).get('provider'))

if __name__=='__main__':
    import sys
    if len(sys.argv)<2: raise SystemExit('usage: profile_report.py TRACE.json [...]')
    for path in sys.argv[1:]:
        counts=providers(path)
        print(path, dict(counts) if counts else 'No provider-tagged node events; placement unverified')
