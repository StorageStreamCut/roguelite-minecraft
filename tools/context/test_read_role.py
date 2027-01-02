import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT=Path(__file__).with_name("read_role.py").resolve()
class RoleReaderTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        self.git("init","-q")
        file=self.root/"spec.md"; file.write_bytes("old\nконтракт ровно один раз\nlast\n".encode())
        self.commit("source")
        sha=self.git('rev-parse','HEAD').stdout.decode().strip()
        cfg=self.root/'docs/context/state/a.json'
        cfg.parent.mkdir(parents=True)
        self.card=(json.dumps({'v':1,'role':'a','snapshot':sha,'read':{'contract':'spec.md#L1-L3','other':sha+':spec.md#L2-L2'}})+'\n').encode()
        cfg.write_bytes(self.card)
        file.write_text('mutated\n',encoding='utf-8')
        self.commit('routing')
    def git(self,*args):
        return subprocess.run(['git',*args],cwd=self.root,capture_output=True,check=True)
    def commit(self,msg):
        self.git('add','.')
        self.git('-c','user.name=fixture','-c','user.email=fixture@example.invalid','commit','-qm',msg)
    def read(self,*args):
        return subprocess.run([sys.executable,str(SCRIPT),'a',*args],cwd=self.root,capture_output=True)
    def test_hot(self):
        r=self.read(); self.assertEqual((r.returncode,r.stdout),(0,self.card))
    def test_local_and_cross_pins(self):
        exact='контракт ровно один раз\n'.encode()
        for args in [('--read','contract','--lines','2:2'),('--read','other')]:
            r=self.read(*args);self.assertEqual((r.returncode,r.stdout),(0,exact))
    def test_refusal(self):
        for args in [('--read','unknown'),('--read','contract','--lines','4:5'),('--index','missing')]:
            r=self.read(*args);self.assertNotEqual(r.returncode,0);self.assertFalse(r.stdout)
if __name__=='__main__':unittest.main()
