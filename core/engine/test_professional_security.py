import base64
import io
import stat
import unittest
import warnings
from zipfile import ZipFile, ZipInfo
from artifact_qa import inspect_artifact

class SecurityArtifactTests(unittest.TestCase):
    def inspect(self, data, kind="source"):
        return inspect_artifact(kind,None,base64.b64encode(data).decode())["checks"]
    def archive(self, entries):
        out=io.BytesIO()
        with warnings.catch_warnings():
            warnings.simplefilter("ignore",UserWarning)
            with ZipFile(out,"w") as z:
                for path,content in entries:
                    z.writestr(path,content)
        return out.getvalue()
    def assert_rejected(self,entries,kind="source"):
        self.assertTrue(any(c["status"]=="Fail" for c in self.inspect(self.archive(entries),kind)))
    def test_duplicate_and_case_conflict(self):
        self.assert_rejected([("README.md","one"),("README.md","two")])
        self.assert_rejected([("README.md","one"),("readme.md","two")])
    def test_unsafe_paths_and_symlink(self):
        for path in ("../escape.txt","C:/escape.txt","dir\\escape.txt","/escape.txt"):
            with self.subTest(path=path):
                self.assert_rejected([("README.md","hello"),(path,"data")])
        link=ZipInfo("link");link.create_system=3;link.external_attr=(stat.S_IFLNK|0o777)<<16
        self.assert_rejected([("README.md","hello"),(link,"outside")])
    def test_office_active_content_rejected(self):
        self.assert_rejected([("xl/workbook.xml","fixture"),("xl/vbaProject.bin","fixture")],"inventory")
