import unittest
from disassemble_dos import successors
class Flow(unittest.TestCase):
    def test_jumps(self):
        self.assertEqual(successors(0x8000,b'\xc3\x34\x12','JP $1234')[0],[(0x1234,'jp')])
        self.assertEqual(successors(0x8000,b'\x20\xfe','JR NZ,$8000')[0],[(0x8000,'jr'),(0x8002,'fallthrough')])
    def test_calls(self):
        self.assertEqual(successors(0x8000,b'\xd7','RST $10')[0],[(16,'rst'),(0x8001,'fallthrough')])
        self.assertEqual(successors(0x8000,b'\xcd\x34\x12','CALL $1234')[0],[(0x1234,'call'),(0x8003,'fallthrough')])
    def test_returns(self):
        self.assertEqual(successors(0x8000,b'\xc9','RET')[0],[])
        self.assertEqual(successors(0x8000,b'\xd8','RET C')[0],[(0x8001,'conditional-fallthrough')])
    def test_indirect(self):
        self.assertEqual(successors(0x8000,b'\xe9','JP (HL)')[1],'indirect')
    def test_halt(self):
        self.assertEqual(successors(0x8000,b'\x76','HALT'),([(0x8001,'post-interrupt-halt')],'halt'))
if __name__=='__main__':unittest.main()
