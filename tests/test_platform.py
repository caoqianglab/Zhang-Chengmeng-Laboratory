import main,report,json,unittest,io,threading
from unittest.mock import patch
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from docx import Document
class Platform(unittest.TestCase):
    def test_provider_protocols(self):
        for provider in ('deepseek','openai','ollama','local'):
            payload={'model':'mock-id','usage':{'total_tokens':23}}
            text={'content':'Aggregate [D1].'}
            if provider=='ollama':payload['message']=text
            else:payload['choices']=[{'message':text}]
            with patch('main.request.build_opener') as op:
                op.return_value.open.return_value=io.BytesIO(json.dumps(payload).encode())
                data=main.model(dict(key='temporary-value',message='Test aggregate',provider=provider,model='mock-id',approved=True,extra='Do not send'))
                req=op.return_value.open.call_args.args[0]
                self.assertEqual(req.full_url,main.ENDPOINTS[provider])
                self.assertNotIn('extra',json.loads(req.data))
                self.assertEqual(provider in ('openai','deepseek'),bool(req.get_header('Authorization')))
                self.assertEqual(data,{'model':'mock-id','answer':text['content'],'usage':23})
                self.assertNotIn('temporary-value',str(data))
    def test_no_approval(self):
        with patch('main.request.build_opener') as op:
            for d in ({'provider':'openai','approved':False},{'provider':'external','approved':True},{'provider':'deepseek','approved':True,'message':'test','model':'chat'}):
                with self.assertRaises(ValueError):main.model(d)
            op.assert_not_called()
    def test_multilingual_report(self):
        raw=report.render(dict(title='\u7814\u7a76\u8bb0\u5f55',sections=[dict(heading='Survey',text='Care & access <context>',rows=[['Week','n'],[1,42],[2,38]])]))
        doc=Document(io.BytesIO(raw))
        self.assertEqual(doc.paragraphs[0].text,'\u7814\u7a76\u8bb0\u5f55')
        self.assertEqual(doc.tables[0].cell(2,1).text,'38')
        self.assertIn('Care & access <context>',[p.text for p in doc.paragraphs])
    def test_host(self):
        http=main.Host()
        threading.Thread(target=http.serve_forever,daemon=True).start()
        try:
            def call(headers):
                with urlopen(Request(http.url+'/api/status',b'{}',headers),timeout=2) as response:
                    return json.load(response)
            for header in [{},{'X-Prism':main.TOKEN,'Origin':'https://example.org'},{'Origin':http.url}]:
                with self.assertRaises(HTTPError) as exc:call(header)
                self.assertEqual(exc.exception.code,403)
            with urlopen(http.url+'/') as f:
                self.assertIn(main.TOKEN,f.read().decode())
            self.assertEqual(call({'X-Prism':main.TOKEN,'Origin':http.url})['version'],main.VERSION)
        finally:http.shutdown();http.server_close()
if __name__=='__main__':unittest.main()

