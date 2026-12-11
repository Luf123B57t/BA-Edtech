"""TASK303 release integrity. No ancestry bypass: this verifies a serving view."""
from __future__ import annotations
import hashlib
import json
import os
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = 'release-manifest.json'
VERSION = 'TASK303-serving-view-v1'


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def verify(root=ROOT, expected=None):
    root = Path(root).resolve()
    expected = expected or os.environ.get('TASK303_RELEASE_SHA256', '')
    if not re.fullmatch('[a-f0-9]{64}', expected) or sha256(root / MANIFEST) != expected:
        raise ValueError('RELEASE_MANIFEST_PIN_MISMATCH')
    doc = json.loads((root / MANIFEST).read_text())
    if doc['version'] != VERSION or doc['scientific_paths'] != 66:
        raise ValueError('RELEASE_VERSION_OR_PATH_COUNT')
    for item in doc['files']:
        rel = Path(item['path']); path = root / rel
        if rel.is_absolute() or '..' in rel.parts or path.is_symlink() or not path.is_file():
            raise ValueError('RELEASE_PATH_INVALID')
        if path.stat().st_size != item['bytes'] or sha256(path) != item['sha256']:
            raise ValueError('RELEASE_FILE_MISMATCH')
    return doc


def fingerprints(root, manifest):
    def stat(p):
        s = p.stat(); return s.st_ino, s.st_size, s.st_mtime_ns, s.st_ctime_ns
    return {p: stat(Path(root) / p) for p in [MANIFEST, *(x['path'] for x in manifest['files'])]}
