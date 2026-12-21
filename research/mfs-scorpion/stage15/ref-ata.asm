; NemoIDE single-sector LBA28 read/write driver, derived from Lab04 read-only. DE:HL = LBA, BC = destination (512 bytes).
; Preserves BC/DE/HL. Carry = invalid address, device error or timeout.
; Caller must provide a writable 512-byte buffer, prevent paging/IRQ reentry.
ata_read:
    LD A,$20
    JR ata_command
; IDENTIFY DEVICE, destination BC. DE:HL must be 0.
ata_identify:
    LD A,$EC
    JR ata_command
ata_write:
    LD A,$30
ata_command:
    LD (ata_cmd),A
    PUSH BC
    PUSH DE
    PUSH HL
    LD A,D
    AND $F0
    JP NZ,ata_bad
    LD (ata_dest),BC
    LD A,D
    OR $E0
    LD BC,$80D0
    OUT (C),A
    LD BC,$80F0
    ; 4 status reads after drive selection (minimum settling delay).
    IN A,(C)
    IN A,(C)
    IN A,(C)
    IN A,(C)
    PUSH DE
    LD DE,0
ata_ready:
    IN A,(C)
    CP $FF
    JR Z,ata_not_ready
    BIT 7,A
    JR NZ,ata_wait_ready
    BIT 3,A
    JR NZ,ata_not_ready
    BIT 6,A
    JR NZ,ata_ready_ok
ata_wait_ready:
    DEC DE
    LD A,D
    OR E
    JR NZ,ata_ready
ata_not_ready:
    POP DE
    JR ata_bad
ata_ready_ok:
    POP DE
    LD A,(ata_cmd)
    CP $EC
    JR Z,ata_issue
    LD BC,$8050
    LD A,1
    OUT (C),A
    LD BC,$8070
    LD A,L
    OUT (C),A
    LD BC,$8090
    LD A,H
    OUT (C),A
    LD BC,$80B0
    LD A,E
    OUT (C),A
ata_issue:
    LD BC,$80F0
    LD A,(ata_cmd)
    OUT (C),A
    IN A,(C)
    IN A,(C)
    IN A,(C)
    IN A,(C)
    LD DE,0
ata_poll:
    IN A,(C)
    CP $FF
    JR Z,ata_bad
    BIT 7,A
    JR NZ,ata_wait
    BIT 5,A
    JR NZ,ata_bad
    BIT 0,A
    JR NZ,ata_bad
    BIT 3,A
    JR NZ,ata_transfer
ata_wait:
    DEC DE
    LD A,D
    OR E
    JR NZ,ata_poll
ata_bad:
    SCF
    JR ata_exit
ata_transfer:
    LD A,(ata_cmd)
    CP $30
    JR Z,ata_write_transfer
    LD HL,(ata_dest)
    LD D,0
ata_word:
    LD BC,$8010
    IN A,(C)
    LD (HL),A
    INC HL
    LD BC,$8011
    IN A,(C)
    LD (HL),A
    INC HL
    DEC D
    JR NZ,ata_word
    JR ata_complete_setup
ata_write_transfer:
    LD HL,(ata_dest)
    LD D,0
ata_write_word:
    INC HL
    LD A,(HL)
    LD BC,$8011
    OUT (C),A
    DEC HL
    LD A,(HL)
    LD BC,$8010
    OUT (C),A
    INC HL
    INC HL
    DEC D
    JR NZ,ata_write_word
ata_complete_setup:
    LD BC,$80F0
    LD DE,0
ata_complete:
    IN A,(C)
    CP $FF
    JR Z,ata_bad
    BIT 7,A
    JR NZ,ata_wait_end
    AND $29 ; DF, DRQ, ERR must all be clear
    JR NZ,ata_bad
    OR A
    JR ata_exit
ata_wait_end:
    DEC DE
    LD A,D
    OR E
    JR NZ,ata_complete
    JR ata_bad
ata_exit:
    POP HL
    POP DE
    POP BC
    RET
ata_dest: DW 0
ata_cmd: DB 0

