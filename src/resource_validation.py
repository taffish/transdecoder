"""Shared, read-only TransDecoder evidence verification for the host wrapper and installer."""
import hashlib
import json
from pathlib import Path
import re
import stat
import sys
from urllib.parse import urlsplit

SCHEMA = 'taffish.transdecoder.evidence.v1'
MARKERS = {'RECEIPT.json', 'SHA256SUMS', 'READY'}
def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for part in iter(lambda: f.read(1024*1024), b''):
            h.update(part)
    return h.hexdigest()
def require(cond, msg):
    if not cond:
        raise ValueError(str(msg))
def spec_check(s):
    keys={'id','kind','version','license','license_url','source','encoding','bytes','sha256','unpacked_bytes','unpacked_sha256'}
    require(isinstance(s,dict) and set(s)==keys,'unexpected descriptor fields')
    for k in ('id','version'):
        require(isinstance(s[k],str) and re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]{0,95}',s[k]),'invalid '+k)
    require(s['kind'] in ('pfam','protein') and s['encoding'] in ('gzip','plain'),'unsupported kind/encoding')
    require(isinstance(s['license'],str) and s['license'].strip() and all(ord(c)>=32 for c in s['license']),'resource terms required')
    for k in ('source','license_url'):
        u=urlsplit(s[k]);require(u.scheme=='https' and u.hostname and not u.username and not u.password and not u.fragment and all(ord(c)>32 for c in s[k]),'public HTTPS URL required')
    for k in ('bytes','unpacked_bytes'):
        require(type(s[k])==int and s[k]>0,'positive byte count required')
    for k in ('sha256','unpacked_sha256'):
        require(isinstance(s[k],str) and re.fullmatch(r'[0-9a-f]{64}',s[k]),'pinned SHA256 required')
    if s['encoding']=='plain':
        require(s['bytes']==s['unpacked_bytes'] and s['sha256']==s['unpacked_sha256'],'plain identity mismatch')
    return s
def catalog(path):
    z=json.loads(path.read_text());require(set(z)=={'schema','members'} and z['schema']==SCHEMA and isinstance(z['members'],list),'wrong catalog')
    result={}
    for s in z['members']:
        spec_check(s);require(s['id'] not in result,'duplicate ID');result[s['id']]=s
    return result
def reserved():
    return catalog(Path(__file__).resolve().with_name('evidence_catalog.json'))
def checked(s):
    spec_check(s);require(reserved().get(s['id'],s)==s,'reserved example identity mismatch');return s
def native(s):
    return 'Pfam-A.hmm' if s['kind']=='pfam' else 'proteins.fa'
def files(s):
    n=native(s)
    return {n}|({'source.gz'} if s['encoding']=='gzip' else set())|({n+'.h3'+e for e in 'fimp'} if s['kind']=='pfam' else set())
def published_mode(p,directory):
    st=p.lstat();require((stat.S_ISDIR(st.st_mode) if directory else stat.S_ISREG(st.st_mode) and st.st_nlink==1) and not st.st_mode&0o022 and (st.st_mode&(5 if directory else 4))==(5 if directory else 4),'unsafe type or sharing permissions: '+str(p))
def member(p,expected=None,private=False):
    if not private:published_mode(p,True)
    published_mode(p/'RECEIPT.json',False)
    s=checked(json.loads((p/'RECEIPT.json').read_text()))
    require((private or p.name==s['id']) and (expected is None or expected==s),'member identity mismatch')
    payload=files(s);require({c.name for c in p.iterdir()}==payload|MARKERS,'missing/unexpected member files')
    for key in payload|MARKERS:published_mode(p/key,False)
    sums={k:sha(p/k) for k in sorted(payload|{'RECEIPT.json'})}
    text=''.join(v+'  '+k+'\n' for k,v in sums.items())
    require((p/'SHA256SUMS').read_text()==text and (p/'READY').read_text()==sha(p/'SHA256SUMS')+'\n','checksum manifest or READY mismatch')
    n=native(s);src='source.gz' if s['encoding']=='gzip' else n
    for key,size,d in [(n,s['unpacked_bytes'],s['unpacked_sha256']),(src,s['bytes'],s['sha256'])]:
        require((p/key).stat().st_size==size and sums[key]==d,'source/payload identity mismatch: '+key)
    with (p/n).open('rb') as f:
        head=f.readline(8192);require(head.startswith(b'HMMER3/') if s['kind']=='pfam' else head.startswith(b'>'),'wrong resource format')
    if s['kind']=='pfam':
        require(all((p/(n+'.h3'+e)).stat().st_size>0 for e in 'fimp'),'empty pressed HMM sidecar')
    return s
def root_check(root,empty=False):
    published_mode(root,True)
    members={}
    for p in root.iterdir():
        if p.name=='.transdecoder.lock':
            st=p.lstat();require(stat.S_ISREG(st.st_mode) and st.st_nlink==1 and not st.st_mode&0o077,'unsafe lock');continue
        if re.fullmatch(r'\.partial-[0-9a-f]{64}',p.name):
            st=p.lstat();require(stat.S_ISDIR(st.st_mode) and not st.st_mode&0o077,'unsafe partial');continue
        s=member(p);members[s['id']]=s
    require(members or empty,'no complete published evidence members');return members
if __name__=='__main__':
    try:
        require(len(sys.argv)==2,'expected one root');root_check(Path(sys.argv[1]).resolve(strict=True))
    except (ValueError,OSError,TypeError,KeyError,RuntimeError) as err:
        print('transdecoder-resources: '+str(err),file=sys.stderr);sys.exit(64)
