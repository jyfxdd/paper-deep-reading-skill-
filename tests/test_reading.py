import sys, tempfile, unittest, json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'scripts'))
import figures, check
from PIL import Image

class Reading(unittest.TestCase):
    def test_example(self):
        for name in ('README.md', 'online.md'):
            example=root/'examples'/name
            with self.subTest(example=example.name):
                self.assertEqual(list(check.check(example)),[])
    def test_caption(self):
        self.assertEqual(len(figures.captions("Figure 2: data\nFig. 4. View\n表 1：结果\nTable II. Time")),4)
    def test_crop(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)
            Image.new("RGB",(200,100),"white").save(p/'demo.pdf',resolution=72)
            with figures.pdf.PdfDocument(p/'demo.pdf') as doc:
                figures.scan(doc,p/'scan')
                self.assertTrue(json.loads((p/'scan/index.json').read_text())[0]['check_scan'])
                box=figures.rectangle("0.25,0,0.75,1")
                figures.extract(doc,1,box,p/'out.png',1)
                with Image.open(p/'out.png') as im:self.assertEqual(im.size,(100,100))
                with self.assertRaises(FileExistsError):figures.extract(doc,1,box,p/'out.png')
                with self.assertRaises(ValueError):figures.extract(doc,0,box,p/'bad.png')
    def test_invalid(self):
        for v in ('0,0,0,1','0,0,2,2','1,1,0,0','a'):
            with self.assertRaises(ValueError):figures.rectangle(v)
    def test_urls_and_local_paths(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'test.md'
            for url,bad in [('https://example.org/paper',False),('http://example.org',False),
                            ('E:/private/paper.pdf',True),(r'D:\private\file',True)]:
                p.write_text('覆盖 证据 局限 缺图 [link]('+url+')',encoding='utf8')
                self.assertEqual(bool(list(check.check(p))),bad)
    def test_encoded_image(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            (root/'figures').mkdir()
            Image.new('RGB',(8,8)).save(root/'figures'/'图 1.png')
            p=root/'report.md'
            p.write_text('覆盖 证据 局限 ![图](figures/%E5%9B%BE%201.png#view)',encoding='utf8')
            self.assertEqual(list(check.check(p)),[])

    def test_image_boundary(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            folder=root/'report'
            folder.mkdir()
            Image.new('RGB',(8,8)).save(root/'out.png')
            for link in ('../out.png', '%2e%2e%2fout.png', '..%5Cout.png',
                         'https://example.org/img.png', '//example.org/img.png',
                         '%5C%5Cserver/share.png', 'file:///out.png', 'bad%00.png',
                         (root/'out.png').as_posix()):
                with self.subTest(link=link):
                    self.assertTrue(check.image_issue(folder,link))

    def test_invalid_raster(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            p=root/'image.png'
            im=Image.new('RGB',(8,8))
            im.save(p)
            p.write_bytes(p.read_bytes()[:45])
            self.assertTrue(check.image_issue(root,p.name))
            im.save(p,format='JPEG')
            self.assertTrue(check.image_issue(root,p.name))
            im.save(root/'ok.jpg')
            self.assertIsNone(check.image_issue(root,'ok.jpg'))

    def test_missing_image_markup(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'report.md'
            for markup in ('![unfinished', '![图]()'):
                p.write_text('覆盖 证据 局限 '+markup,encoding='utf8')
                self.assertEqual(len(list(check.check(p))),1)

    def test_broken(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'report.md'
            p.write_text('覆盖 证据 局限 ![x](missing.png)',encoding='utf8')
            self.assertEqual(len(list(check.check(p))),1)
if __name__=='__main__':unittest.main()
