"""Read only pinned aggregate inputs. Never execute files from the data package."""
import argparse
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent / 'data'
OUT = HERE.parent / 'results'
EXPECTED = json.loads((HERE / 'inputs.json').read_text(encoding='utf-8'))


def validate(name, content):
    if hashlib.sha256(content).hexdigest() != EXPECTED[name]:
        raise ValueError(f'Unexpected input content: {name}')


def verify():
    actual = {p.relative_to(ROOT).as_posix() for p in ROOT.rglob('*') if p.is_file()}
    if not actual:
        raise FileNotFoundError('First run python src/inputs.py PATH_TO_DATASET_ZIP')
    if actual != set(EXPECTED):
        raise ValueError('Unexpected or missing inputs. Use a fresh data directory.')
    for name in EXPECTED:
        validate(name, (ROOT / name).read_bytes())


def prepare(archive):
    items = {}
    with ZipFile(archive) as z:
        for name in EXPECTED:
            key = 'v33.11/' + name
            if z.namelist().count(key) != 1 or z.getinfo(key).file_size > 5_000_000:
                raise ValueError(f'Expected a unique v33.11 input: {key}')
            items[name] = z.read(key)
            validate(name, items[name])
    if ROOT.exists():
        verify()
        return
    ROOT.mkdir()
    for name, payload in items.items():
        dest = ROOT / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(payload)
    verify()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path)
    prepare(parser.parse_args().archive)
    print(f'Checked {len(EXPECTED)} aggregate inputs.')
