import sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from modules.file_analyzer import extract_text, FileAnalysisError

class FileAnalyzerTests(unittest.TestCase):
    def test_text_file(self):
        result=extract_text('job.txt',b'We are hiring a software engineer. Apply today.')
        self.assertIn('software engineer',result['text'])
    def test_reject_unsupported(self):
        with self.assertRaises(FileAnalysisError): extract_text('bad.exe',b'abc')
    def test_reject_empty(self):
        with self.assertRaises(FileAnalysisError): extract_text('job.txt',b'')
    def test_reject_large(self):
        with self.assertRaises(FileAnalysisError): extract_text('job.txt',b'a'*(25*1024*1024+1))

if __name__=='__main__': unittest.main()
