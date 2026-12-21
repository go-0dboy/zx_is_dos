"""Add Enter for row 0 only, returning a distinct action to the read-only caller."""
from pathlib import Path
r=Path(__file__).resolve().parent
s=(r.parent/'stage32/build-nav.py').read_text()
def repl(a,b):
    global s
    assert s.count(a)==1,a
    s=s.replace(a,b)
repl("mark('poll')","""absop('01',0xbffe);ins('ed78 cb47');jr('28','wait_release')
mark('poll')""")
repl("absop('01',0xfefe);ins('ed78 cb47');jr('20','poll')","""absop('01',0xfefe);ins('ed78 cb47');jr('28','shifted')
absop('01',0xbffe);ins('ed78 cb47');jr('20','poll')
ins('dd7e00 b7');jr('20','wait_release')
jr('18','accept')
mark('shifted')""")
repl("ins('3e01');absop('cd','snapshot')","""ins('3e01');absop('cd','snapshot');ins('af');jr('18','closed')
mark('accept')
ins('3e01');absop('cd','snapshot');ins('3e01')""")
s=s.replace("jr('18','wait_release')","absop('c3','wait_release')")
exec(compile(s,str(r.parent/'stage32/build-nav.py'),'exec'))
