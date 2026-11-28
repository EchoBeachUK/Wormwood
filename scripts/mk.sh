#!/bin/sh
cd /root/work/src2 && python3 -I gen_music.py && python3 -I build_assets2.py /root/work >/tmp/claude-0/ba.log 2>&1 || { tail -5 /tmp/claude-0/ba.log; exit 1; }
grep "bank free" /tmp/claude-0/ba.log
/root/tools/sjasmplus/build/release/sjasmplus --lst=wormwood.lst wormwood.asm 2>&1 | grep -E "error|free =" 
