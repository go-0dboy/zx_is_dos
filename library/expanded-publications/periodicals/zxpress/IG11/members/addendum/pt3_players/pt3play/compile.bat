@echo off
path=..\sjasm\;..\us\;..\tools\
sjasmplus main.asm
sjasmplus depkmain.asm
pause
del test.scl
mhmt -mlz allcode.c
rem del allcode.c
copy /b depkcode.c + allcode.c.mlz code.c
trdtool # test.scl
trdtool + test.scl boot.$b
trdtool + test.scl code.c
rem del code.c
rem del code.c.mlz
rem del depkcode.c
emulatm test.scl