from pathlib import Path
import csv, json
ROOT = Path(__file__).resolve().parents[1]
def out(tag, filename):
    target = ROOT / 'outputs' / tag / filename
    target.parent.mkdir(parents=True, exist_ok=True)
    return target

def csv_rows(tag, filename, rows):
    assert rows, 'No rows'
    path = out(tag, filename)
    with path.open('w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, list(rows[0]))
        w.writeheader(); w.writerows(rows)
    print('Saved:', path)
    return path

def json_file(tag, filename, obj):
    path=out(tag,filename)
    path.write_text(json.dumps(obj,indent=2)+'\n', encoding='utf-8')
    print('Saved:',path)
    return path
