	device pentagon1024

;IMER=#ffc0
;IMVEC=#3bff

unpack=#ff00;#5b00

	org #6000

begin

;переброска не нужна в релизе
	;ld hl,end
	;ld de,#e000
	;push de
	;ld bc,#1f00 ;не затираем IMER
	;ldir

;перебрасываем депакер (он там будет всегда?)
	;ld hl,wasunpack
	;ld de,unpack
	;ld bc,szunpack
	;ldir

;распаковываем и запускаем
	;pop hl
	ld hl,end
	ld de,#a000
	push de
	;jp unpack

wasunpack
	include "megaLZunpack.asm"
szunpack=$-wasunpack
	

end

	display "Size ",/d,end-begin," bytes"
	
	savebin "depkcode.c",begin,end-begin
	
