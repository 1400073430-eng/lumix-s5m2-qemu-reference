"""Synthetic fixture tests; no source archives, camera data or network traffic needed."""
import hashlib,importlib.util,struct,tempfile,unittest
from pathlib import Path
from source_inputs import ARCHIVES,verify_archives

spec=importlib.util.spec_from_file_location('pcap_summary',Path(__file__).with_name('pcap-summary.py'));pcap_summary=importlib.util.module_from_spec(spec);spec.loader.exec_module(pcap_summary)

class LegacyTests(unittest.TestCase):
    def test_hash_inventory(self):
        with tempfile.TemporaryDirectory() as d:
            folder=Path(d);rows=[]
            for name in ARCHIVES:
                data=('synthetic '+name).encode();(folder/name).write_bytes(data);rows.append(hashlib.sha256(data).hexdigest()+'  '+name)
            manifest=folder/'SHA256SUMS';manifest.write_text('\n'.join(rows)+'\n');self.assertEqual(verify_archives(folder,manifest),ARCHIVES)
            (folder/ARCHIVES[0]).write_bytes(b'tampered')
            with self.assertRaises(ValueError):verify_archives(folder,manifest)
    def test_ethernet_metadata(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'synthetic.pcap';hdr=struct.pack('<IHHIIII',0xa1b2c3d4,2,4,0,0,65535,1)
            records=[]
            for eth in (0x0800,0x0806,0x86dd):
                p=b'\0'*12+eth.to_bytes(2,'big')+b'\0'*20;records.append(struct.pack('<IIII',0,0,len(p),len(p))+p)
            path.write_bytes(hdr+b''.join(records));r=pcap_summary.result(path);self.assertEqual(r['packets'],3);self.assertEqual(r['counts'],{'ethernet/ipv4':1,'ethernet/arp':1,'ethernet/ipv6':1});self.assertNotIn('synthetic.pcap',str(r))
            path.write_bytes(path.read_bytes()[:-1]);self.assertRaises(ValueError,pcap_summary.result,path)
    def test_usb_metadata(self):
        data=bytearray(64);data[8]=ord('C');data[9]=3;struct.pack_into('<i',data,28,-1)
        self.assertEqual(pcap_summary.describe(220,'<',data),'usb/bulk/error')
if __name__=='__main__':unittest.main(verbosity=2)
