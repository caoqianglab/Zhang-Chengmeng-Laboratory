"""Shut down test services launched by this workspace."""
from urllib.request import urlopen,Request
import sys,re
for port in sys.argv[1:]:
    assert port in ('49341','49342')
    url='http://127.0.0.1:'+port
    with urlopen(url,timeout=5) as f:
        page=f.read().decode()
    assert 'Zhang Chengmeng\'s Laboratory' in page
    secret=re.search(r'name="prism" content="([^"]+)"',page)[1]
    with urlopen(Request(url+'/api/shutdown',b'{}',{'Origin':url,'X-Prism':secret}),timeout=6) as res:print(port,res.status)

