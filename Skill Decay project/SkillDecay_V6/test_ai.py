import unittest,json,os,io
from unittest.mock import patch
from ai_quiz import generate
class AI(unittest.TestCase):
 def test_valid(self):
  rows=[dict(question=f'Question {i}',options=['A','B','C'],correct=0,explanation='Explanation') for i in range(5)]
  response={'candidates':[{'content':{'parts':[{'text':json.dumps(rows)}]}}]}
  with patch.dict(os.environ,{'GEMINI_API_KEY':'mock'}),patch('urllib.request.urlopen',return_value=io.BytesIO(json.dumps(response).encode())):
   self.assertEqual(len(generate('PF','Programming','Loops','Easy')),5)
 def test_invalid(self):
  with patch.dict(os.environ,{'GEMINI_API_KEY':'mock'}),patch('urllib.request.urlopen',return_value=io.BytesIO(b'{}')):
   with self.assertRaises(ValueError):generate('PF','PF','','Mixed')
