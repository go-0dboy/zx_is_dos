..\z80\bin\az80 basic_loader
..\z80\bin\xlink -A basic_loader -cZ80 -Z(CODE)BASIC=5D3B -Fraw-binary -o "BOOT.B"
..\z80\bin\trdtool BOOT.B
del *.r01
del BOOT.B
pause