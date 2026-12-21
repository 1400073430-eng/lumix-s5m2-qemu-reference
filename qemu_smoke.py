#!/usr/bin/env python3
"""Isolated, generic ARM virt QEMU smoke check. No camera image or vendor code."""
import argparse
import json
from pathlib import Path
import queue
import shutil
import subprocess
import sys
import threading
import time

MACHINE_ARGS = ['-machine','virt,accel=tcg','-cpu','cortex-a53','-smp','2','-m','128M',
                '-nodefaults','-no-user-config','-display','none','-serial','none','-monitor','none',
                '-nic','none','-S','-qmp','stdio']

class QMP:
    """Small local stdio client. Limited to the test's documented query/quit calls."""
    COMMANDS={'qmp_capabilities','query-version','query-status','query-cpus-fast','query-memory-size-summary','quit'}
    def __init__(self, proc, timeout=10):
        self.p=proc; self.timeout=timeout; self.inbox=queue.Queue(); self.seq=0
        self.reader=threading.Thread(target=self._read,daemon=True);self.reader.start()
    def _read(self):
        try:
            for line in self.p.stdout:
                try:self.inbox.put(json.loads(line))
                except json.JSONDecodeError:self.inbox.put(RuntimeError('Invalid QMP JSON'));return
        finally:self.inbox.put(EOFError('QMP connection closed'))
    def _next(self, deadline):
        rem=deadline-time.monotonic()
        if rem<=0:raise TimeoutError('QMP reply timeout')
        try:obj=self.inbox.get(timeout=rem)
        except queue.Empty as e:raise TimeoutError('QMP reply timeout') from e
        if isinstance(obj,BaseException):raise obj
        if not isinstance(obj,dict):raise RuntimeError('QMP message is not an object')
        return obj
    def greeting(self):
        d=self._next(time.monotonic()+self.timeout)
        if 'QMP' not in d:raise RuntimeError('QMP greeting missing')
        return d['QMP']
    def command(self,name):
        if name not in self.COMMANDS:raise ValueError('command not allowed in this test')
        self.seq+=1;ident=self.seq;self.p.stdin.write(json.dumps({'execute':name,'id':ident})+'\n');self.p.stdin.flush()
        deadline=time.monotonic()+self.timeout
        while True:
            obj=self._next(deadline)
            if 'event' in obj:continue
            if obj.get('id')!=ident:raise RuntimeError('Unexpected QMP response id')
            if 'error' in obj:raise RuntimeError('QMP command failed: '+name)
            if 'return' not in obj:raise RuntimeError('Malformed QMP response')
            return obj['return']


def smoke(executable,timeout=10):
    if not shutil.which(executable):raise FileNotFoundError('qemu-system-aarch64 not installed; see README.md')
    with subprocess.Popen([executable,*MACHINE_ARGS],stdin=subprocess.PIPE,stdout=subprocess.PIPE,
                          stderr=subprocess.DEVNULL,text=True,bufsize=1) as p:
        try:
            q=QMP(p,timeout);q.greeting();q.command('qmp_capabilities')
            version=q.command('query-version')['qemu'];status=q.command('query-status');cpus=q.command('query-cpus-fast');memory=q.command('query-memory-size-summary')
            report={'scope':'upstream generic ARM virt, no firmware or guest OS supplied; not a LUMIX machine',
                    'qemu_version':version,'paused':not status['running'],'cpu_count':len(cpus),'memory_bytes':memory['base-memory']}
            q.command('quit');p.wait(timeout=timeout)
            report['exit_code']=p.returncode;report['pass']=report['paused'] and report['cpu_count']==2 and report['memory_bytes']==128*1024*1024 and p.returncode==0
            if not report['pass']:raise RuntimeError('QMP smoke criteria did not pass')
            return report
        finally:
            if p.poll() is None:
                p.terminate()
                try:p.wait(3)
                except subprocess.TimeoutExpired:p.kill();p.wait()


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--qemu',default='qemu-system-aarch64');parser.add_argument('--dry-run',action='store_true');parser.add_argument('--output',type=Path);a=parser.parse_args()
    if a.dry_run:print(json.dumps([a.qemu,*MACHINE_ARGS],indent=2));return 0
    if a.output and a.output.exists():parser.error('output exists')
    try:result=smoke(a.qemu)
    except (OSError,RuntimeError,TimeoutError,EOFError,KeyError) as e:parser.exit(1,str(e)+'\n')
    data=json.dumps(result,indent=2)+'\n';print(data,end='')
    if a.output:a.output.write_text(data)
    return 0
if __name__=='__main__':sys.exit(main())
