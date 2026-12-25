import os, sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'worker'))
from extraction import extract

# Optional real-file regression: original examination PDF not redistributed.
EXPECTED=[int(x) for x in ('1 4 4 2 4 3 4 4 2 2 2 3 1 3 3 4 3 2 3 2 3 3 4 4 1 2 4 3 1 3 2 2 1 3 4 4 1 3 3 4 2 3 4 1 1 1 4 2 2 3 3 4 2 4 3 1 1 2 1 2 3 2 2 2 3 2 2 4 3 3 2 4 1 4 3 1 3 3 2 2 4 1 3 4 4 1 1 2 3 3 2 1 2 4 3 3 4 1 2 4 2 4 2 1 4 4 4 3 4 3 2 1 2 2 4 1 1 3 3 2').split()]
@unittest.skipUnless(os.getenv('AUDITOR_2026_PDF'),'Set AUDITOR_2026_PDF to the original PDF')
class RealPDF(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p=Path(os.environ['AUDITOR_2026_PDF']);cls.data=p.read_bytes();cls.name=p.name;cls.result=extract(cls.data,cls.name,2026)
    def test_numbers_and_bold_answer(self):
        qs=self.result['questions'];self.assertEqual([q['number'] for q in qs],list(range(1,121)));self.assertEqual([q['answer'] for q in qs],[[a] for a in EXPECTED]);self.assertTrue(all([c['number'] for c in q['choices']]==[1,2,3,4] for q in qs))
    def test_visual_and_omitted(self):
        qs=self.result['questions'];self.assertTrue(qs[27]['source']['visual_review']);self.assertEqual(qs[117]['choices'][3]['text'],'생략');self.assertTrue(qs[83]['source']['visual_review']);self.assertTrue(qs[56]['choices'][0]['text'].startswith('SELECT'))
    def test_wrong_year(self):
        with self.assertRaises(ValueError): extract(self.data,self.name,2025)
    def test_preview(self):
        from app.extractions import render_preview
        response=render_preview(self.data,self.result['questions'][27]['source']);self.assertEqual(response.media_type,'image/png');self.assertTrue(response.body.startswith(b'\x89PNG'))
