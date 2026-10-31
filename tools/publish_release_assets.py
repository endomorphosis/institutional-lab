#!/usr/bin/env python3
"""Verify release files locally; upload only with explicit --upload. Never authenticate."""
import argparse,hashlib,json,re,subprocess,sys
from pathlib import Path

def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''): h.update(block)
    return h.hexdigest()

def gh(*args):
    return subprocess.check_output(['gh',*args],text=True)

def api(route):
    return json.loads(gh('api',route))

def pages(route):
    raw=gh('api','--paginate',route)
    decoder=json.JSONDecoder(); out=[]
    while raw.strip():
        raw=raw.lstrip(); value,end=decoder.raw_decode(raw)
        if not isinstance(value,list): raise RuntimeError('Expected paginated JSON arrays')
        out.append(value); raw=raw[end:]
    return out

def check_asset(asset,item):
    if asset.get('size')!=item['bytes'] or asset.get('digest')!='sha256:'+item['sha256']:
        raise RuntimeError('Remote asset size/digest mismatch or missing digest: '+item['filename'])

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--repo',required=True,help='Exact private OWNER/REPO destination')
    p.add_argument('--archive-directory',required=True,type=Path)
    p.add_argument('--tag',required=True,help='Existing draft release tag')
    p.add_argument('--upload',action='store_true',help='Explicitly perform remote uploads; default is local-only dry run')
    a=p.parse_args()
    if not re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+',a.repo): p.error('--repo must be OWNER/REPO')
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]*',a.tag): p.error('--tag must be a simple alphanumeric tag with dots, underscores or hyphens')
    if not a.archive_directory.is_dir(): p.error('--archive-directory must exist')
    root=Path(__file__).resolve().parents[1]
    items=json.loads((root/'history/RELEASE_ASSETS.json').read_text())['archives']
    files={}
    for path in a.archive_directory.rglob('*'):
        if path.is_file():files.setdefault(path.name,[]).append(path)
    prepared=[]
    for item in items:
        matches=files.get(item['filename'],[])
        if len(matches)!=1: raise RuntimeError(f"Expected one {item['filename']}; found {len(matches)}")
        path=matches[0]
        if path.stat().st_size!=item['bytes'] or digest(path)!=item['sha256']:
            raise RuntimeError('Local size/hash mismatch: '+item['filename'])
        prepared.append((item,path))
    print(f"Verified {len(prepared)} assets / {sum(i['bytes'] for i,_ in prepared)} bytes for {a.repo}, tag {a.tag}.")
    if not a.upload:
        print('DRY RUN: no network calls, authentication, creation or upload performed. Use --upload only after reviewing the destination and creating its draft release.')
        return
    repo=api(f'repos/{a.repo}')
    if repo.get('private') is not True: raise RuntimeError('Destination is not verified private')
    # Draft releases are not reliably returned by the public tag lookup.
    matches=[r for page in pages(f'repos/{a.repo}/releases?per_page=100') for r in page if r.get('tag_name')==a.tag]
    if len(matches)!=1: raise RuntimeError('Expected exactly one release with the requested tag')
    release=matches[0]
    if release.get('draft') is not True: raise RuntimeError('Destination release must be an existing draft')
    def assets():
        return pages(f"repos/{a.repo}/releases/{release['id']}/assets?per_page=100")
    remote={x['name']:x for page in assets() for x in page}
    for item,path in prepared:
        name=item['filename']
        if name in remote:
            check_asset(remote[name],item)
            print('Already verified:',name)
            continue
        gh('release','upload',a.tag,str(path.resolve()),'--repo',a.repo)
        current={x['name']:x for page in assets() for x in page}
        if name not in current: raise RuntimeError('Uploaded asset absent from release: '+name)
        check_asset(current[name],item)
        remote=current
        print('Uploaded and verified:',name)
    print('All assets verified on the existing draft release; release remains unpublished.')

if __name__=='__main__':
    try: main()
    except (RuntimeError,subprocess.CalledProcessError,OSError,ValueError) as e:
        print('STOP:',e,file=sys.stderr)
        sys.exit(1)
