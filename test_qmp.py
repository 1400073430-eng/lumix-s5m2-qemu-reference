"""Host-only tests use fake local QMP JSON, not installed QEMU or camera firmware."""
import io,json,unittest,queue
from types import SimpleNamespace
from qemu_smoke import QMP,MACHINE_ARGS

class ProtocolTests(unittest.TestCase):
    def stub(self,*messages):
        data=''.join(json.dumps(x)+'\n' for x in messages)
        p=SimpleNamespace(stdout=io.StringIO(data),stdin=io.StringIO())
        return QMP(p,timeout=.1),p
    def test_greeting_queries_and_event(self):
        q,p=self.stub({'QMP':{'version':{},'capabilities':[]}}, {'return':{},'id':1},{'event':'STOP'}, {'return':{'running':False},'id':2})
        q.greeting();q.command('qmp_capabilities');self.assertFalse(q.command('query-status')['running']);self.assertEqual(json.loads(p.stdin.getvalue().splitlines()[1]),{'execute':'query-status','id':2})
    def test_mismatched_id(self):
        q,_=self.stub({'return':{},'id':99})
        with self.assertRaises(RuntimeError):q.command('query-status')
    def test_error_reply(self):
        q,_=self.stub({'error':{'class':'GenericError'},'id':1})
        with self.assertRaises(RuntimeError):q.command('query-status')
    def test_timeout(self):
        q,_=self.stub();q.reader.join(.1);q.inbox=queue.Queue()
        with self.assertRaises(TimeoutError):q.command('query-status')
    def test_connection_closed(self):
        q,_=self.stub()
        with self.assertRaises(EOFError):q.greeting()
    def test_disallowed_command(self):
        q,p=self.stub()
        with self.assertRaises(ValueError):q.command('other-command')
        self.assertEqual(p.stdin.getvalue(),'')
    def test_isolated_launch(self):
        self.assertIn('-S',MACHINE_ARGS);self.assertEqual(MACHINE_ARGS[MACHINE_ARGS.index('-nic')+1],'none')
        for arg in ['-kernel','-drive','-bios','-device','-netdev','-incoming','-gdb']:
            self.assertNotIn(arg,MACHINE_ARGS)
if __name__=='__main__':unittest.main(verbosity=2)
