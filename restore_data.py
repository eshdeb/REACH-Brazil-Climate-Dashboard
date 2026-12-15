from pathlib import Path
import hashlib,json,shutil
ROOT=Path(__file__).resolve().parent/'data'
def restore():
    for name,info in json.loads((ROOT/'archive_manifest.json').read_text()).items():
        p=ROOT/name
        def valid(file):
            if not file.exists() or file.stat().st_size!=info['size']:return False
            with file.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()==info['sha256']
        if valid(p):continue
        tmp=p.with_suffix('.tmp')
        with tmp.open('wb') as out:
            for part in info['parts']:
                with (ROOT/part).open('rb') as inp:shutil.copyfileobj(inp,out,1024*1024)
        if not valid(tmp):raise RuntimeError('Archive checksum failure: '+name)
        tmp.replace(p)
        print('Verified archive:',name,flush=True)
if __name__=='__main__':restore()
