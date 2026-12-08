@echo off
path=..\sjasm\;..\us\;..\tools\
sjasmplus main.asm
sjasmplus depkmain.asm
pause
mhmt -mlz allcode.c
rem del allcode.c
del test.tap
copy /b depkcode.c + allcode.c.mlz code.c
bin2tap -o data1.tap -a 24576 code.c
copy /b loader.tap + data1.tap test.tap
"c:\Program Files\Fuse\fuse.exe" new_view.tap
