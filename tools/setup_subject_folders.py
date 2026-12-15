#!/usr/bin/env python3
"""Prepare grade-specific folders; never delete teaching documents."""
import argparse, json, shutil, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATEGORIES = ('calendar-plans', 'lesson-plans')
PLACEHOLDER = 'Файлҳои DOCX ё PDF-ро ба ин папка гузоред.'
PRIMARY_GRADES = {'01','02','03','04','1','2','3','4'}

def apply(root):
    subjects = json.loads((root/'tools/subjects-5-11.json').read_text(encoding='utf-8'))
    removed = 0
    # Move primary folders outside the repository, preserving all previous files.
    backup = None
    for cat in CATEGORIES:
        base = root/'teacher-library'/cat
        for grade in sorted(PRIMARY_GRADES):
            folder = base/grade
            if not folder.exists() and not folder.is_symlink(): continue
            if folder.is_symlink() or not folder.is_dir():
                raise ValueError(f'Unexpected primary path: {folder}')
            if backup is None:
                backup = Path(tempfile.mkdtemp(prefix=root.name+'-primary-backup-', dir=root.parent))
            target = backup/cat/grade
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(folder), str(target))
    if backup is not None: print(f'Primary grades archived outside repository: {backup}')
    for cat in CATEGORIES:
        base = root/'teacher-library'/cat
        for grade in range(5,12):
            folder = base/f'{grade:02}'
            folder.mkdir(parents=True, exist_ok=True)
            wanted = subjects.get(f'{grade:02}', [])
            for child in sorted(folder.iterdir()):
                if not child.is_dir() or child.is_symlink() or child.name in wanted:
                    continue
                marker = child/'PUT_FILES_HERE.txt'
                # Only delete a known, otherwise empty placeholder folder.
                # Real documents and nonempty custom folders are untouched.
                if list(child.iterdir()) == [marker] and not marker.is_symlink() and marker.is_file() and marker.read_text(encoding='utf-8-sig').strip() == PLACEHOLDER:
                    marker.unlink(); child.rmdir(); removed += 1
            for subject in wanted:
                dest = folder/subject
                dest.mkdir(exist_ok=True)
                marker = dest/'PUT_FILES_HERE.txt'
                if not any(dest.iterdir()): marker.write_text(PLACEHOLDER+'\n', encoding='utf-8')
    print(f'Removed {removed} unused placeholder folders; preserved documents. Prepared {sum(map(len,subjects.values()))*2} standard subject folders.')

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, default=ROOT)
    args = parser.parse_args()
    apply(args.root.resolve())
