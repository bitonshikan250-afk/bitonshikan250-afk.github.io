#!/usr/bin/env python3
"""Generate static Pages output compatible with Teacher Edition stage 6–7."""
import argparse, hashlib, json, re, shutil, subprocess, unicodedata, zipfile
from pathlib import Path

CATEGORIES = ('calendar-plans', 'lesson-plans')
PRIMARY_GRADES = {'01','02','03','04','1','2','3','4'}
MAX_FILE = 50 * 1024 * 1024
YEAR = re.compile(r'(\d{4})-(\d{4})')

def require(ok, msg):
    if not ok: raise ValueError(msg)

def year_ok(s):
    m = YEAR.fullmatch(s)
    return bool(m and int(m[2]) == int(m[1])+1)

def file_info(p):
    size = p.stat().st_size
    require(0 < size <= MAX_FILE, f'File must be 1 byte–50 MiB: {p}')
    ext = p.suffix.lower()
    if ext == '.pdf':
        with p.open('rb') as f: require(f.read(5) == b'%PDF-', f'Invalid PDF: {p}')
    else:
        with zipfile.ZipFile(p) as z:
            require({'word/document.xml','[Content_Types].xml'}.issubset(z.namelist()), f'Invalid DOCX: {p}')
    h = hashlib.sha256()
    with p.open('rb') as f:
        for chunk in iter(lambda: f.read(1024*1024), b''): h.update(chunk)
    return size, h.hexdigest()

def nfc(s): return unicodedata.normalize('NFC',s)

def generate(root, out):
    root, out = root.resolve(), out.resolve()
    require(out != root and not root.is_relative_to(out), 'Output cannot be repository or parent')
    require(not out.exists(), 'Output directory must not exist')
    conf = json.loads((root/'teacher-library-settings.json').read_text(encoding='utf-8'))
    default_year, default_lang = conf['defaultYear'], conf['defaultLanguage']
    require(year_ok(default_year) and default_lang in ('tg','ru'), 'Invalid defaults')
    src = root/'teacher-library'
    require(src.is_dir() and not src.is_symlink(), 'teacher-library missing')
    old = root/'documents.json'
    if old.exists():
        prior = json.loads(old.read_text(encoding='utf-8'))
        require(not prior.get('documents'), 'Old catalogue is not empty. Move old documents to teacher-library, back up old catalogue, then remove old documents.json.')
    paths = subprocess.check_output(['git','-C',str(root),'ls-files','-z']).decode('utf-8').split('\0')
    docs, pending, ids = [], [], set()
    for p in sorted(src.rglob('*')):
        rel = p.relative_to(src); parts = rel.parts
        # Defence in depth: never publish primary grades, even from an old checkout.
        if len(parts)>=2 and parts[0] in CATEGORIES and parts[1] in PRIMARY_GRADES: continue
        require(not p.is_symlink(), f'Symlink forbidden: {p}')
        if not p.is_file(): continue
        if p.name.startswith(('~$','.')) or p.name in ('PUT_FILES_HERE.txt','README.txt','desktop.ini','Thumbs.db'): continue
        require(p.suffix.lower() in ('.pdf','.docx'), f'Unsupported format: {rel}; use PDF/DOCX')
        require(4<=len(parts)<=6 and parts[0] in CATEGORIES and re.fullmatch(r'0[5-9]|1[01]',parts[1]), f'Invalid folder: {rel}')
        cat, grade, subject = parts[:3]; subject = nfc(subject.strip())
        require(0<len(subject)<=100, f'Invalid subject: {rel}')
        lang, year = default_lang, default_year
        lang_seen = year_seen = False
        for part in parts[3:-1]:
            if part in ('tg','ru') and not lang_seen: lang, lang_seen = part, True
            elif year_ok(part) and not year_seen: year, year_seen = part, True
            else: raise ValueError(f'Invalid optional folder: {rel}; use tg/ru or YYYY-YYYY')
        title=nfc(p.stem.strip()); require(0<len(title)<=180, f'Title must be 1–180 characters: {rel}')
        ident=f'g{grade}-'+hashlib.sha256(nfc(rel.as_posix()).encode()).hexdigest()[:32]
        require(ident not in ids, f'Duplicate id: {rel}'); ids.add(ident)
        size, digest = file_info(p); ext=p.suffix.lower()
        target=f'documents/{cat}/{ident}{ext}'
        docs.append(dict(id=ident,category=cat,title=title,subject=subject,grade=int(grade),language=lang,year=year,format=ext[1:].upper(),path=target,size=size,sha256=digest,description=''))
        pending.append((p,target))
    require(len(docs)<=10000, 'App limit: 10,000 documents')
    raw=json.dumps({'schemaVersion':1,'documents':docs},ensure_ascii=False,indent=2)+'\n'
    require(len(raw.encode())<=12000000,'Catalogue exceeds app limit')
    # Only tracked public website files, excluding source and tooling.
    skip_roots={'teacher-library','tools','documents','documents.json','teacher-library-settings.json','README-AUTO-LIBRARY-TJ.txt','build_catalog.py','metadata.csv','README-TJ.txt'}
    public=[]
    for name in paths:
        if not name: continue
        rel=Path(name)
        if rel.parts[0] in skip_roots or any(x.startswith('.') for x in rel.parts): continue
        p=root/rel
        require(p.is_file() and not p.is_symlink(), f'Invalid public file: {rel}')
        require(p.suffix.lower() not in ('.keystore','.jks','.pem','.key','.p12','.env'),f'Private file in public website: {rel}')
        public.append((p,name))
    require(sum(p.stat().st_size for p,_ in public)+sum(x['size'] for x in docs)+len(raw.encode()) < 1000000000, 'Published site exceeds 1 GB')
    out.mkdir(parents=True)
    for p,target in public+pending:
        dest=out/target; dest.parent.mkdir(parents=True,exist_ok=True); shutil.copyfile(p,dest)
    (out/'documents.json').write_text(raw,encoding='utf-8')
    (out/'.nojekyll').touch()
    print(f'Published catalogue: {len(docs)} documents; preserved {len(public)} website files')
    return docs

if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1]); ap.add_argument('--output',type=Path,required=True); args=ap.parse_args(); generate(args.root,args.output)
