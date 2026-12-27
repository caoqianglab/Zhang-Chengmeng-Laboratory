"""No external traffic. The application only sees synthetic fixtures."""
import unittest
import json,io
from unittest.mock import patch
import main
import gateway

class AdapterTest(unittest.TestCase):
    def setUp(self):
        self.base=dict(provider='custom',key='example-fixture-token',model='lab-1',
          message='Inspect a synthetic comparison.',approved=True,wire='chat',auth='bearer',
          endpoint='https://example.invalid/v1/chat/completions')
    def call(self,body,**extra):
        with patch('main.request.build_opener') as op:
            op.return_value.open.return_value=io.BytesIO(json.dumps(body).encode())
            result=main.model({**self.base,**extra})
            req=op.return_value.open.call_args.args[0]
            payload=json.loads(req.data)
            self.assertIn(main.SYSTEM,req.data.decode())
            self.assertIn(self.base['message'],req.data.decode())
            self.assertNotIn(self.base['key'],str(payload)+str(result))
            return result,req,payload
    def test_messages(self):
        r,q,p=self.call({'content':[{'type':'thinking','text':'ignore'},{'type':'text','text':'Accepted'}],'usage':{'input_tokens':9,'output_tokens':3}},provider='anthropic')
        self.assertEqual((q.get_header('X-api-key'),p['system'],r['answer'],r['usage']),(self.base['key'],main.SYSTEM,'Accepted',12))
    def test_gemini(self):
        r,q,p=self.call({'candidates':[{'content':{'parts':[{'text':'omit','thought':True},{'text':'Valid'}]}}],'usageMetadata':{'totalTokenCount':10}},provider='gemini')
        self.assertEqual(r['usage'],10)
        self.assertEqual(r['answer'],'Valid')
        self.assertEqual(q.get_header('X-goog-api-key'),self.base['key'])
        self.assertIn('/lab-1:generateContent',q.full_url)
    def test_responses(self):
        r,q,p=self.call({'output':[{'type':'reasoning'},{'type':'message','content':[{'type':'output_text','text':'OK'}]}]},provider='responses')
        self.assertFalse(p['store'])
        self.assertEqual(r['answer'],'OK')
    def test_custom(self):
        r,q,p=self.call({'data':[{'answer':'Answer'}]},wire='json',auth='header',header='X-Access',template='{"modelName":"{model}","parts":["{system}","{message}"]}',responsePath='data.0.answer')
        self.assertEqual((r['answer'],p['parts'][1],q.get_header('X-access')),('Answer',self.base['message'],self.base['key']))
    def test_loopback_without_auth(self):
        r,q,p=self.call({'choices':[{'message':{'content':[{'type':'text','text':'Ready'}]}}]},endpoint='http://127.0.0.1:19861/v1/chat/completions',auth='none')
        self.assertIsNone(q.get_header('Authorization'))
        self.assertEqual(r['answer'],'Ready')
    def test_invalid_destinations_and_credentials(self):
        with patch('main.request.build_opener') as op:
            for changes in [dict(endpoint=v) for v in ('https://u:p@invalid.example/chat','http://example.invalid/chat','file:///abc','https://example.invalid/p?key=a','https://{model}/path','https://example.invalid/x#secret','https://example.invalid:123456/api')]+[dict(auth='none'),dict(auth='header',header='Content-Type'),dict(wire='json',template='{}',responsePath='x'),dict(model=self.base['key']),dict(message=self.base['key']),dict(approved=False)]:
                with self.subTest(args=changes),self.assertRaises(ValueError):main.model({**self.base,**changes})
            op.assert_not_called()
    def test_echoed_key_is_rejected(self):
        with self.assertRaises(ValueError):self.call({'choices':[{'message':{'content':self.base['key']}}]})
    def test_chat_custom_headers(self):
        for mode in ['x-api-key','api-key','x-goog-api-key','bearer']:
            r,q,p=self.call({'choices':[{'message':{'content':'Text'}}]},auth=mode)
            self.assertTrue(any(self.base['key'] in v for k,v in q.header_items()))
    def test_template_values_stay_data(self):
        src='{"messages":["{system}","{message}"]}'
        msg='literal {model} and "quotes"\nnext line'
        self.assertEqual(gateway.template(src,'sample',main.SYSTEM,msg)['messages'][1],msg)
if __name__=='__main__':unittest.main()

