#!/usr/bin/env python3
"""Read-only, metadata-only summary of a local classic PCAP; no payload or identifiers emitted."""
import argparse, collections, json, struct
from pathlib import Path

def pcap(path):
    with path.open('rb') as f:
        header=f.read(24);order={b'\xd4\xc3\xb2\xa1':'<',b'\xa1\xb2\xc3\xd4':'>'}.get(header[:4])
        if len(header)!=24 or not order:raise ValueError('not a classic microsecond pcap')
        link=struct.unpack_from(order+'I',header,20)[0]
        while hdr:=f.read(16):
            if len(hdr)!=16:raise ValueError('incomplete pcap record header')
            _,_,n,_=struct.unpack(order+'IIII',hdr)
            if n>1048576:raise ValueError('oversize pcap record')
            p=f.read(n)
            if len(p)!=n:raise ValueError('incomplete pcap record')
            yield link,order,p

def describe(link,order,data):
    if link==1:
        if len(data)<14:return 'ethernet/short'
        ethertype=int.from_bytes(data[12:14],'big')
        return 'ethernet/'+{0x0800:'ipv4',0x0806:'arp',0x86dd:'ipv6'}.get(ethertype,'other')
    if link==220:
        if len(data)<64:return 'usb/short'
        event=data[8];transfer=data[9];status=struct.unpack_from(order+'i',data,28)[0]
        # Aggregate transfer kind/status only. No requests, addresses, data or timestamps.
        return 'usb/'+{0:'isochronous',1:'interrupt',2:'control',3:'bulk'}.get(transfer,'other')+'/'+('error' if status and event==ord('C') else 'record')
    return 'other_link_type'

def result(path):
    counts=collections.Counter(describe(*r) for r in pcap(path))
    return {'packets':sum(counts.values()),'counts':dict(counts),'scope':'metadata-only local capture summary'}

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('pcap',type=Path,nargs='+');args=ap.parse_args();print(json.dumps([result(p) for p in args.pcap],indent=2))
