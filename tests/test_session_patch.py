"""Optional provider fields, malformed request types and report structures."""
import io,json,unittest
from unittest.mock import patch
import main,report

class SessionRegression(unittest.TestCase):
    def request(self,**extras):
        return main.model(dict(dict(provider='local',message='Review the totals',model='fixture',approved=True),**extras))

    def test_malformed_credentials_or_request_never_sent(self):
        with patch('main.request.build_opener') as build:
            for params in [dict(message=None),dict(model=[]),dict(provider=[]),dict(provider='deepseek',key=None),dict(provider='openai',key='two words')]:
                with self.subTest(params=params),self.assertRaises(ValueError):
                    self.request(**params)
            build.assert_not_called()

    def test_optional_usage_does_not_drop_valid_answer(self):
        with patch('main.request.build_opener') as build:
            for usage in [None,11,'unknown',{'total_tokens':-2},{'total_tokens':True}]:
                body={'usage':usage,'model':[], 'choices':[{'message':{'content':'Complete.'}}]}
                build.return_value.open.return_value=io.BytesIO(json.dumps(body).encode())
                self.assertEqual(self.request(),dict(model='fixture',answer='Complete.',usage=None))

    def test_invalid_rows_are_rejected(self):
        for data in [0,False,'',{},[[]],[[1,2],['x']]]:
            with self.subTest(rows=data),self.assertRaises(ValueError):
                report.render({'sections':[dict(heading='Data',rows=data)]})

if __name__=='__main__':unittest.main()

