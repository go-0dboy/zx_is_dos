..\z80\bin\iccz80 -v0 -ml -uua -q -e -K -gA -s9 -t4 -T -Llist\ -Alist\ -I"../z80/inc/" main.c
..\z80\bin\az80 Cstartup.s01
..\z80\bin\xlink main -f Lnk.xcl 
del *.r01
..\z80\bin\trdtool # test.scl
..\z80\bin\trdtool + test.scl ..\basicloader\BOOT.$B
..\z80\bin\trdtool + test.scl code.cou
pause