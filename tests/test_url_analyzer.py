import sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from modules.url_analyzer import inspect_url, URLAnalysisError

class URLAnalyzerTests(unittest.TestCase):
    def test_adds_https(self):
        # fetch disabled: no outbound request
        result=inspect_url('https://8.8.8.8',fetch=False)
        self.assertEqual(result['hostname'],'8.8.8.8')
    def test_rejects_file_scheme(self):
        with self.assertRaises(URLAnalysisError): inspect_url('file:///etc/passwd',fetch=False)
    def test_rejects_localhost(self):
        with self.assertRaises(URLAnalysisError): inspect_url('http://localhost/admin',fetch=False)
    def test_rejects_private_ip(self):
        with self.assertRaises(URLAnalysisError): inspect_url('http://127.0.0.1',fetch=False)
    def test_rejects_embedded_credentials(self):
        with self.assertRaises(URLAnalysisError): inspect_url('https://user:pass@example.com',fetch=False)

if __name__=='__main__': unittest.main()
