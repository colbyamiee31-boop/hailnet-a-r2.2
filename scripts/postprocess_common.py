"""File-only helpers shared by V1.3 postprocessing entry points."""
import csv
import hashlib
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from output_safety import reserve_new_output

def digest(path):
    with Path(path).open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def load_rows(path):
    with Path(path).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

def create_output(path):
    protected = [ROOT / x for x in ['src', 'scripts', 'config', 'data/core_results', 'data/raw']]
    if os.environ.get('HAILNETA_RAW_DATA_ROOT'):
        protected.append(Path(os.environ['HAILNETA_RAW_DATA_ROOT']))
    return reserve_new_output(path, protected)

def write_rows(path, rows):
    with Path(path).open('x', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

def record(path, data):
    with Path(path).open('x', encoding='utf-8', newline='\n') as f:
        json.dump(data, f, ensure_ascii=False, indent=2); f.write('\n')
