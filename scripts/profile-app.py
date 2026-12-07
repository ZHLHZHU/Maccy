"""Run only on a disposable macOS Actions runner. Uses the system pasteboard."""
import os, pathlib, re, sqlite3, statistics, subprocess, sys, time
assert os.environ.get('GITHUB_ACTIONS') == 'true'
exe, version = sys.argv[1:]
p = subprocess.Popen([exe, '-SUEnableAutomaticChecks', 'NO'], stdout=subprocess.DEVNULL, stderr=open('/tmp/maccy-app.log','w'))
def samples():
    values = []
    for _ in range(3):
        assert p.poll() is None, 'App exited'
        output = subprocess.check_output(['vmmap','-summary',str(p.pid)], text=True)
        m = re.search(r'^Physical footprint:\s+([\d.]+)([KMG])', output, re.M)
        values.append(round(float(m[1])*{'K':1/1024,'M':1,'G':1024}[m[2]],2))
        time.sleep(1)
    return values
try:
    time.sleep(5)
    empty = samples()
    name = 'Storage.sqlite' if version == 'baseline' else 'Storage-v3.sqlite'
    db = pathlib.Path.home()/'Library/Application Support/Maccy'/name
    if not db.exists(): db = next((pathlib.Path.home()/'Library/Containers/org.p0deje.Maccy').rglob(name))
    con = sqlite3.connect(db.as_uri()+'?mode=ro', uri=True)
    for i in range(64):
        title = f'maccy-profile-{i:03}-'
        subprocess.run(['pbcopy'], input=(title.encode()+b'x'*(4*1024*1024-len(title))),check=True)
        for retry in range(90):
            if con.execute('SELECT count(*) FROM ZHISTORYITEM WHERE ZTITLE LIKE ?', (title+'%',)).fetchone()[0]: break
            time.sleep(.25)
        else: raise RuntimeError('Capture missing '+title)
    time.sleep(10)
    count = con.execute("SELECT count(*) FROM ZHISTORYITEM WHERE ZTITLE LIKE 'maccy-profile-%'").fetchone()[0]
    assert count == 64, count
    print('MACCY_FOOTPRINT',version,'items',count,'empty_MiB',empty,'loaded_MiB',samples(),flush=True)
finally:
    p.terminate()
