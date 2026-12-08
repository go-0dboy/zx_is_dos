; Static DUD reachability. Unclassified bytes kept as DEFB.
; Addresses and bytes preserved; not an original source.
ORG $0000
    DI                                       ; 0000 F3
    RST $38                                  ; 0001 FF
    RST $38                                  ; 0002 FF
    RST $38                                  ; 0003 FF
    RST $38                                  ; 0004 FF
    RST $38                                  ; 0005 FF
    RST $38                                  ; 0006 FF
    RST $38                                  ; 0007 FF
    RST $38                                  ; 0008 FF
    RST $38                                  ; 0009 FF
    RST $38                                  ; 000A FF
    RST $38                                  ; 000B FF
    RST $38                                  ; 000C FF
    RST $38                                  ; 000D FF
    RST $38                                  ; 000E FF
    RST $38                                  ; 000F FF
    EXX                                      ; 0010 D9
    PUSH HL                                  ; 0011 E5
    CALL $FEA3                               ; 0012 CDA3FE
    POP HL                                   ; 0015 E1
    EXX                                      ; 0016 D9
    RET                                      ; 0017 C9
    DEFB $FF,$FF,$FF,$FF,$FF,$FF,$FF,$FF,$FF,$FF,$FF,$FF,$FF,$FF,$FF,$FF ; 0018 FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF
    DEFB $FF,$FF,$FF,$FF,$FF,$FF,$FF,$FF,$FF,$FF,$FF,$FF,$FF,$FF,$FF,$FF ; 0028 FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF
    DEFB $C9,$FF                             ; 0038 C9FF
    RST $38                                  ; 003A FF
    RST $38                                  ; 003B FF
    RST $38                                  ; 003C FF
    RST $38                                  ; 003D FF
    RST $38                                  ; 003E FF
    RST $38                                  ; 003F FF
    RST $38                                  ; 0040 FF
    RST $38                                  ; 0041 FF
    RST $38                                  ; 0042 FF
    RST $38                                  ; 0043 FF
    RST $38                                  ; 0044 FF
    RST $38                                  ; 0045 FF
    RST $38                                  ; 0046 FF
    RST $38                                  ; 0047 FF
    RST $38                                  ; 0048 FF
    RST $38                                  ; 0049 FF
    RST $38                                  ; 004A FF
    RST $38                                  ; 004B FF
    RST $38                                  ; 004C FF
    RST $38                                  ; 004D FF
    RST $38                                  ; 004E FF
    RST $38                                  ; 004F FF
    RST $38                                  ; 0050 FF
    RST $38                                  ; 0051 FF
    RST $38                                  ; 0052 FF
    RST $38                                  ; 0053 FF
    RST $38                                  ; 0054 FF
    RST $38                                  ; 0055 FF
    RST $38                                  ; 0056 FF
    RST $38                                  ; 0057 FF
    RST $38                                  ; 0058 FF
    RST $38                                  ; 0059 FF
    RST $38                                  ; 005A FF
    RST $38                                  ; 005B FF
    RST $38                                  ; 005C FF
    RST $38                                  ; 005D FF
    RST $38                                  ; 005E FF
    RST $38                                  ; 005F FF
    RST $38                                  ; 0060 FF
    RST $38                                  ; 0061 FF
    RST $38                                  ; 0062 FF
    RST $38                                  ; 0063 FF
    RST $38                                  ; 0064 FF
    RST $38                                  ; 0065 FF
    RST $38                                  ; 0066 FF
    RST $38                                  ; 0067 FF
    RST $38                                  ; 0068 FF
    RST $38                                  ; 0069 FF
    RST $38                                  ; 006A FF
    RST $38                                  ; 006B FF
    RST $38                                  ; 006C FF
    RST $38                                  ; 006D FF
    RST $38                                  ; 006E FF
    RST $38                                  ; 006F FF
    RST $38                                  ; 0070 FF
    RST $38                                  ; 0071 FF
    RST $38                                  ; 0072 FF
    RST $38                                  ; 0073 FF
    RST $38                                  ; 0074 FF
    RST $38                                  ; 0075 FF
    RST $38                                  ; 0076 FF
    RST $38                                  ; 0077 FF
    RST $38                                  ; 0078 FF
    RST $38                                  ; 0079 FF
    RST $38                                  ; 007A FF
    RST $38                                  ; 007B FF
    RST $38                                  ; 007C FF
    RST $38                                  ; 007D FF
    RST $38                                  ; 007E FF
    RST $38                                  ; 007F FF
    RST $38                                  ; 0080 FF
    RST $38                                  ; 0081 FF
    RST $38                                  ; 0082 FF
    RST $38                                  ; 0083 FF
    RST $38                                  ; 0084 FF
    RST $38                                  ; 0085 FF
    RST $38                                  ; 0086 FF
    RST $38                                  ; 0087 FF
    RST $38                                  ; 0088 FF
    RST $38                                  ; 0089 FF
    RST $38                                  ; 008A FF
    RST $38                                  ; 008B FF
    RST $38                                  ; 008C FF
    RST $38                                  ; 008D FF
    RST $38                                  ; 008E FF
    RST $38                                  ; 008F FF
    RST $38                                  ; 0090 FF
    RST $38                                  ; 0091 FF
    RST $38                                  ; 0092 FF
    RST $38                                  ; 0093 FF
    RST $38                                  ; 0094 FF
    RST $38                                  ; 0095 FF
    RST $38                                  ; 0096 FF
    RST $38                                  ; 0097 FF
    RST $38                                  ; 0098 FF
    RST $38                                  ; 0099 FF
    RST $38                                  ; 009A FF
    RST $38                                  ; 009B FF
    RST $38                                  ; 009C FF
    RST $38                                  ; 009D FF
    RST $38                                  ; 009E FF
    RST $38                                  ; 009F FF
    RST $38                                  ; 00A0 FF
    RST $38                                  ; 00A1 FF
    RST $38                                  ; 00A2 FF
    RST $38                                  ; 00A3 FF
    RST $38                                  ; 00A4 FF
    RST $38                                  ; 00A5 FF
    RST $38                                  ; 00A6 FF
    RST $38                                  ; 00A7 FF
    RST $38                                  ; 00A8 FF
    RST $38                                  ; 00A9 FF
    RST $38                                  ; 00AA FF
    RST $38                                  ; 00AB FF
    RST $38                                  ; 00AC FF
    RST $38                                  ; 00AD FF
    RST $38                                  ; 00AE FF
    RST $38                                  ; 00AF FF
    RST $38                                  ; 00B0 FF
    RST $38                                  ; 00B1 FF
    RST $38                                  ; 00B2 FF
    RST $38                                  ; 00B3 FF
    RST $38                                  ; 00B4 FF
    RST $38                                  ; 00B5 FF
    RST $38                                  ; 00B6 FF
    RST $38                                  ; 00B7 FF
    RST $38                                  ; 00B8 FF
    RST $38                                  ; 00B9 FF
    RST $38                                  ; 00BA FF
    RST $38                                  ; 00BB FF
    RST $38                                  ; 00BC FF
    RST $38                                  ; 00BD FF
    RST $38                                  ; 00BE FF
    RST $38                                  ; 00BF FF
    RST $38                                  ; 00C0 FF
    RST $38                                  ; 00C1 FF
    RST $38                                  ; 00C2 FF
    RST $38                                  ; 00C3 FF
    RST $38                                  ; 00C4 FF
    RST $38                                  ; 00C5 FF
    RST $38                                  ; 00C6 FF
    RST $38                                  ; 00C7 FF
    RST $38                                  ; 00C8 FF
    RST $38                                  ; 00C9 FF
    RST $38                                  ; 00CA FF
    RST $38                                  ; 00CB FF
    RST $38                                  ; 00CC FF
    RST $38                                  ; 00CD FF
    RST $38                                  ; 00CE FF
    RST $38                                  ; 00CF FF
    RST $38                                  ; 00D0 FF
    RST $38                                  ; 00D1 FF
    RST $38                                  ; 00D2 FF
    RST $38                                  ; 00D3 FF
    RST $38                                  ; 00D4 FF
    RST $38                                  ; 00D5 FF
    RST $38                                  ; 00D6 FF
    RST $38                                  ; 00D7 FF
    RST $38                                  ; 00D8 FF
    RST $38                                  ; 00D9 FF
    RST $38                                  ; 00DA FF
    RST $38                                  ; 00DB FF
    RST $38                                  ; 00DC FF
    RST $38                                  ; 00DD FF
    RST $38                                  ; 00DE FF
    RST $38                                  ; 00DF FF
    RST $38                                  ; 00E0 FF
    RST $38                                  ; 00E1 FF
    RST $38                                  ; 00E2 FF
    RST $38                                  ; 00E3 FF
    RST $38                                  ; 00E4 FF
    RST $38                                  ; 00E5 FF
    RST $38                                  ; 00E6 FF
    RST $38                                  ; 00E7 FF
    RST $38                                  ; 00E8 FF
    RST $38                                  ; 00E9 FF
    RST $38                                  ; 00EA FF
    RST $38                                  ; 00EB FF
    RST $38                                  ; 00EC FF
    RST $38                                  ; 00ED FF
    RST $38                                  ; 00EE FF
    RST $38                                  ; 00EF FF
    RST $38                                  ; 00F0 FF
    RST $38                                  ; 00F1 FF
    RST $38                                  ; 00F2 FF
    RST $38                                  ; 00F3 FF
    RST $38                                  ; 00F4 FF
    RST $38                                  ; 00F5 FF
    RST $38                                  ; 00F6 FF
    RST $38                                  ; 00F7 FF
    RST $38                                  ; 00F8 FF
    RST $38                                  ; 00F9 FF
    EX AF,AF'                                ; 00FA 08
    JR $0105                                 ; 00FB 1808
    DEFB $FD,$7F,$FF,$FF,$FF,$FF,$FF,$FF     ; 00FD FD7FFFFFFFFFFFFF
    RST $38                                  ; 0105 FF
    RST $38                                  ; 0106 FF
    RST $38                                  ; 0107 FF
    RST $38                                  ; 0108 FF
    RST $38                                  ; 0109 FF
    RST $38                                  ; 010A FF
    RST $38                                  ; 010B FF
    RST $38                                  ; 010C FF
    RST $38                                  ; 010D FF
    RST $38                                  ; 010E FF
    RST $38                                  ; 010F FF
    RST $38                                  ; 0110 FF
    RST $38                                  ; 0111 FF
    RST $38                                  ; 0112 FF
    RST $38                                  ; 0113 FF
    RST $38                                  ; 0114 FF
    RST $38                                  ; 0115 FF
    RST $38                                  ; 0116 FF
    RST $38                                  ; 0117 FF
    RST $38                                  ; 0118 FF
    RST $38                                  ; 0119 FF
    RST $38                                  ; 011A FF
    RST $38                                  ; 011B FF
    RST $38                                  ; 011C FF
    RST $38                                  ; 011D FF
    RST $38                                  ; 011E FF
    RST $38                                  ; 011F FF
    RST $38                                  ; 0120 FF
    RST $38                                  ; 0121 FF
    RST $38                                  ; 0122 FF
    RST $38                                  ; 0123 FF
    RST $38                                  ; 0124 FF
    RST $38                                  ; 0125 FF
    RST $38                                  ; 0126 FF
    RST $38                                  ; 0127 FF
    RST $38                                  ; 0128 FF
    RST $38                                  ; 0129 FF
    RST $38                                  ; 012A FF
    RST $38                                  ; 012B FF
    RST $38                                  ; 012C FF
    RST $38                                  ; 012D FF
    RST $38                                  ; 012E FF
    RST $38                                  ; 012F FF
    RST $38                                  ; 0130 FF
    RST $38                                  ; 0131 FF
    RST $38                                  ; 0132 FF
    RST $38                                  ; 0133 FF
    RST $38                                  ; 0134 FF
    RST $38                                  ; 0135 FF
    RST $38                                  ; 0136 FF
    RST $38                                  ; 0137 FF
    RST $38                                  ; 0138 FF
    RST $38                                  ; 0139 FF
    RST $38                                  ; 013A FF
    RST $38                                  ; 013B FF
    RST $38                                  ; 013C FF
    RST $38                                  ; 013D FF
    RST $38                                  ; 013E FF
    RST $38                                  ; 013F FF
    RST $38                                  ; 0140 FF
    RST $38                                  ; 0141 FF
    RST $38                                  ; 0142 FF
    RST $38                                  ; 0143 FF
    RST $38                                  ; 0144 FF
    RST $38                                  ; 0145 FF
    RST $38                                  ; 0146 FF
    RST $38                                  ; 0147 FF
    RST $38                                  ; 0148 FF
    RST $38                                  ; 0149 FF
    RST $38                                  ; 014A FF
    RST $38                                  ; 014B FF
    RST $38                                  ; 014C FF
    RST $38                                  ; 014D FF
    RST $38                                  ; 014E FF
    RST $38                                  ; 014F FF
    RST $38                                  ; 0150 FF
    RST $38                                  ; 0151 FF
    RST $38                                  ; 0152 FF
    RST $38                                  ; 0153 FF
    RST $38                                  ; 0154 FF
    RST $38                                  ; 0155 FF
    RST $38                                  ; 0156 FF
    RST $38                                  ; 0157 FF
    RST $38                                  ; 0158 FF
    RST $38                                  ; 0159 FF
    RST $38                                  ; 015A FF
    RST $38                                  ; 015B FF
    RST $38                                  ; 015C FF
    RST $38                                  ; 015D FF
    RST $38                                  ; 015E FF
    RST $38                                  ; 015F FF
    RST $38                                  ; 0160 FF
    RST $38                                  ; 0161 FF
    RST $38                                  ; 0162 FF
    RST $38                                  ; 0163 FF
    RST $38                                  ; 0164 FF
    RST $38                                  ; 0165 FF
    RST $38                                  ; 0166 FF
    RST $38                                  ; 0167 FF
    RST $38                                  ; 0168 FF
    RST $38                                  ; 0169 FF
    RST $38                                  ; 016A FF
    RST $38                                  ; 016B FF
    RST $38                                  ; 016C FF
    RST $38                                  ; 016D FF
    RST $38                                  ; 016E FF
    RST $38                                  ; 016F FF
    RST $38                                  ; 0170 FF
    RST $38                                  ; 0171 FF
    RST $38                                  ; 0172 FF
    RST $38                                  ; 0173 FF
    RST $38                                  ; 0174 FF
    RST $38                                  ; 0175 FF
    RST $38                                  ; 0176 FF
    RST $38                                  ; 0177 FF
    RST $38                                  ; 0178 FF
    RST $38                                  ; 0179 FF
    RST $38                                  ; 017A FF
    RST $38                                  ; 017B FF
    RST $38                                  ; 017C FF
    RST $38                                  ; 017D FF
    RST $38                                  ; 017E FF
    RST $38                                  ; 017F FF
    RST $38                                  ; 0180 FF
    RST $38                                  ; 0181 FF
    RST $38                                  ; 0182 FF
    RST $38                                  ; 0183 FF
    RST $38                                  ; 0184 FF
    RST $38                                  ; 0185 FF
    RST $38                                  ; 0186 FF
    RST $38                                  ; 0187 FF
    RST $38                                  ; 0188 FF
    RST $38                                  ; 0189 FF
    RST $38                                  ; 018A FF
    RST $38                                  ; 018B FF
    RST $38                                  ; 018C FF
    RST $38                                  ; 018D FF
    RST $38                                  ; 018E FF
    RST $38                                  ; 018F FF
    RST $38                                  ; 0190 FF
    RST $38                                  ; 0191 FF
    RST $38                                  ; 0192 FF
    RST $38                                  ; 0193 FF
    RST $38                                  ; 0194 FF
    RST $38                                  ; 0195 FF
    RST $38                                  ; 0196 FF
    RST $38                                  ; 0197 FF
    RST $38                                  ; 0198 FF
    RST $38                                  ; 0199 FF
    RST $38                                  ; 019A FF
    RST $38                                  ; 019B FF
    RST $38                                  ; 019C FF
    RST $38                                  ; 019D FF
    RST $38                                  ; 019E FF
    RST $38                                  ; 019F FF
    RST $38                                  ; 01A0 FF
    RST $38                                  ; 01A1 FF
    RST $38                                  ; 01A2 FF
    RST $38                                  ; 01A3 FF
    RST $38                                  ; 01A4 FF
    RST $38                                  ; 01A5 FF
    RST $38                                  ; 01A6 FF
    RST $38                                  ; 01A7 FF
    RST $38                                  ; 01A8 FF
    RST $38                                  ; 01A9 FF
    RST $38                                  ; 01AA FF
    RST $38                                  ; 01AB FF
    RST $38                                  ; 01AC FF
    RST $38                                  ; 01AD FF
    RST $38                                  ; 01AE FF
    RST $38                                  ; 01AF FF
    RST $38                                  ; 01B0 FF
    RST $38                                  ; 01B1 FF
    RST $38                                  ; 01B2 FF
    RST $38                                  ; 01B3 FF
    RST $38                                  ; 01B4 FF
    RST $38                                  ; 01B5 FF
    RST $38                                  ; 01B6 FF
    RST $38                                  ; 01B7 FF
    RST $38                                  ; 01B8 FF
    RST $38                                  ; 01B9 FF
    RST $38                                  ; 01BA FF
    RST $38                                  ; 01BB FF
    RST $38                                  ; 01BC FF
    RST $38                                  ; 01BD FF
    RST $38                                  ; 01BE FF
    RST $38                                  ; 01BF FF
    RST $38                                  ; 01C0 FF
    RST $38                                  ; 01C1 FF
    RST $38                                  ; 01C2 FF
    RST $38                                  ; 01C3 FF
    RST $38                                  ; 01C4 FF
    RST $38                                  ; 01C5 FF
    RST $38                                  ; 01C6 FF
    RST $38                                  ; 01C7 FF
    RST $38                                  ; 01C8 FF
    RST $38                                  ; 01C9 FF
    RST $38                                  ; 01CA FF
    RST $38                                  ; 01CB FF
    RST $38                                  ; 01CC FF
    RST $38                                  ; 01CD FF
    RST $38                                  ; 01CE FF
    RST $38                                  ; 01CF FF
    RST $38                                  ; 01D0 FF
    RST $38                                  ; 01D1 FF
    RST $38                                  ; 01D2 FF
    RST $38                                  ; 01D3 FF
    RST $38                                  ; 01D4 FF
    RST $38                                  ; 01D5 FF
    RST $38                                  ; 01D6 FF
    RST $38                                  ; 01D7 FF
    RST $38                                  ; 01D8 FF
    RST $38                                  ; 01D9 FF
    RST $38                                  ; 01DA FF
    RST $38                                  ; 01DB FF
    RST $38                                  ; 01DC FF
    RST $38                                  ; 01DD FF
    RST $38                                  ; 01DE FF
    RST $38                                  ; 01DF FF
    RST $38                                  ; 01E0 FF
    RST $38                                  ; 01E1 FF
    RST $38                                  ; 01E2 FF
    RST $38                                  ; 01E3 FF
    RST $38                                  ; 01E4 FF
    RST $38                                  ; 01E5 FF
    RST $38                                  ; 01E6 FF
    RST $38                                  ; 01E7 FF
    RST $38                                  ; 01E8 FF
    RST $38                                  ; 01E9 FF
    RST $38                                  ; 01EA FF
    RST $38                                  ; 01EB FF
    RST $38                                  ; 01EC FF
    RST $38                                  ; 01ED FF
    RST $38                                  ; 01EE FF
    RST $38                                  ; 01EF FF
    RST $38                                  ; 01F0 FF
    RST $38                                  ; 01F1 FF
    RST $38                                  ; 01F2 FF
    RST $38                                  ; 01F3 FF
    RST $38                                  ; 01F4 FF
    RST $38                                  ; 01F5 FF
    RST $38                                  ; 01F6 FF
    RST $38                                  ; 01F7 FF
    RST $38                                  ; 01F8 FF
    RST $38                                  ; 01F9 FF
    RST $38                                  ; 01FA FF
    RST $38                                  ; 01FB FF
    RST $38                                  ; 01FC FF
    RST $38                                  ; 01FD FF
    RST $38                                  ; 01FE FF
    RST $38                                  ; 01FF FF
    NOP                                      ; 0200 00
    NOP                                      ; 0201 00
    NOP                                      ; 0202 00
    NOP                                      ; 0203 00
    NOP                                      ; 0204 00
    NOP                                      ; 0205 00
    NOP                                      ; 0206 00
    NOP                                      ; 0207 00
    NOP                                      ; 0208 00
    NOP                                      ; 0209 00
    NOP                                      ; 020A 00
    NOP                                      ; 020B 00
    NOP                                      ; 020C 00
    NOP                                      ; 020D 00
    NOP                                      ; 020E 00
    NOP                                      ; 020F 00
    NOP                                      ; 0210 00
    NOP                                      ; 0211 00
    NOP                                      ; 0212 00
    NOP                                      ; 0213 00
    NOP                                      ; 0214 00
    NOP                                      ; 0215 00
    NOP                                      ; 0216 00
    NOP                                      ; 0217 00
    NOP                                      ; 0218 00
    NOP                                      ; 0219 00
    NOP                                      ; 021A 00
    NOP                                      ; 021B 00
    NOP                                      ; 021C 00
    NOP                                      ; 021D 00
    NOP                                      ; 021E 00
    NOP                                      ; 021F 00
    NOP                                      ; 0220 00
    NOP                                      ; 0221 00
    NOP                                      ; 0222 00
    NOP                                      ; 0223 00
    NOP                                      ; 0224 00
    NOP                                      ; 0225 00
    NOP                                      ; 0226 00
    NOP                                      ; 0227 00
    NOP                                      ; 0228 00
    NOP                                      ; 0229 00
    NOP                                      ; 022A 00
    NOP                                      ; 022B 00
    NOP                                      ; 022C 00
    NOP                                      ; 022D 00
    NOP                                      ; 022E 00
    NOP                                      ; 022F 00
    NOP                                      ; 0230 00
    NOP                                      ; 0231 00
    NOP                                      ; 0232 00
    NOP                                      ; 0233 00
    NOP                                      ; 0234 00
    NOP                                      ; 0235 00
    NOP                                      ; 0236 00
    NOP                                      ; 0237 00
    NOP                                      ; 0238 00
    NOP                                      ; 0239 00
    NOP                                      ; 023A 00
    NOP                                      ; 023B 00
    NOP                                      ; 023C 00
    NOP                                      ; 023D 00
    NOP                                      ; 023E 00
    NOP                                      ; 023F 00
    NOP                                      ; 0240 00
    NOP                                      ; 0241 00
    NOP                                      ; 0242 00
    NOP                                      ; 0243 00
    NOP                                      ; 0244 00
    NOP                                      ; 0245 00
    NOP                                      ; 0246 00
    NOP                                      ; 0247 00
    NOP                                      ; 0248 00
    NOP                                      ; 0249 00
    NOP                                      ; 024A 00
    NOP                                      ; 024B 00
    NOP                                      ; 024C 00
    NOP                                      ; 024D 00
    NOP                                      ; 024E 00
    NOP                                      ; 024F 00
    NOP                                      ; 0250 00
    NOP                                      ; 0251 00
    NOP                                      ; 0252 00
    NOP                                      ; 0253 00
    NOP                                      ; 0254 00
    NOP                                      ; 0255 00
    NOP                                      ; 0256 00
    NOP                                      ; 0257 00
    NOP                                      ; 0258 00
    NOP                                      ; 0259 00
    NOP                                      ; 025A 00
    NOP                                      ; 025B 00
    NOP                                      ; 025C 00
    NOP                                      ; 025D 00
    NOP                                      ; 025E 00
    NOP                                      ; 025F 00
    NOP                                      ; 0260 00
    NOP                                      ; 0261 00
    NOP                                      ; 0262 00
    NOP                                      ; 0263 00
    NOP                                      ; 0264 00
    NOP                                      ; 0265 00
    NOP                                      ; 0266 00
    NOP                                      ; 0267 00
    NOP                                      ; 0268 00
    NOP                                      ; 0269 00
    NOP                                      ; 026A 00
    NOP                                      ; 026B 00
    NOP                                      ; 026C 00
    NOP                                      ; 026D 00
    NOP                                      ; 026E 00
    NOP                                      ; 026F 00
    NOP                                      ; 0270 00
    NOP                                      ; 0271 00
    NOP                                      ; 0272 00
    NOP                                      ; 0273 00
    NOP                                      ; 0274 00
    NOP                                      ; 0275 00
    NOP                                      ; 0276 00
    NOP                                      ; 0277 00
    NOP                                      ; 0278 00
    NOP                                      ; 0279 00
    NOP                                      ; 027A 00
    NOP                                      ; 027B 00
    NOP                                      ; 027C 00
    NOP                                      ; 027D 00
    NOP                                      ; 027E 00
    NOP                                      ; 027F 00
    NOP                                      ; 0280 00
    NOP                                      ; 0281 00
    NOP                                      ; 0282 00
    NOP                                      ; 0283 00
    NOP                                      ; 0284 00
    NOP                                      ; 0285 00
    NOP                                      ; 0286 00
    NOP                                      ; 0287 00
    NOP                                      ; 0288 00
    NOP                                      ; 0289 00
    NOP                                      ; 028A 00
    NOP                                      ; 028B 00
    NOP                                      ; 028C 00
    NOP                                      ; 028D 00
    NOP                                      ; 028E 00
    NOP                                      ; 028F 00
    NOP                                      ; 0290 00
    NOP                                      ; 0291 00
    NOP                                      ; 0292 00
    NOP                                      ; 0293 00
    NOP                                      ; 0294 00
    NOP                                      ; 0295 00
    NOP                                      ; 0296 00
    NOP                                      ; 0297 00
    NOP                                      ; 0298 00
    NOP                                      ; 0299 00
    NOP                                      ; 029A 00
    NOP                                      ; 029B 00
    NOP                                      ; 029C 00
    NOP                                      ; 029D 00
    NOP                                      ; 029E 00
    NOP                                      ; 029F 00
    NOP                                      ; 02A0 00
    NOP                                      ; 02A1 00
    NOP                                      ; 02A2 00
    NOP                                      ; 02A3 00
    NOP                                      ; 02A4 00
    NOP                                      ; 02A5 00
    NOP                                      ; 02A6 00
    NOP                                      ; 02A7 00
    NOP                                      ; 02A8 00
    NOP                                      ; 02A9 00
    NOP                                      ; 02AA 00
    NOP                                      ; 02AB 00
    NOP                                      ; 02AC 00
    NOP                                      ; 02AD 00
    NOP                                      ; 02AE 00
    NOP                                      ; 02AF 00
    NOP                                      ; 02B0 00
    NOP                                      ; 02B1 00
    NOP                                      ; 02B2 00
    NOP                                      ; 02B3 00
    NOP                                      ; 02B4 00
    NOP                                      ; 02B5 00
    NOP                                      ; 02B6 00
    NOP                                      ; 02B7 00
    NOP                                      ; 02B8 00
    NOP                                      ; 02B9 00
    NOP                                      ; 02BA 00
    NOP                                      ; 02BB 00
    NOP                                      ; 02BC 00
    NOP                                      ; 02BD 00
    NOP                                      ; 02BE 00
    NOP                                      ; 02BF 00
    NOP                                      ; 02C0 00
    NOP                                      ; 02C1 00
    NOP                                      ; 02C2 00
    NOP                                      ; 02C3 00
    NOP                                      ; 02C4 00
    NOP                                      ; 02C5 00
    NOP                                      ; 02C6 00
    NOP                                      ; 02C7 00
    NOP                                      ; 02C8 00
    NOP                                      ; 02C9 00
    NOP                                      ; 02CA 00
    NOP                                      ; 02CB 00
    NOP                                      ; 02CC 00
    NOP                                      ; 02CD 00
    NOP                                      ; 02CE 00
    NOP                                      ; 02CF 00
    NOP                                      ; 02D0 00
    NOP                                      ; 02D1 00
    NOP                                      ; 02D2 00
    NOP                                      ; 02D3 00
    NOP                                      ; 02D4 00
    NOP                                      ; 02D5 00
    NOP                                      ; 02D6 00
    NOP                                      ; 02D7 00
    NOP                                      ; 02D8 00
    NOP                                      ; 02D9 00
    NOP                                      ; 02DA 00
    NOP                                      ; 02DB 00
    NOP                                      ; 02DC 00
    NOP                                      ; 02DD 00
    NOP                                      ; 02DE 00
    NOP                                      ; 02DF 00
    NOP                                      ; 02E0 00
    NOP                                      ; 02E1 00
    NOP                                      ; 02E2 00
    NOP                                      ; 02E3 00
    NOP                                      ; 02E4 00
    NOP                                      ; 02E5 00
    NOP                                      ; 02E6 00
    NOP                                      ; 02E7 00
    NOP                                      ; 02E8 00
    NOP                                      ; 02E9 00
    NOP                                      ; 02EA 00
    NOP                                      ; 02EB 00
    NOP                                      ; 02EC 00
    NOP                                      ; 02ED 00
    NOP                                      ; 02EE 00
    NOP                                      ; 02EF 00
    NOP                                      ; 02F0 00
    NOP                                      ; 02F1 00
    NOP                                      ; 02F2 00
    NOP                                      ; 02F3 00
    NOP                                      ; 02F4 00
    NOP                                      ; 02F5 00
    NOP                                      ; 02F6 00
    NOP                                      ; 02F7 00
    NOP                                      ; 02F8 00
    NOP                                      ; 02F9 00
    NOP                                      ; 02FA 00
    NOP                                      ; 02FB 00
    NOP                                      ; 02FC 00
    NOP                                      ; 02FD 00
    NOP                                      ; 02FE 00
    NOP                                      ; 02FF 00
    NOP                                      ; 0300 00
    NOP                                      ; 0301 00
    NOP                                      ; 0302 00
    NOP                                      ; 0303 00
    NOP                                      ; 0304 00
    NOP                                      ; 0305 00
    NOP                                      ; 0306 00
    NOP                                      ; 0307 00
    NOP                                      ; 0308 00
    NOP                                      ; 0309 00
    NOP                                      ; 030A 00
    NOP                                      ; 030B 00
    NOP                                      ; 030C 00
    NOP                                      ; 030D 00
    NOP                                      ; 030E 00
    NOP                                      ; 030F 00
    NOP                                      ; 0310 00
    NOP                                      ; 0311 00
    NOP                                      ; 0312 00
    NOP                                      ; 0313 00
    NOP                                      ; 0314 00
    NOP                                      ; 0315 00
    NOP                                      ; 0316 00
    NOP                                      ; 0317 00
    NOP                                      ; 0318 00
    NOP                                      ; 0319 00
    NOP                                      ; 031A 00
    NOP                                      ; 031B 00
    NOP                                      ; 031C 00
    NOP                                      ; 031D 00
    NOP                                      ; 031E 00
    NOP                                      ; 031F 00
    NOP                                      ; 0320 00
    NOP                                      ; 0321 00
    NOP                                      ; 0322 00
    NOP                                      ; 0323 00
    NOP                                      ; 0324 00
    NOP                                      ; 0325 00
    NOP                                      ; 0326 00
    NOP                                      ; 0327 00
    NOP                                      ; 0328 00
    NOP                                      ; 0329 00
    NOP                                      ; 032A 00
    NOP                                      ; 032B 00
    NOP                                      ; 032C 00
    NOP                                      ; 032D 00
    NOP                                      ; 032E 00
    NOP                                      ; 032F 00
    NOP                                      ; 0330 00
    NOP                                      ; 0331 00
    NOP                                      ; 0332 00
    NOP                                      ; 0333 00
    NOP                                      ; 0334 00
    NOP                                      ; 0335 00
    NOP                                      ; 0336 00
    NOP                                      ; 0337 00
    NOP                                      ; 0338 00
    NOP                                      ; 0339 00
    NOP                                      ; 033A 00
    NOP                                      ; 033B 00
    NOP                                      ; 033C 00
    NOP                                      ; 033D 00
    NOP                                      ; 033E 00
    NOP                                      ; 033F 00
    NOP                                      ; 0340 00
    NOP                                      ; 0341 00
    NOP                                      ; 0342 00
    NOP                                      ; 0343 00
    NOP                                      ; 0344 00
    NOP                                      ; 0345 00
    NOP                                      ; 0346 00
    NOP                                      ; 0347 00
    NOP                                      ; 0348 00
    NOP                                      ; 0349 00
    NOP                                      ; 034A 00
    NOP                                      ; 034B 00
    NOP                                      ; 034C 00
    NOP                                      ; 034D 00
    NOP                                      ; 034E 00
    NOP                                      ; 034F 00
    NOP                                      ; 0350 00
    NOP                                      ; 0351 00
    NOP                                      ; 0352 00
    NOP                                      ; 0353 00
    NOP                                      ; 0354 00
    NOP                                      ; 0355 00
    NOP                                      ; 0356 00
    NOP                                      ; 0357 00
    NOP                                      ; 0358 00
    NOP                                      ; 0359 00
    NOP                                      ; 035A 00
    NOP                                      ; 035B 00
    NOP                                      ; 035C 00
    NOP                                      ; 035D 00
    NOP                                      ; 035E 00
    NOP                                      ; 035F 00
    NOP                                      ; 0360 00
    NOP                                      ; 0361 00
    NOP                                      ; 0362 00
    NOP                                      ; 0363 00
    NOP                                      ; 0364 00
    NOP                                      ; 0365 00
    NOP                                      ; 0366 00
    NOP                                      ; 0367 00
    NOP                                      ; 0368 00
    NOP                                      ; 0369 00
    NOP                                      ; 036A 00
    NOP                                      ; 036B 00
    NOP                                      ; 036C 00
    NOP                                      ; 036D 00
    NOP                                      ; 036E 00
    NOP                                      ; 036F 00
    NOP                                      ; 0370 00
    NOP                                      ; 0371 00
    NOP                                      ; 0372 00
    NOP                                      ; 0373 00
    NOP                                      ; 0374 00
    NOP                                      ; 0375 00
    NOP                                      ; 0376 00
    NOP                                      ; 0377 00
    NOP                                      ; 0378 00
    NOP                                      ; 0379 00
    NOP                                      ; 037A 00
    NOP                                      ; 037B 00
    NOP                                      ; 037C 00
    NOP                                      ; 037D 00
    NOP                                      ; 037E 00
    NOP                                      ; 037F 00
    NOP                                      ; 0380 00
    NOP                                      ; 0381 00
    NOP                                      ; 0382 00
    NOP                                      ; 0383 00
    NOP                                      ; 0384 00
    NOP                                      ; 0385 00
    NOP                                      ; 0386 00
    NOP                                      ; 0387 00
    NOP                                      ; 0388 00
    NOP                                      ; 0389 00
    NOP                                      ; 038A 00
    NOP                                      ; 038B 00
    NOP                                      ; 038C 00
    NOP                                      ; 038D 00
    NOP                                      ; 038E 00
    NOP                                      ; 038F 00
    NOP                                      ; 0390 00
    NOP                                      ; 0391 00
    NOP                                      ; 0392 00
    NOP                                      ; 0393 00
    NOP                                      ; 0394 00
    NOP                                      ; 0395 00
    NOP                                      ; 0396 00
    NOP                                      ; 0397 00
    NOP                                      ; 0398 00
    NOP                                      ; 0399 00
    NOP                                      ; 039A 00
    NOP                                      ; 039B 00
    NOP                                      ; 039C 00
    NOP                                      ; 039D 00
    NOP                                      ; 039E 00
    NOP                                      ; 039F 00
    NOP                                      ; 03A0 00
    NOP                                      ; 03A1 00
    NOP                                      ; 03A2 00
    NOP                                      ; 03A3 00
    NOP                                      ; 03A4 00
    NOP                                      ; 03A5 00
    NOP                                      ; 03A6 00
    NOP                                      ; 03A7 00
    NOP                                      ; 03A8 00
    NOP                                      ; 03A9 00
    NOP                                      ; 03AA 00
    NOP                                      ; 03AB 00
    NOP                                      ; 03AC 00
    NOP                                      ; 03AD 00
    NOP                                      ; 03AE 00
    NOP                                      ; 03AF 00
    NOP                                      ; 03B0 00
    NOP                                      ; 03B1 00
    NOP                                      ; 03B2 00
    NOP                                      ; 03B3 00
    NOP                                      ; 03B4 00
    NOP                                      ; 03B5 00
    NOP                                      ; 03B6 00
    NOP                                      ; 03B7 00
    NOP                                      ; 03B8 00
    NOP                                      ; 03B9 00
    NOP                                      ; 03BA 00
    NOP                                      ; 03BB 00
    NOP                                      ; 03BC 00
    NOP                                      ; 03BD 00
    NOP                                      ; 03BE 00
    NOP                                      ; 03BF 00
    NOP                                      ; 03C0 00
    NOP                                      ; 03C1 00
    NOP                                      ; 03C2 00
    NOP                                      ; 03C3 00
    NOP                                      ; 03C4 00
    NOP                                      ; 03C5 00
    NOP                                      ; 03C6 00
    NOP                                      ; 03C7 00
    NOP                                      ; 03C8 00
    NOP                                      ; 03C9 00
    NOP                                      ; 03CA 00
    NOP                                      ; 03CB 00
    NOP                                      ; 03CC 00
    NOP                                      ; 03CD 00
    NOP                                      ; 03CE 00
    NOP                                      ; 03CF 00
    NOP                                      ; 03D0 00
    NOP                                      ; 03D1 00
    NOP                                      ; 03D2 00
    NOP                                      ; 03D3 00
    NOP                                      ; 03D4 00
    NOP                                      ; 03D5 00
    NOP                                      ; 03D6 00
    NOP                                      ; 03D7 00
    NOP                                      ; 03D8 00
    NOP                                      ; 03D9 00
    NOP                                      ; 03DA 00
    NOP                                      ; 03DB 00
    NOP                                      ; 03DC 00
    NOP                                      ; 03DD 00
    NOP                                      ; 03DE 00
    NOP                                      ; 03DF 00
    NOP                                      ; 03E0 00
    NOP                                      ; 03E1 00
    NOP                                      ; 03E2 00
    NOP                                      ; 03E3 00
    NOP                                      ; 03E4 00
    NOP                                      ; 03E5 00
    NOP                                      ; 03E6 00
    NOP                                      ; 03E7 00
    NOP                                      ; 03E8 00
    NOP                                      ; 03E9 00
    NOP                                      ; 03EA 00
    NOP                                      ; 03EB 00
    NOP                                      ; 03EC 00
    NOP                                      ; 03ED 00
    NOP                                      ; 03EE 00
    NOP                                      ; 03EF 00
    NOP                                      ; 03F0 00
    NOP                                      ; 03F1 00
    NOP                                      ; 03F2 00
    NOP                                      ; 03F3 00
    NOP                                      ; 03F4 00
    NOP                                      ; 03F5 00
    NOP                                      ; 03F6 00
    NOP                                      ; 03F7 00
    NOP                                      ; 03F8 00
    NOP                                      ; 03F9 00
    NOP                                      ; 03FA 00
    NOP                                      ; 03FB 00
    NOP                                      ; 03FC 00
    NOP                                      ; 03FD 00
    NOP                                      ; 03FE 00
    NOP                                      ; 03FF 00
    NOP                                      ; 0400 00
    NOP                                      ; 0401 00
    NOP                                      ; 0402 00
    NOP                                      ; 0403 00
    NOP                                      ; 0404 00
    NOP                                      ; 0405 00
    NOP                                      ; 0406 00
    NOP                                      ; 0407 00
    NOP                                      ; 0408 00
    NOP                                      ; 0409 00
    NOP                                      ; 040A 00
    NOP                                      ; 040B 00
    NOP                                      ; 040C 00
    NOP                                      ; 040D 00
    NOP                                      ; 040E 00
    NOP                                      ; 040F 00
    NOP                                      ; 0410 00
    NOP                                      ; 0411 00
    NOP                                      ; 0412 00
    NOP                                      ; 0413 00
    NOP                                      ; 0414 00
    NOP                                      ; 0415 00
    NOP                                      ; 0416 00
    NOP                                      ; 0417 00
    NOP                                      ; 0418 00
    NOP                                      ; 0419 00
    NOP                                      ; 041A 00
    NOP                                      ; 041B 00
    NOP                                      ; 041C 00
    NOP                                      ; 041D 00
    NOP                                      ; 041E 00
    NOP                                      ; 041F 00
    NOP                                      ; 0420 00
    NOP                                      ; 0421 00
    NOP                                      ; 0422 00
    NOP                                      ; 0423 00
    NOP                                      ; 0424 00
    NOP                                      ; 0425 00
    NOP                                      ; 0426 00
    NOP                                      ; 0427 00
    NOP                                      ; 0428 00
    NOP                                      ; 0429 00
    NOP                                      ; 042A 00
    NOP                                      ; 042B 00
    NOP                                      ; 042C 00
    NOP                                      ; 042D 00
    NOP                                      ; 042E 00
    NOP                                      ; 042F 00
    NOP                                      ; 0430 00
    NOP                                      ; 0431 00
    NOP                                      ; 0432 00
    NOP                                      ; 0433 00
    NOP                                      ; 0434 00
    NOP                                      ; 0435 00
    NOP                                      ; 0436 00
    NOP                                      ; 0437 00
    NOP                                      ; 0438 00
    NOP                                      ; 0439 00
    NOP                                      ; 043A 00
    NOP                                      ; 043B 00
    NOP                                      ; 043C 00
    NOP                                      ; 043D 00
    NOP                                      ; 043E 00
    NOP                                      ; 043F 00
    NOP                                      ; 0440 00
    NOP                                      ; 0441 00
    NOP                                      ; 0442 00
    NOP                                      ; 0443 00
    NOP                                      ; 0444 00
    NOP                                      ; 0445 00
    NOP                                      ; 0446 00
    NOP                                      ; 0447 00
    NOP                                      ; 0448 00
    NOP                                      ; 0449 00
    NOP                                      ; 044A 00
    NOP                                      ; 044B 00
    NOP                                      ; 044C 00
    NOP                                      ; 044D 00
    NOP                                      ; 044E 00
    NOP                                      ; 044F 00
    NOP                                      ; 0450 00
    NOP                                      ; 0451 00
    NOP                                      ; 0452 00
    NOP                                      ; 0453 00
    NOP                                      ; 0454 00
    NOP                                      ; 0455 00
    NOP                                      ; 0456 00
    NOP                                      ; 0457 00
    NOP                                      ; 0458 00
    NOP                                      ; 0459 00
    NOP                                      ; 045A 00
    NOP                                      ; 045B 00
    NOP                                      ; 045C 00
    NOP                                      ; 045D 00
    NOP                                      ; 045E 00
    NOP                                      ; 045F 00
    NOP                                      ; 0460 00
    NOP                                      ; 0461 00
    NOP                                      ; 0462 00
    NOP                                      ; 0463 00
    NOP                                      ; 0464 00
    NOP                                      ; 0465 00
    NOP                                      ; 0466 00
    NOP                                      ; 0467 00
    NOP                                      ; 0468 00
    NOP                                      ; 0469 00
    NOP                                      ; 046A 00
    NOP                                      ; 046B 00
    NOP                                      ; 046C 00
    NOP                                      ; 046D 00
    NOP                                      ; 046E 00
    NOP                                      ; 046F 00
    NOP                                      ; 0470 00
    NOP                                      ; 0471 00
    NOP                                      ; 0472 00
    NOP                                      ; 0473 00
    NOP                                      ; 0474 00
    NOP                                      ; 0475 00
    NOP                                      ; 0476 00
    NOP                                      ; 0477 00
    NOP                                      ; 0478 00
    NOP                                      ; 0479 00
    NOP                                      ; 047A 00
    NOP                                      ; 047B 00
    NOP                                      ; 047C 00
    NOP                                      ; 047D 00
    NOP                                      ; 047E 00
    NOP                                      ; 047F 00
    NOP                                      ; 0480 00
    NOP                                      ; 0481 00
    NOP                                      ; 0482 00
    NOP                                      ; 0483 00
    NOP                                      ; 0484 00
    NOP                                      ; 0485 00
    NOP                                      ; 0486 00
    NOP                                      ; 0487 00
    NOP                                      ; 0488 00
    NOP                                      ; 0489 00
    NOP                                      ; 048A 00
    NOP                                      ; 048B 00
    NOP                                      ; 048C 00
    NOP                                      ; 048D 00
    NOP                                      ; 048E 00
    NOP                                      ; 048F 00
    NOP                                      ; 0490 00
    NOP                                      ; 0491 00
    NOP                                      ; 0492 00
    NOP                                      ; 0493 00
    NOP                                      ; 0494 00
    NOP                                      ; 0495 00
    NOP                                      ; 0496 00
    NOP                                      ; 0497 00
    NOP                                      ; 0498 00
    NOP                                      ; 0499 00
    NOP                                      ; 049A 00
    NOP                                      ; 049B 00
    NOP                                      ; 049C 00
    NOP                                      ; 049D 00
    NOP                                      ; 049E 00
    NOP                                      ; 049F 00
    NOP                                      ; 04A0 00
    NOP                                      ; 04A1 00
    NOP                                      ; 04A2 00
    NOP                                      ; 04A3 00
    NOP                                      ; 04A4 00
    NOP                                      ; 04A5 00
    NOP                                      ; 04A6 00
    NOP                                      ; 04A7 00
    NOP                                      ; 04A8 00
    NOP                                      ; 04A9 00
    NOP                                      ; 04AA 00
    NOP                                      ; 04AB 00
    NOP                                      ; 04AC 00
    NOP                                      ; 04AD 00
    NOP                                      ; 04AE 00
    NOP                                      ; 04AF 00
    NOP                                      ; 04B0 00
    NOP                                      ; 04B1 00
    NOP                                      ; 04B2 00
    NOP                                      ; 04B3 00
    NOP                                      ; 04B4 00
    NOP                                      ; 04B5 00
    NOP                                      ; 04B6 00
    NOP                                      ; 04B7 00
    NOP                                      ; 04B8 00
    NOP                                      ; 04B9 00
    NOP                                      ; 04BA 00
    NOP                                      ; 04BB 00
    NOP                                      ; 04BC 00
    NOP                                      ; 04BD 00
    NOP                                      ; 04BE 00
    NOP                                      ; 04BF 00
    NOP                                      ; 04C0 00
    NOP                                      ; 04C1 00
    NOP                                      ; 04C2 00
    NOP                                      ; 04C3 00
    NOP                                      ; 04C4 00
    NOP                                      ; 04C5 00
    NOP                                      ; 04C6 00
    NOP                                      ; 04C7 00
    NOP                                      ; 04C8 00
    NOP                                      ; 04C9 00
    NOP                                      ; 04CA 00
    NOP                                      ; 04CB 00
    NOP                                      ; 04CC 00
    NOP                                      ; 04CD 00
    NOP                                      ; 04CE 00
    NOP                                      ; 04CF 00
    NOP                                      ; 04D0 00
    NOP                                      ; 04D1 00
    NOP                                      ; 04D2 00
    NOP                                      ; 04D3 00
    NOP                                      ; 04D4 00
    NOP                                      ; 04D5 00
    NOP                                      ; 04D6 00
    NOP                                      ; 04D7 00
    NOP                                      ; 04D8 00
    NOP                                      ; 04D9 00
    NOP                                      ; 04DA 00
    NOP                                      ; 04DB 00
    NOP                                      ; 04DC 00
    NOP                                      ; 04DD 00
    NOP                                      ; 04DE 00
    NOP                                      ; 04DF 00
    NOP                                      ; 04E0 00
    NOP                                      ; 04E1 00
    NOP                                      ; 04E2 00
    NOP                                      ; 04E3 00
    NOP                                      ; 04E4 00
    NOP                                      ; 04E5 00
    NOP                                      ; 04E6 00
    NOP                                      ; 04E7 00
    NOP                                      ; 04E8 00
    NOP                                      ; 04E9 00
    NOP                                      ; 04EA 00
    NOP                                      ; 04EB 00
    NOP                                      ; 04EC 00
    NOP                                      ; 04ED 00
    NOP                                      ; 04EE 00
    NOP                                      ; 04EF 00
    NOP                                      ; 04F0 00
    NOP                                      ; 04F1 00
    NOP                                      ; 04F2 00
    NOP                                      ; 04F3 00
    NOP                                      ; 04F4 00
    NOP                                      ; 04F5 00
    NOP                                      ; 04F6 00
    NOP                                      ; 04F7 00
    NOP                                      ; 04F8 00
    NOP                                      ; 04F9 00
    NOP                                      ; 04FA 00
    NOP                                      ; 04FB 00
    NOP                                      ; 04FC 00
    NOP                                      ; 04FD 00
    NOP                                      ; 04FE 00
    NOP                                      ; 04FF 00
    NOP                                      ; 0500 00
    NOP                                      ; 0501 00
    NOP                                      ; 0502 00
    NOP                                      ; 0503 00
    NOP                                      ; 0504 00
    NOP                                      ; 0505 00
    NOP                                      ; 0506 00
    NOP                                      ; 0507 00
    NOP                                      ; 0508 00
    NOP                                      ; 0509 00
    NOP                                      ; 050A 00
    NOP                                      ; 050B 00
    NOP                                      ; 050C 00
    NOP                                      ; 050D 00
    NOP                                      ; 050E 00
    NOP                                      ; 050F 00
    NOP                                      ; 0510 00
    NOP                                      ; 0511 00
    NOP                                      ; 0512 00
    NOP                                      ; 0513 00
    NOP                                      ; 0514 00
    NOP                                      ; 0515 00
    NOP                                      ; 0516 00
    NOP                                      ; 0517 00
    NOP                                      ; 0518 00
    NOP                                      ; 0519 00
    NOP                                      ; 051A 00
    NOP                                      ; 051B 00
    NOP                                      ; 051C 00
    NOP                                      ; 051D 00
    NOP                                      ; 051E 00
    NOP                                      ; 051F 00
    NOP                                      ; 0520 00
    NOP                                      ; 0521 00
    NOP                                      ; 0522 00
    NOP                                      ; 0523 00
    NOP                                      ; 0524 00
    NOP                                      ; 0525 00
    NOP                                      ; 0526 00
    NOP                                      ; 0527 00
    NOP                                      ; 0528 00
    NOP                                      ; 0529 00
    NOP                                      ; 052A 00
    NOP                                      ; 052B 00
    NOP                                      ; 052C 00
    NOP                                      ; 052D 00
    NOP                                      ; 052E 00
    NOP                                      ; 052F 00
    NOP                                      ; 0530 00
    NOP                                      ; 0531 00
    NOP                                      ; 0532 00
    NOP                                      ; 0533 00
    NOP                                      ; 0534 00
    NOP                                      ; 0535 00
    NOP                                      ; 0536 00
    NOP                                      ; 0537 00
    NOP                                      ; 0538 00
    NOP                                      ; 0539 00
    NOP                                      ; 053A 00
    NOP                                      ; 053B 00
    NOP                                      ; 053C 00
    NOP                                      ; 053D 00
    NOP                                      ; 053E 00
    NOP                                      ; 053F 00
    NOP                                      ; 0540 00
    NOP                                      ; 0541 00
    NOP                                      ; 0542 00
    NOP                                      ; 0543 00
    NOP                                      ; 0544 00
    NOP                                      ; 0545 00
    NOP                                      ; 0546 00
    NOP                                      ; 0547 00
    NOP                                      ; 0548 00
    NOP                                      ; 0549 00
    NOP                                      ; 054A 00
    NOP                                      ; 054B 00
    NOP                                      ; 054C 00
    NOP                                      ; 054D 00
    NOP                                      ; 054E 00
    NOP                                      ; 054F 00
    NOP                                      ; 0550 00
    NOP                                      ; 0551 00
    NOP                                      ; 0552 00
    NOP                                      ; 0553 00
    NOP                                      ; 0554 00
    NOP                                      ; 0555 00
    NOP                                      ; 0556 00
    NOP                                      ; 0557 00
    NOP                                      ; 0558 00
    NOP                                      ; 0559 00
    NOP                                      ; 055A 00
    NOP                                      ; 055B 00
    NOP                                      ; 055C 00
    NOP                                      ; 055D 00
    NOP                                      ; 055E 00
    NOP                                      ; 055F 00
    NOP                                      ; 0560 00
    NOP                                      ; 0561 00
    NOP                                      ; 0562 00
    NOP                                      ; 0563 00
    NOP                                      ; 0564 00
    NOP                                      ; 0565 00
    NOP                                      ; 0566 00
    NOP                                      ; 0567 00
    NOP                                      ; 0568 00
    NOP                                      ; 0569 00
    NOP                                      ; 056A 00
    NOP                                      ; 056B 00
    NOP                                      ; 056C 00
    NOP                                      ; 056D 00
    NOP                                      ; 056E 00
    NOP                                      ; 056F 00
    NOP                                      ; 0570 00
    NOP                                      ; 0571 00
    NOP                                      ; 0572 00
    NOP                                      ; 0573 00
    NOP                                      ; 0574 00
    NOP                                      ; 0575 00
    NOP                                      ; 0576 00
    NOP                                      ; 0577 00
    NOP                                      ; 0578 00
    NOP                                      ; 0579 00
    NOP                                      ; 057A 00
    NOP                                      ; 057B 00
    NOP                                      ; 057C 00
    NOP                                      ; 057D 00
    NOP                                      ; 057E 00
    NOP                                      ; 057F 00
    NOP                                      ; 0580 00
    NOP                                      ; 0581 00
    NOP                                      ; 0582 00
    NOP                                      ; 0583 00
    NOP                                      ; 0584 00
    NOP                                      ; 0585 00
    NOP                                      ; 0586 00
    NOP                                      ; 0587 00
    NOP                                      ; 0588 00
    NOP                                      ; 0589 00
    NOP                                      ; 058A 00
    NOP                                      ; 058B 00
    NOP                                      ; 058C 00
    NOP                                      ; 058D 00
    NOP                                      ; 058E 00
    NOP                                      ; 058F 00
    NOP                                      ; 0590 00
    NOP                                      ; 0591 00
    NOP                                      ; 0592 00
    NOP                                      ; 0593 00
    NOP                                      ; 0594 00
    NOP                                      ; 0595 00
    NOP                                      ; 0596 00
    NOP                                      ; 0597 00
    NOP                                      ; 0598 00
    NOP                                      ; 0599 00
    NOP                                      ; 059A 00
    NOP                                      ; 059B 00
    NOP                                      ; 059C 00
    NOP                                      ; 059D 00
    NOP                                      ; 059E 00
    NOP                                      ; 059F 00
    NOP                                      ; 05A0 00
    NOP                                      ; 05A1 00
    NOP                                      ; 05A2 00
    NOP                                      ; 05A3 00
    NOP                                      ; 05A4 00
    NOP                                      ; 05A5 00
    NOP                                      ; 05A6 00
    NOP                                      ; 05A7 00
    NOP                                      ; 05A8 00
    NOP                                      ; 05A9 00
    NOP                                      ; 05AA 00
    NOP                                      ; 05AB 00
    NOP                                      ; 05AC 00
    NOP                                      ; 05AD 00
    NOP                                      ; 05AE 00
    NOP                                      ; 05AF 00
    NOP                                      ; 05B0 00
    NOP                                      ; 05B1 00
    NOP                                      ; 05B2 00
    NOP                                      ; 05B3 00
    NOP                                      ; 05B4 00
    NOP                                      ; 05B5 00
    NOP                                      ; 05B6 00
    NOP                                      ; 05B7 00
    NOP                                      ; 05B8 00
    NOP                                      ; 05B9 00
    NOP                                      ; 05BA 00
    NOP                                      ; 05BB 00
    NOP                                      ; 05BC 00
    NOP                                      ; 05BD 00
    NOP                                      ; 05BE 00
    NOP                                      ; 05BF 00
    NOP                                      ; 05C0 00
    NOP                                      ; 05C1 00
    NOP                                      ; 05C2 00
    NOP                                      ; 05C3 00
    NOP                                      ; 05C4 00
    NOP                                      ; 05C5 00
    NOP                                      ; 05C6 00
    NOP                                      ; 05C7 00
    NOP                                      ; 05C8 00
    NOP                                      ; 05C9 00
    NOP                                      ; 05CA 00
    NOP                                      ; 05CB 00
    NOP                                      ; 05CC 00
    NOP                                      ; 05CD 00
    NOP                                      ; 05CE 00
    NOP                                      ; 05CF 00
    NOP                                      ; 05D0 00
    NOP                                      ; 05D1 00
    NOP                                      ; 05D2 00
    NOP                                      ; 05D3 00
    NOP                                      ; 05D4 00
    NOP                                      ; 05D5 00
    NOP                                      ; 05D6 00
    NOP                                      ; 05D7 00
    NOP                                      ; 05D8 00
    NOP                                      ; 05D9 00
    NOP                                      ; 05DA 00
    NOP                                      ; 05DB 00
    NOP                                      ; 05DC 00
    NOP                                      ; 05DD 00
    NOP                                      ; 05DE 00
    NOP                                      ; 05DF 00
    NOP                                      ; 05E0 00
    NOP                                      ; 05E1 00
    NOP                                      ; 05E2 00
    NOP                                      ; 05E3 00
    NOP                                      ; 05E4 00
    NOP                                      ; 05E5 00
    NOP                                      ; 05E6 00
    NOP                                      ; 05E7 00
    NOP                                      ; 05E8 00
    NOP                                      ; 05E9 00
    NOP                                      ; 05EA 00
    NOP                                      ; 05EB 00
    NOP                                      ; 05EC 00
    NOP                                      ; 05ED 00
    NOP                                      ; 05EE 00
    NOP                                      ; 05EF 00
    NOP                                      ; 05F0 00
    NOP                                      ; 05F1 00
    NOP                                      ; 05F2 00
    NOP                                      ; 05F3 00
    NOP                                      ; 05F4 00
    NOP                                      ; 05F5 00
    NOP                                      ; 05F6 00
    NOP                                      ; 05F7 00
    NOP                                      ; 05F8 00
    NOP                                      ; 05F9 00
    NOP                                      ; 05FA 00
    NOP                                      ; 05FB 00
    NOP                                      ; 05FC 00
    NOP                                      ; 05FD 00
    NOP                                      ; 05FE 00
    NOP                                      ; 05FF 00
    NOP                                      ; 0600 00
    NOP                                      ; 0601 00
    NOP                                      ; 0602 00
    NOP                                      ; 0603 00
    NOP                                      ; 0604 00
    NOP                                      ; 0605 00
    NOP                                      ; 0606 00
    NOP                                      ; 0607 00
    NOP                                      ; 0608 00
    NOP                                      ; 0609 00
    NOP                                      ; 060A 00
    NOP                                      ; 060B 00
    NOP                                      ; 060C 00
    NOP                                      ; 060D 00
    NOP                                      ; 060E 00
    NOP                                      ; 060F 00
    NOP                                      ; 0610 00
    NOP                                      ; 0611 00
    NOP                                      ; 0612 00
    NOP                                      ; 0613 00
    NOP                                      ; 0614 00
    NOP                                      ; 0615 00
    NOP                                      ; 0616 00
    NOP                                      ; 0617 00
    NOP                                      ; 0618 00
    NOP                                      ; 0619 00
    NOP                                      ; 061A 00
    NOP                                      ; 061B 00
    NOP                                      ; 061C 00
    NOP                                      ; 061D 00
    NOP                                      ; 061E 00
    NOP                                      ; 061F 00
    NOP                                      ; 0620 00
    NOP                                      ; 0621 00
    NOP                                      ; 0622 00
    NOP                                      ; 0623 00
    NOP                                      ; 0624 00
    NOP                                      ; 0625 00
    NOP                                      ; 0626 00
    NOP                                      ; 0627 00
    NOP                                      ; 0628 00
    NOP                                      ; 0629 00
    NOP                                      ; 062A 00
    NOP                                      ; 062B 00
    NOP                                      ; 062C 00
    NOP                                      ; 062D 00
    NOP                                      ; 062E 00
    NOP                                      ; 062F 00
    NOP                                      ; 0630 00
    NOP                                      ; 0631 00
    NOP                                      ; 0632 00
    NOP                                      ; 0633 00
    NOP                                      ; 0634 00
    NOP                                      ; 0635 00
    NOP                                      ; 0636 00
    NOP                                      ; 0637 00
    NOP                                      ; 0638 00
    NOP                                      ; 0639 00
    NOP                                      ; 063A 00
    NOP                                      ; 063B 00
    NOP                                      ; 063C 00
    NOP                                      ; 063D 00
    NOP                                      ; 063E 00
    NOP                                      ; 063F 00
    NOP                                      ; 0640 00
    NOP                                      ; 0641 00
    NOP                                      ; 0642 00
    NOP                                      ; 0643 00
    NOP                                      ; 0644 00
    NOP                                      ; 0645 00
    NOP                                      ; 0646 00
    NOP                                      ; 0647 00
    NOP                                      ; 0648 00
    NOP                                      ; 0649 00
    NOP                                      ; 064A 00
    NOP                                      ; 064B 00
    NOP                                      ; 064C 00
    NOP                                      ; 064D 00
    NOP                                      ; 064E 00
    NOP                                      ; 064F 00
    NOP                                      ; 0650 00
    NOP                                      ; 0651 00
    NOP                                      ; 0652 00
    NOP                                      ; 0653 00
    NOP                                      ; 0654 00
    NOP                                      ; 0655 00
    NOP                                      ; 0656 00
    NOP                                      ; 0657 00
    NOP                                      ; 0658 00
    NOP                                      ; 0659 00
    NOP                                      ; 065A 00
    NOP                                      ; 065B 00
    NOP                                      ; 065C 00
    NOP                                      ; 065D 00
    NOP                                      ; 065E 00
    NOP                                      ; 065F 00
    NOP                                      ; 0660 00
    NOP                                      ; 0661 00
    NOP                                      ; 0662 00
    NOP                                      ; 0663 00
    NOP                                      ; 0664 00
    NOP                                      ; 0665 00
    NOP                                      ; 0666 00
    NOP                                      ; 0667 00
    NOP                                      ; 0668 00
    NOP                                      ; 0669 00
    NOP                                      ; 066A 00
    NOP                                      ; 066B 00
    NOP                                      ; 066C 00
    NOP                                      ; 066D 00
    NOP                                      ; 066E 00
    NOP                                      ; 066F 00
    NOP                                      ; 0670 00
    NOP                                      ; 0671 00
    NOP                                      ; 0672 00
    NOP                                      ; 0673 00
    NOP                                      ; 0674 00
    NOP                                      ; 0675 00
    NOP                                      ; 0676 00
    NOP                                      ; 0677 00
    NOP                                      ; 0678 00
    NOP                                      ; 0679 00
    NOP                                      ; 067A 00
    NOP                                      ; 067B 00
    NOP                                      ; 067C 00
    NOP                                      ; 067D 00
    NOP                                      ; 067E 00
    NOP                                      ; 067F 00
    NOP                                      ; 0680 00
    NOP                                      ; 0681 00
    NOP                                      ; 0682 00
    NOP                                      ; 0683 00
    NOP                                      ; 0684 00
    NOP                                      ; 0685 00
    NOP                                      ; 0686 00
    NOP                                      ; 0687 00
    NOP                                      ; 0688 00
    NOP                                      ; 0689 00
    NOP                                      ; 068A 00
    NOP                                      ; 068B 00
    NOP                                      ; 068C 00
    NOP                                      ; 068D 00
    NOP                                      ; 068E 00
    NOP                                      ; 068F 00
    NOP                                      ; 0690 00
    NOP                                      ; 0691 00
    NOP                                      ; 0692 00
    NOP                                      ; 0693 00
    NOP                                      ; 0694 00
    NOP                                      ; 0695 00
    NOP                                      ; 0696 00
    NOP                                      ; 0697 00
    NOP                                      ; 0698 00
    NOP                                      ; 0699 00
    NOP                                      ; 069A 00
    NOP                                      ; 069B 00
    NOP                                      ; 069C 00
    NOP                                      ; 069D 00
    NOP                                      ; 069E 00
    NOP                                      ; 069F 00
    NOP                                      ; 06A0 00
    NOP                                      ; 06A1 00
    NOP                                      ; 06A2 00
    NOP                                      ; 06A3 00
    NOP                                      ; 06A4 00
    NOP                                      ; 06A5 00
    NOP                                      ; 06A6 00
    NOP                                      ; 06A7 00
    NOP                                      ; 06A8 00
    NOP                                      ; 06A9 00
    NOP                                      ; 06AA 00
    NOP                                      ; 06AB 00
    NOP                                      ; 06AC 00
    NOP                                      ; 06AD 00
    NOP                                      ; 06AE 00
    NOP                                      ; 06AF 00
    NOP                                      ; 06B0 00
    NOP                                      ; 06B1 00
    NOP                                      ; 06B2 00
    NOP                                      ; 06B3 00
    NOP                                      ; 06B4 00
    NOP                                      ; 06B5 00
    NOP                                      ; 06B6 00
    NOP                                      ; 06B7 00
    NOP                                      ; 06B8 00
    NOP                                      ; 06B9 00
    NOP                                      ; 06BA 00
    NOP                                      ; 06BB 00
    NOP                                      ; 06BC 00
    NOP                                      ; 06BD 00
    NOP                                      ; 06BE 00
    NOP                                      ; 06BF 00
    NOP                                      ; 06C0 00
    NOP                                      ; 06C1 00
    NOP                                      ; 06C2 00
    NOP                                      ; 06C3 00
    NOP                                      ; 06C4 00
    NOP                                      ; 06C5 00
    NOP                                      ; 06C6 00
    NOP                                      ; 06C7 00
    NOP                                      ; 06C8 00
    NOP                                      ; 06C9 00
    NOP                                      ; 06CA 00
    NOP                                      ; 06CB 00
    NOP                                      ; 06CC 00
    NOP                                      ; 06CD 00
    NOP                                      ; 06CE 00
    NOP                                      ; 06CF 00
    NOP                                      ; 06D0 00
    NOP                                      ; 06D1 00
    NOP                                      ; 06D2 00
    NOP                                      ; 06D3 00
    NOP                                      ; 06D4 00
    NOP                                      ; 06D5 00
    NOP                                      ; 06D6 00
    NOP                                      ; 06D7 00
    NOP                                      ; 06D8 00
    NOP                                      ; 06D9 00
    NOP                                      ; 06DA 00
    NOP                                      ; 06DB 00
    NOP                                      ; 06DC 00
    NOP                                      ; 06DD 00
    NOP                                      ; 06DE 00
    NOP                                      ; 06DF 00
    NOP                                      ; 06E0 00
    NOP                                      ; 06E1 00
    NOP                                      ; 06E2 00
    NOP                                      ; 06E3 00
    NOP                                      ; 06E4 00
    NOP                                      ; 06E5 00
    NOP                                      ; 06E6 00
    NOP                                      ; 06E7 00
    NOP                                      ; 06E8 00
    NOP                                      ; 06E9 00
    NOP                                      ; 06EA 00
    NOP                                      ; 06EB 00
    NOP                                      ; 06EC 00
    NOP                                      ; 06ED 00
    NOP                                      ; 06EE 00
    NOP                                      ; 06EF 00
    NOP                                      ; 06F0 00
    NOP                                      ; 06F1 00
    NOP                                      ; 06F2 00
    NOP                                      ; 06F3 00
    NOP                                      ; 06F4 00
    NOP                                      ; 06F5 00
    NOP                                      ; 06F6 00
    NOP                                      ; 06F7 00
    NOP                                      ; 06F8 00
    NOP                                      ; 06F9 00
    NOP                                      ; 06FA 00
    NOP                                      ; 06FB 00
    NOP                                      ; 06FC 00
    NOP                                      ; 06FD 00
    NOP                                      ; 06FE 00
    NOP                                      ; 06FF 00
    NOP                                      ; 0700 00
    NOP                                      ; 0701 00
    NOP                                      ; 0702 00
    NOP                                      ; 0703 00
    NOP                                      ; 0704 00
    NOP                                      ; 0705 00
    NOP                                      ; 0706 00
    NOP                                      ; 0707 00
    NOP                                      ; 0708 00
    NOP                                      ; 0709 00
    NOP                                      ; 070A 00
    NOP                                      ; 070B 00
    NOP                                      ; 070C 00
    NOP                                      ; 070D 00
    NOP                                      ; 070E 00
    NOP                                      ; 070F 00
    NOP                                      ; 0710 00
    NOP                                      ; 0711 00
    NOP                                      ; 0712 00
    NOP                                      ; 0713 00
    NOP                                      ; 0714 00
    NOP                                      ; 0715 00
    NOP                                      ; 0716 00
    NOP                                      ; 0717 00
    NOP                                      ; 0718 00
    NOP                                      ; 0719 00
    NOP                                      ; 071A 00
    NOP                                      ; 071B 00
    NOP                                      ; 071C 00
    NOP                                      ; 071D 00
    NOP                                      ; 071E 00
    NOP                                      ; 071F 00
    NOP                                      ; 0720 00
    NOP                                      ; 0721 00
    NOP                                      ; 0722 00
    NOP                                      ; 0723 00
    NOP                                      ; 0724 00
    NOP                                      ; 0725 00
    NOP                                      ; 0726 00
    NOP                                      ; 0727 00
    NOP                                      ; 0728 00
    NOP                                      ; 0729 00
    NOP                                      ; 072A 00
    NOP                                      ; 072B 00
    NOP                                      ; 072C 00
    NOP                                      ; 072D 00
    NOP                                      ; 072E 00
    NOP                                      ; 072F 00
    NOP                                      ; 0730 00
    NOP                                      ; 0731 00
    NOP                                      ; 0732 00
    NOP                                      ; 0733 00
    NOP                                      ; 0734 00
    NOP                                      ; 0735 00
    NOP                                      ; 0736 00
    NOP                                      ; 0737 00
    NOP                                      ; 0738 00
    NOP                                      ; 0739 00
    NOP                                      ; 073A 00
    NOP                                      ; 073B 00
    NOP                                      ; 073C 00
    NOP                                      ; 073D 00
    NOP                                      ; 073E 00
    NOP                                      ; 073F 00
    NOP                                      ; 0740 00
    NOP                                      ; 0741 00
    NOP                                      ; 0742 00
    NOP                                      ; 0743 00
    NOP                                      ; 0744 00
    NOP                                      ; 0745 00
    NOP                                      ; 0746 00
    NOP                                      ; 0747 00
    NOP                                      ; 0748 00
    NOP                                      ; 0749 00
    NOP                                      ; 074A 00
    NOP                                      ; 074B 00
    NOP                                      ; 074C 00
    NOP                                      ; 074D 00
    NOP                                      ; 074E 00
    NOP                                      ; 074F 00
    NOP                                      ; 0750 00
    NOP                                      ; 0751 00
    NOP                                      ; 0752 00
    NOP                                      ; 0753 00
    NOP                                      ; 0754 00
    NOP                                      ; 0755 00
    NOP                                      ; 0756 00
    NOP                                      ; 0757 00
    NOP                                      ; 0758 00
    NOP                                      ; 0759 00
    NOP                                      ; 075A 00
    NOP                                      ; 075B 00
    NOP                                      ; 075C 00
    NOP                                      ; 075D 00
    NOP                                      ; 075E 00
    NOP                                      ; 075F 00
    NOP                                      ; 0760 00
    NOP                                      ; 0761 00
    NOP                                      ; 0762 00
    NOP                                      ; 0763 00
    NOP                                      ; 0764 00
    NOP                                      ; 0765 00
    NOP                                      ; 0766 00
    NOP                                      ; 0767 00
    NOP                                      ; 0768 00
    NOP                                      ; 0769 00
    NOP                                      ; 076A 00
    NOP                                      ; 076B 00
    NOP                                      ; 076C 00
    NOP                                      ; 076D 00
    NOP                                      ; 076E 00
    NOP                                      ; 076F 00
    NOP                                      ; 0770 00
    NOP                                      ; 0771 00
    NOP                                      ; 0772 00
    NOP                                      ; 0773 00
    NOP                                      ; 0774 00
    NOP                                      ; 0775 00
    NOP                                      ; 0776 00
    NOP                                      ; 0777 00
    NOP                                      ; 0778 00
    NOP                                      ; 0779 00
    NOP                                      ; 077A 00
    NOP                                      ; 077B 00
    NOP                                      ; 077C 00
    NOP                                      ; 077D 00
    NOP                                      ; 077E 00
    NOP                                      ; 077F 00
    NOP                                      ; 0780 00
    NOP                                      ; 0781 00
    NOP                                      ; 0782 00
    NOP                                      ; 0783 00
    NOP                                      ; 0784 00
    NOP                                      ; 0785 00
    NOP                                      ; 0786 00
    NOP                                      ; 0787 00
    NOP                                      ; 0788 00
    NOP                                      ; 0789 00
    NOP                                      ; 078A 00
    NOP                                      ; 078B 00
    NOP                                      ; 078C 00
    NOP                                      ; 078D 00
    NOP                                      ; 078E 00
    NOP                                      ; 078F 00
    NOP                                      ; 0790 00
    NOP                                      ; 0791 00
    NOP                                      ; 0792 00
    NOP                                      ; 0793 00
    NOP                                      ; 0794 00
    NOP                                      ; 0795 00
    NOP                                      ; 0796 00
    NOP                                      ; 0797 00
    NOP                                      ; 0798 00
    NOP                                      ; 0799 00
    NOP                                      ; 079A 00
    NOP                                      ; 079B 00
    NOP                                      ; 079C 00
    NOP                                      ; 079D 00
    NOP                                      ; 079E 00
    NOP                                      ; 079F 00
    NOP                                      ; 07A0 00
    NOP                                      ; 07A1 00
    NOP                                      ; 07A2 00
    NOP                                      ; 07A3 00
    NOP                                      ; 07A4 00
    NOP                                      ; 07A5 00
    NOP                                      ; 07A6 00
    NOP                                      ; 07A7 00
    NOP                                      ; 07A8 00
    NOP                                      ; 07A9 00
    NOP                                      ; 07AA 00
    NOP                                      ; 07AB 00
    NOP                                      ; 07AC 00
    NOP                                      ; 07AD 00
    NOP                                      ; 07AE 00
    NOP                                      ; 07AF 00
    NOP                                      ; 07B0 00
    NOP                                      ; 07B1 00
    NOP                                      ; 07B2 00
    NOP                                      ; 07B3 00
    NOP                                      ; 07B4 00
    NOP                                      ; 07B5 00
    NOP                                      ; 07B6 00
    NOP                                      ; 07B7 00
    NOP                                      ; 07B8 00
    NOP                                      ; 07B9 00
    NOP                                      ; 07BA 00
    NOP                                      ; 07BB 00
    NOP                                      ; 07BC 00
    NOP                                      ; 07BD 00
    NOP                                      ; 07BE 00
    NOP                                      ; 07BF 00
    NOP                                      ; 07C0 00
    NOP                                      ; 07C1 00
    NOP                                      ; 07C2 00
    NOP                                      ; 07C3 00
    NOP                                      ; 07C4 00
    NOP                                      ; 07C5 00
    NOP                                      ; 07C6 00
    NOP                                      ; 07C7 00
    NOP                                      ; 07C8 00
    NOP                                      ; 07C9 00
    NOP                                      ; 07CA 00
    NOP                                      ; 07CB 00
    NOP                                      ; 07CC 00
    NOP                                      ; 07CD 00
    NOP                                      ; 07CE 00
    NOP                                      ; 07CF 00
    NOP                                      ; 07D0 00
    NOP                                      ; 07D1 00
    NOP                                      ; 07D2 00
    NOP                                      ; 07D3 00
    NOP                                      ; 07D4 00
    NOP                                      ; 07D5 00
    NOP                                      ; 07D6 00
    NOP                                      ; 07D7 00
    NOP                                      ; 07D8 00
    NOP                                      ; 07D9 00
    NOP                                      ; 07DA 00
    NOP                                      ; 07DB 00
    NOP                                      ; 07DC 00
    NOP                                      ; 07DD 00
    NOP                                      ; 07DE 00
    NOP                                      ; 07DF 00
    NOP                                      ; 07E0 00
    NOP                                      ; 07E1 00
    NOP                                      ; 07E2 00
    NOP                                      ; 07E3 00
    NOP                                      ; 07E4 00
    NOP                                      ; 07E5 00
    NOP                                      ; 07E6 00
    NOP                                      ; 07E7 00
    NOP                                      ; 07E8 00
    NOP                                      ; 07E9 00
    NOP                                      ; 07EA 00
    NOP                                      ; 07EB 00
    NOP                                      ; 07EC 00
    NOP                                      ; 07ED 00
    NOP                                      ; 07EE 00
    NOP                                      ; 07EF 00
    NOP                                      ; 07F0 00
    NOP                                      ; 07F1 00
    NOP                                      ; 07F2 00
    NOP                                      ; 07F3 00
    NOP                                      ; 07F4 00
    NOP                                      ; 07F5 00
    NOP                                      ; 07F6 00
    NOP                                      ; 07F7 00
    NOP                                      ; 07F8 00
    NOP                                      ; 07F9 00
    NOP                                      ; 07FA 00
    NOP                                      ; 07FB 00
    NOP                                      ; 07FC 00
    NOP                                      ; 07FD 00
    NOP                                      ; 07FE 00
    NOP                                      ; 07FF 00
    NOP                                      ; 0800 00
    NOP                                      ; 0801 00
    NOP                                      ; 0802 00
    NOP                                      ; 0803 00
    NOP                                      ; 0804 00
    NOP                                      ; 0805 00
    NOP                                      ; 0806 00
    NOP                                      ; 0807 00
    NOP                                      ; 0808 00
    NOP                                      ; 0809 00
    NOP                                      ; 080A 00
    NOP                                      ; 080B 00
    NOP                                      ; 080C 00
    NOP                                      ; 080D 00
    NOP                                      ; 080E 00
    NOP                                      ; 080F 00
    NOP                                      ; 0810 00
    NOP                                      ; 0811 00
    NOP                                      ; 0812 00
    NOP                                      ; 0813 00
    NOP                                      ; 0814 00
    NOP                                      ; 0815 00
    NOP                                      ; 0816 00
    NOP                                      ; 0817 00
    NOP                                      ; 0818 00
    NOP                                      ; 0819 00
    NOP                                      ; 081A 00
    NOP                                      ; 081B 00
    NOP                                      ; 081C 00
    NOP                                      ; 081D 00
    NOP                                      ; 081E 00
    NOP                                      ; 081F 00
    NOP                                      ; 0820 00
    NOP                                      ; 0821 00
    NOP                                      ; 0822 00
    NOP                                      ; 0823 00
    NOP                                      ; 0824 00
    NOP                                      ; 0825 00
    NOP                                      ; 0826 00
    NOP                                      ; 0827 00
    NOP                                      ; 0828 00
    NOP                                      ; 0829 00
    NOP                                      ; 082A 00
    NOP                                      ; 082B 00
    NOP                                      ; 082C 00
    NOP                                      ; 082D 00
    NOP                                      ; 082E 00
    NOP                                      ; 082F 00
    NOP                                      ; 0830 00
    NOP                                      ; 0831 00
    NOP                                      ; 0832 00
    NOP                                      ; 0833 00
    NOP                                      ; 0834 00
    NOP                                      ; 0835 00
    NOP                                      ; 0836 00
    NOP                                      ; 0837 00
    NOP                                      ; 0838 00
    NOP                                      ; 0839 00
    NOP                                      ; 083A 00
    NOP                                      ; 083B 00
    NOP                                      ; 083C 00
    NOP                                      ; 083D 00
    NOP                                      ; 083E 00
    NOP                                      ; 083F 00
    NOP                                      ; 0840 00
    NOP                                      ; 0841 00
    NOP                                      ; 0842 00
    NOP                                      ; 0843 00
    NOP                                      ; 0844 00
    NOP                                      ; 0845 00
    NOP                                      ; 0846 00
    NOP                                      ; 0847 00
    NOP                                      ; 0848 00
    NOP                                      ; 0849 00
    NOP                                      ; 084A 00
    NOP                                      ; 084B 00
    NOP                                      ; 084C 00
    NOP                                      ; 084D 00
    NOP                                      ; 084E 00
    NOP                                      ; 084F 00
    NOP                                      ; 0850 00
    NOP                                      ; 0851 00
    NOP                                      ; 0852 00
    NOP                                      ; 0853 00
    NOP                                      ; 0854 00
    NOP                                      ; 0855 00
    NOP                                      ; 0856 00
    NOP                                      ; 0857 00
    NOP                                      ; 0858 00
    NOP                                      ; 0859 00
    NOP                                      ; 085A 00
    NOP                                      ; 085B 00
    NOP                                      ; 085C 00
    NOP                                      ; 085D 00
    NOP                                      ; 085E 00
    NOP                                      ; 085F 00
    NOP                                      ; 0860 00
    NOP                                      ; 0861 00
    NOP                                      ; 0862 00
    NOP                                      ; 0863 00
    NOP                                      ; 0864 00
    NOP                                      ; 0865 00
    NOP                                      ; 0866 00
    NOP                                      ; 0867 00
    NOP                                      ; 0868 00
    NOP                                      ; 0869 00
    NOP                                      ; 086A 00
    NOP                                      ; 086B 00
    NOP                                      ; 086C 00
    NOP                                      ; 086D 00
    NOP                                      ; 086E 00
    NOP                                      ; 086F 00
    NOP                                      ; 0870 00
    NOP                                      ; 0871 00
    NOP                                      ; 0872 00
    NOP                                      ; 0873 00
    NOP                                      ; 0874 00
    NOP                                      ; 0875 00
    NOP                                      ; 0876 00
    NOP                                      ; 0877 00
    NOP                                      ; 0878 00
    NOP                                      ; 0879 00
    NOP                                      ; 087A 00
    NOP                                      ; 087B 00
    NOP                                      ; 087C 00
    NOP                                      ; 087D 00
    NOP                                      ; 087E 00
    NOP                                      ; 087F 00
    NOP                                      ; 0880 00
    NOP                                      ; 0881 00
    NOP                                      ; 0882 00
    NOP                                      ; 0883 00
    NOP                                      ; 0884 00
    NOP                                      ; 0885 00
    NOP                                      ; 0886 00
    NOP                                      ; 0887 00
    NOP                                      ; 0888 00
    NOP                                      ; 0889 00
    NOP                                      ; 088A 00
    NOP                                      ; 088B 00
    NOP                                      ; 088C 00
    NOP                                      ; 088D 00
    NOP                                      ; 088E 00
    NOP                                      ; 088F 00
    NOP                                      ; 0890 00
    NOP                                      ; 0891 00
    NOP                                      ; 0892 00
    NOP                                      ; 0893 00
    NOP                                      ; 0894 00
    NOP                                      ; 0895 00
    NOP                                      ; 0896 00
    NOP                                      ; 0897 00
    NOP                                      ; 0898 00
    NOP                                      ; 0899 00
    NOP                                      ; 089A 00
    NOP                                      ; 089B 00
    NOP                                      ; 089C 00
    NOP                                      ; 089D 00
    NOP                                      ; 089E 00
    NOP                                      ; 089F 00
    NOP                                      ; 08A0 00
    NOP                                      ; 08A1 00
    NOP                                      ; 08A2 00
    NOP                                      ; 08A3 00
    NOP                                      ; 08A4 00
    NOP                                      ; 08A5 00
    NOP                                      ; 08A6 00
    NOP                                      ; 08A7 00
    NOP                                      ; 08A8 00
    NOP                                      ; 08A9 00
    NOP                                      ; 08AA 00
    NOP                                      ; 08AB 00
    NOP                                      ; 08AC 00
    NOP                                      ; 08AD 00
    NOP                                      ; 08AE 00
    NOP                                      ; 08AF 00
    PUSH BC                                  ; 08B0 C5
    XOR A                                    ; 08B1 AF
    INC A                                    ; 08B2 3C
    LD C,$79                                 ; 08B3 0E79
    RST $10                                  ; 08B5 D7
    EXX                                      ; 08B6 D9
    LD BC,$0037                              ; 08B7 013700
    ADD HL,BC                                ; 08BA 09
    LD A,(HL)                                ; 08BB 7E
    LD B,A                                   ; 08BC 47
    XOR A                                    ; 08BD AF
    LD (HL),A                                ; 08BE 77
    LD A,B                                   ; 08BF 78
    PUSH AF                                  ; 08C0 F5
    PUSH HL                                  ; 08C1 E5
    EXX                                      ; 08C2 D9
    XOR A                                    ; 08C3 AF
    LD BC,$007B                              ; 08C4 017B00
    RST $10                                  ; 08C7 D7
    POP HL                                   ; 08C8 E1
    POP AF                                   ; 08C9 F1
    LD (HL),A                                ; 08CA 77
    POP BC                                   ; 08CB C1
    JP $0FDD                                 ; 08CC C3DD0F
    DEFB $5E,$23,$56,$EB,$CD,$EA,$09,$C9,$FE,$13,$C8,$38,$06,$FE,$1B,$28 ; 08CF 5E2356EBCDEA09C9FE13C83806FE1B28
    DEFB $02,$B7,$C9,$47,$37,$C9             ; 08DF 02B7C94737C9
    XOR A                                    ; 08E5 AF
    ADC HL,DE                                ; 08E6 ED5A
    JR NC,$08EB                              ; 08E8 3001
    INC B                                    ; 08EA 04
    XOR A                                    ; 08EB AF
    LD E,L                                   ; 08EC 5D
    LD C,H                                   ; 08ED 4C
    LD HL,($FC70)                            ; 08EE 2A70FC
    SBC HL,BC                                ; 08F1 ED42
    JR C,$08FA                               ; 08F3 3805
    RET NZ                                   ; 08F5 C0
    LD A,($FC6F)                             ; 08F6 3A6FFC
    SUB E                                    ; 08F9 93
    LD A,$64                                 ; 08FA 3E64
    RET                                      ; 08FC C9
; API entries $3A
    LD C,A                                   ; 08FD 4F
    XOR A                                    ; 08FE AF
    OR B                                     ; 08FF B0
    LD A,C                                   ; 0900 79
    JP Z,$3DA3                               ; 0901 CAA33D
    LD A,B                                   ; 0904 78
    INC A                                    ; 0905 3C
    LD A,C                                   ; 0906 79
    JP Z,$3D9A                               ; 0907 CA9A3D
    LD A,$61                                 ; 090A 3E61
    SCF                                      ; 090C 37
    RET                                      ; 090D C9
; API entries $22
    OR A                                     ; 090E B7
    JR Z,$0920                               ; 090F 280F
    INC A                                    ; 0911 3C
    JR NZ,$090A                              ; 0912 20F6
    PUSH HL                                  ; 0914 E5
    CALL $2EA8                               ; 0915 CDA82E
    JR C,$091E                               ; 0918 3804
    LD A,$01                                 ; 091A 3E01
    JR $0927                                 ; 091C 1809
    POP HL                                   ; 091E E1
    RET                                      ; 091F C9
    PUSH HL                                  ; 0920 E5
    CALL $2E99                               ; 0921 CD992E
    JR C,$091E                               ; 0924 38F8
    XOR A                                    ; 0926 AF
    LD ($3E5C),A                             ; 0927 325C3E
    PUSH DE                                  ; 092A D5
    EX DE,HL                                 ; 092B EB
    LD C,B                                   ; 092C 48
    LD B,$00                                 ; 092D 0600
    ADD HL,BC                                ; 092F 09
    EX DE,HL                                 ; 0930 EB
    LD HL,($FC70)                            ; 0931 2A70FC
    SBC HL,DE                                ; 0934 ED52
    JR NC,$0944                              ; 0936 300C
    INC HL                                   ; 0938 23
    OR H                                     ; 0939 B4
    OR L                                     ; 093A B5
    JR NZ,$0943                              ; 093B 2006
    LD A,($FC6F)                             ; 093D 3A6FFC
    OR A                                     ; 0940 B7
    JR NZ,$0944                              ; 0941 2001
    SCF                                      ; 0943 37
    POP DE                                   ; 0944 D1
    POP HL                                   ; 0945 E1
    LD A,$65                                 ; 0946 3E65
    LD B,C                                   ; 0948 41
    RET C                                    ; 0949 D8
    JP $3E60                                 ; 094A C3603E
    DEFB $AF,$D8,$21,$4E,$09,$E5,$CD,$E4,$09,$D8,$3E,$08,$DD,$86,$02,$3D ; 094D AFD8214E09E5CDE409D83E08DD86023D
    DEFB $3D,$06,$00,$4F,$DD,$E5,$E1,$09,$DD,$CB,$F5,$4E,$28,$06,$DD,$6E ; 095D 3D06004FDDE5E109DDCBF54E2806DD6E
    DEFB $0A,$DD,$66,$0B,$0E,$67,$D7,$DD,$46,$F6,$CD,$F6,$09,$DD,$CB,$F5 ; 096D 0ADD660B0E67D7DD46F6CDF609DDCBF5
    DEFB $7E,$CC,$DC,$09,$0E,$07,$D7,$F5,$DD,$CB,$F5,$7E,$C4,$DC,$09,$E1 ; 097D 7ECCDC090E07D7F5DDCBF57EC4DC09E1
    DEFB $D8,$DD,$46,$04,$CD,$F6,$09,$7C,$DD,$6E,$FC,$DD,$66,$FD,$47,$7D ; 098D D8DD4604CDF6097CDD6EFCDD66FD477D
    DEFB $B4,$78,$28,$29,$FE,$0D,$28,$25,$0E,$FF,$BE,$28,$0A,$79,$BE,$78 ; 099D B4782829FE0D28250EFFBE280A79BE78
    DEFB $28,$1B,$23,$23,$23,$18,$F3,$23,$5E,$23,$56,$AF,$BA,$28,$09,$EB ; 09AD 281B23232318F3235E2356AFBA2809EB
    DEFB $CD,$ED,$09,$D8,$28,$D2,$18,$0E,$DD,$73,$F7,$3E,$0D,$21,$76,$0A ; 09BD CDED09D828D2180EDD73F73E0D21760A
    DEFB $0E,$7E,$D7,$D8,$28,$A1,$FE,$FF,$28,$02,$AF,$C9,$E1,$A7,$C9,$DD ; 09CD 0E7ED7D828A1FEFF2802AFC9E1A7C9DD
    DEFB $6E,$FA,$DD,$66,$FB,$18,$06,$DD,$6E,$F8,$DD,$66,$F9,$7D,$B4,$C8 ; 09DD 6EFADD66FB1806DD6EF8DD66F97DB4C8
    DEFB $DD,$E5,$CD,$F5,$09,$DD,$E1,$C9,$E9,$0E,$64,$DD,$CB,$F5,$46,$20 ; 09ED DDE5CDF509DDE1C9E90E64DDCBF54620
    DEFB $01,$0D,$DD,$7E,$F7,$D7,$C9,$16,$01,$18,$20,$DD,$56,$F7,$CD,$15 ; 09FD 010DDD7EF7D7C916011820DD56F7CD15
    DEFB $0A,$CD,$3C,$0A,$28,$F8,$18,$18,$15,$C0,$DD,$56,$02,$15,$15,$C9 ; 0A0D 0ACD3C0A28F8181815C0DD56021515C9
    DEFB $CD,$17,$0A,$18,$EC,$DD,$56,$F7,$CD,$32,$0A,$CD,$3C,$0A,$28,$F8 ; 0A1D CD170A18ECDD56F7CD320ACD3C0A28F8
    DEFB $DD,$72,$F7,$AF,$C9,$14,$7A,$3C,$DD,$BE,$02,$D8,$16,$01,$C9,$3E ; 0A2D DD72F7AFC9147A3CDDBE02D81601C93E
    DEFB $07,$82,$4F,$DD,$E5,$E1,$DD,$CB,$F5,$4E,$28,$07,$DD,$6E,$08,$DD ; 0A3D 07824FDDE5E1DDCBF54E2807DD6E08DD
    DEFB $66,$09,$4A,$06,$00,$09,$CB,$46,$C9,$DD,$46,$F4,$CD,$F6,$09,$DD ; 0A4D 66094A060009CB46C9DD46F4CDF609DD
    DEFB $6E,$FE,$DD,$66,$FF,$7D,$B4,$C8,$DD,$5E,$F7,$1D,$16,$00,$CB,$23 ; 0A5D 6EFEDD66FF7DB4C8DD5EF71D1600CB23
    DEFB $19,$5E,$23,$56,$7B,$B2,$C8,$EB,$E9,$1B,$33,$0C,$51,$04,$0A,$41 ; 0A6D 195E23567BB2C8EBE91B330C51040A41
    DEFB $1D,$0A,$15,$04,$0A,$18,$1D,$0A,$0D,$56,$0A,$10,$33,$0C,$0B,$08 ; 0A7D 1D0A15040A181D0A0D560A10330C0B08
    DEFB $0A,$0A,$22,$0A,$FF,$30,$0A,$61,$22,$0A,$71,$08,$0A,$0E,$13,$D4 ; 0A8D 0A0A220AFF300A61220A71080A0E13D4
    DEFB $10,$00,$C6,$41,$32,$AD,$F3,$0E,$72,$D7,$D9,$01,$12,$00,$09,$CB ; 0A9D 1000C64132ADF30E72D7D901120009CB
    DEFB $8E,$D9,$0E,$6B,$D7,$E5,$21,$AD,$F3,$7E,$2B,$77,$11,$01,$00,$01 ; 0AAD 8ED90E6BD7E521ADF37E2B7711010001
    DEFB $6E,$01,$78,$D7,$E1,$C0,$B7,$28,$E9,$3A,$AC,$F3,$0E,$4A,$D7,$20 ; 0ABD 6E0178D7E1C0B728E93AACF30E4AD720
    DEFB $E1,$C9,$31,$B0,$FF,$21,$97,$F3,$CB,$C6,$CD,$DF,$0A,$DA,$3E,$0F ; 0ACD E1C931B0FF2197F3CBC6CDDF0ADA3E0F
    DEFB $18,$F0,$F5,$CD,$55,$13,$F1,$21,$62,$0B,$DD,$21,$2F,$F4,$0E,$7E ; 0ADD 18F0F5CD5513F121620BDD212FF40E7E
    DEFB $D7,$D8,$C8,$F5,$21,$EE,$0C,$CD,$CE,$21,$F1,$CD,$B1,$14,$D8,$C8 ; 0AED D7D8C8F521EE0CCDCE21F1CDB114D8C8
    DEFB $DD,$21,$2F,$F4,$18,$23,$CD,$A7,$15,$23,$70,$3D,$28,$11,$3D,$28 ; 0AFD DD212FF41823CDA71523703D28113D28
    DEFB $11,$3D,$28,$15,$3D,$CA,$BD,$13,$3D,$CA,$D4,$13,$CD,$36,$0C,$CD ; 0B0D 113D28153DCABD133DCAD413CD360CCD
    DEFB $67,$0D                             ; 0B1D 670D
    CALL $12F5                               ; 0B1F CDF512
    CALL $13BD                               ; 0B22 CDBD13
    RET C                                    ; 0B25 D8
    CALL $131E                               ; 0B26 CD1E13
    LD A,($F403)                             ; 0B29 3A03F4
    BIT 7,A                                  ; 0B2C CB7F
    JR NZ,$0B3A                              ; 0B2E 200A
    LD IX,$F42F                              ; 0B30 DD212FF4
    LD A,$12                                 ; 0B34 3E12
    LD C,$6A                                 ; 0B36 0E6A
    RST $10                                  ; 0B38 D7
    RET C                                    ; 0B39 D8
    LD A,$11                                 ; 0B3A 3E11
    LD C,$6A                                 ; 0B3C 0E6A
    RST $10                                  ; 0B3E D7
    RET C                                    ; 0B3F D8
    LD HL,$F403                              ; 0B40 2103F4
    BIT 7,(HL)                               ; 0B43 CB7E
    JR NZ,$0B5E                              ; 0B45 2017
    PUSH AF                                  ; 0B47 F5
    LD A,$14                                 ; 0B48 3E14
    LD C,$6A                                 ; 0B4A 0E6A
    RST $10                                  ; 0B4C D7
    CALL $116F                               ; 0B4D CD6F11
    POP DE                                   ; 0B50 D1
    RET C                                    ; 0B51 D8
    PUSH DE                                  ; 0B52 D5
    LD DE,$F443                              ; 0B53 1143F4
    INC BC                                   ; 0B56 03
    LDIR                                     ; 0B57 EDB0
    CALL $126E                               ; 0B59 CD6E12
    POP AF                                   ; 0B5C F1
    RET                                      ; 0B5D C9
    CP A                                     ; 0B5E BF
    RET                                      ; 0B5F C9
    DEFB $B7,$C9                             ; 0B60 B7C9
    INC SP                                   ; 0B62 33
    INC D                                    ; 0B63 14
    INC C                                    ; 0B64 0C
    DEC C                                    ; 0B65 0D
    ADD A,$0B                                ; 0B66 C60B
    LD L,B                                   ; 0B68 68
    ADD HL,DE                                ; 0B69 19
    INC C                                    ; 0B6A 0C
    LD C,$43                                 ; 0B6B 0E43
    INC C                                    ; 0B6D 0C
    EX AF,AF'                                ; 0B6E 08
    ADD A,E                                  ; 0B6F 83
    INC C                                    ; 0B70 0C
    ADD HL,BC                                ; 0B71 09
    ADD A,(HL)                               ; 0B72 86
    INC C                                    ; 0B73 0C
    LD C,A                                   ; 0B74 4F
    ADC A,(HL)                               ; 0B75 8E
    INC C                                    ; 0B76 0C
    LD D,B                                   ; 0B77 50
    SUB D                                    ; 0B78 92
    INC C                                    ; 0B79 0C
    RET P                                    ; 0B7A F0
    SBC A,D                                  ; 0B7B 9A
    INC C                                    ; 0B7C 0C
    POP AF                                   ; 0B7D F1
    AND D                                    ; 0B7E A2
    INC C                                    ; 0B7F 0C
    JP P,$0CC8                               ; 0B80 F2C80C
    DI                                       ; 0B83 F3
    CALL Z,$F40C                             ; 0B84 CC0CF4
    CP H                                     ; 0B87 BC
    INC C                                    ; 0B88 0C
    PUSH AF                                  ; 0B89 F5
    RET NZ                                   ; 0B8A C0
    INC C                                    ; 0B8B 0C
    OR $B0                                   ; 0B8C F6B0
    INC C                                    ; 0B8E 0C
    RST $30                                  ; 0B8F F7
    OR H                                     ; 0B90 B4
    INC C                                    ; 0B91 0C
    RET M                                    ; 0B92 F8
    SBC A,(HL)                               ; 0B93 9E
    INC C                                    ; 0B94 0C
    RLA                                      ; 0B95 17
    SUB (HL)                                 ; 0B96 96
    INC C                                    ; 0B97 0C
    SCF                                      ; 0B98 37
    RLCA                                     ; 0B99 07
    INC C                                    ; 0B9A 0C
    ADD HL,SP                                ; 0B9B 39
    LD (BC),A                                ; 0B9C 02
    INC C                                    ; 0B9D 0C
    LD B,$B4                                 ; 0B9E 06B4
    DEC C                                    ; 0BA0 0D
    RLCA                                     ; 0BA1 07
    XOR (HL)                                 ; 0BA2 AE
    DEC C                                    ; 0BA3 0D
    LD DE,$0DB4                              ; 0BA4 11B40D
    LD (DE),A                                ; 0BA7 12
    XOR (HL)                                 ; 0BA8 AE
    DEC C                                    ; 0BA9 0D
    NOP                                      ; 0BAA 00
    DEFB $FD,$0A,$FF,$60,$0B,$6F,$83,$0C,$70,$86,$0C,$00,$00,$00,$00,$00 ; 0BAB FD0AFF600B6F830C70860C0000000000
    DEFB $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$3A,$4E,$F4,$E6,$20 ; 0BBB 00000000000000000000003A4EF4E620
    DEFB $28,$5C,$3A,$0D,$F4,$B7,$28,$14,$0E,$33,$D7,$D9,$7A,$FE,$08,$30 ; 0BCB 285C3A0DF4B728140E33D7D97AFE0830
    DEFB $57,$21,$43,$F4,$0E,$25,$D7,$D8,$AF,$3E,$F1,$C9,$0E,$33,$D7,$D9 ; 0BDB 572143F40E25D7D8AF3EF1C90E33D7D9
    DEFB $59,$50,$0E,$21,$D7,$D8,$AF,$3E,$F0,$C9,$40,$67,$6D,$65,$6E,$0D ; 0BEB 59500E21D7D8AF3EF0C940676D656E0D
    DEFB $40,$6D,$6B,$64,$69,$72,$0D,$21,$F5,$0B,$18,$03,$21,$FB,$0B,$0E ; 0BFB 406D6B6469720D21F50B180321FB0B0E
    DEFB $48,$D7,$D0,$FE,$25,$37,$C0,$AF,$C9,$21,$97,$21,$18,$03,$21,$8B ; 0C0B 48D7D0FE2537C0AFC92197211803218B
    DEFB $21,$CD,$C9,$21,$EB,$D5,$3E,$33,$CD,$55,$13,$D1,$3E,$FF,$21,$43 ; 0C1B 21CDC921EBD53E33CD5513D13EFF2143
    DEFB $F4,$06,$02,$0E,$44,$D7,$D8,$C8,$F6,$FF,$C9,$0E,$10,$D7,$D9,$11 ; 0C2B F406020E44D7D8C8F6FFC90E10D7D911
    DEFB $FA,$FF,$19,$7E,$0E,$00,$D7,$C9,$21,$9C,$F3,$3A,$9B,$F3,$B7,$20 ; 0C3B FAFF197E0E00D7C9219CF33A9BF3B720
    DEFB $01,$23,$7E,$0E,$16,$D7,$D8,$D9,$E5,$23,$23,$23,$7E,$E3,$11,$FF ; 0C4B 01237E0E16D7D8D9E52323237EE311FF
    DEFB $F3,$EB,$0E,$15,$ED,$B0,$E3,$77,$E1,$0E,$23,$09,$EB,$09,$EB,$0E ; 0C5B F3EB0E15EDB0E377E10E2309EB09EB0E
    DEFB $26,$ED,$B0,$21,$5D,$F4,$5D,$54,$14,$3A,$9B,$F3,$EE,$01,$20,$01 ; 0C6B 26EDB0215DF45D54143A9BF3EE012001
    DEFB $EB,$04,$ED,$B0,$F6,$02,$18,$27,$AF,$18,$02,$3E,$01,$32,$98,$F3 ; 0C7B EB04EDB0F6021827AF18023E013298F3
    DEFB $C3,$5A,$14,$3E,$1A,$18,$18,$3E,$1B,$18,$14,$0E,$1A,$18,$0A,$0E ; 0C8B C35A143E1A18183E1B18140E1A180A0E
    DEFB $0E,$18,$06,$0E,$06,$18,$02,$0E,$0A,$3A,$9B,$F3,$E6,$01,$B1,$32 ; 0C9B 0E18060E0618020E0A3A9BF3E601B132
    DEFB $98,$F3,$C3,$D4,$13,$3E,$0E,$18,$02,$3E,$0A,$32,$98,$F3,$C3,$19 ; 0CAB 98F3C3D4133E0E18023E0A3298F3C319
    DEFB $0B,$3E,$0E,$18,$02,$3E,$0A,$32,$98,$F3,$C3,$1C,$0B ; 0CBB 0B3E0E18023E0A3298F3C31C0B
    LD A,$0E                                 ; 0CC8 3E0E
    JR $0CCE                                 ; 0CCA 1802
    DEFB $3E,$0A                             ; 0CCC 3E0A
    LD ($F398),A                             ; 0CCE 3298F3
    JP $0B1F                                 ; 0CD1 C31F0B
    LD C,$33                                 ; 0CD4 0E33
    RST $10                                  ; 0CD6 D7
    EXX                                      ; 0CD7 D9
    INC D                                    ; 0CD8 14
    DEC D                                    ; 0CD9 15
    RET                                      ; 0CDA C9
    CALL $0CD4                               ; 0CDB CDD40C
    LD A,D                                   ; 0CDE 7A
    EXX                                      ; 0CDF D9
    LD HL,$F44F                              ; 0CE0 214FF4
    LD B,$00                                 ; 0CE3 0600
    RLCA                                     ; 0CE5 07
    LD C,A                                   ; 0CE6 4F
    ADD HL,BC                                ; 0CE7 09
    RET                                      ; 0CE8 C9
    CALL $12E0                               ; 0CE9 CDE012
    XOR A                                    ; 0CEC AF
    RET                                      ; 0CED C9
    DEFB $65,$78,$74,$6B,$65,$79,$2E,$74,$78,$74,$0D ; 0CEE 6578746B65792E7478740D
    LD A,$02                                 ; 0CF9 3E02
    LD C,$61                                 ; 0CFB 0E61
    RST $10                                  ; 0CFD D7
    RET                                      ; 0CFE C9
    LD IX,$F65D                              ; 0CFF DD215DF6
    CALL $12E0                               ; 0D03 CDE012
    CALL $0FB8                               ; 0D06 CDB80F
    LD C,$6B                                 ; 0D09 0E6B
    LD HL,$0000                              ; 0D0B 210000
    RST $10                                  ; 0D0E D7
    LD C,$0B                                 ; 0D0F 0E0B
    OR C                                     ; 0D11 B1
    RST $10                                  ; 0D12 D7
    LD A,$20                                 ; 0D13 3E20
    LD C,$0A                                 ; 0D15 0E0A
    RST $10                                  ; 0D17 D7
    CALL $0CD4                               ; 0D18 CDD40C
    ADD A,$41                                ; 0D1B C641
    LD C,$0A                                 ; 0D1D 0E0A
    RST $10                                  ; 0D1F D7
    LD A,$3A                                 ; 0D20 3E3A
    RST $10                                  ; 0D22 D7
    LD A,$08                                 ; 0D23 3E08
    CP D                                     ; 0D25 BA
    JR NC,$0D29                              ; 0D26 3001
    LD D,A                                   ; 0D28 57
    LD A,D                                   ; 0D29 7A
    OR A                                     ; 0D2A B7
    PUSH AF                                  ; 0D2B F5
    JR Z,$0D5A                               ; 0D2C 282C
    LD B,D                                   ; 0D2E 42
    LD A,$2E                                 ; 0D2F 3E2E
    LD C,$0A                                 ; 0D31 0E0A
    RST $10                                  ; 0D33 D7
    DJNZ $0D2F                               ; 0D34 10F9
    LD A,$5C                                 ; 0D36 3E5C
    RST $10                                  ; 0D38 D7
    LD C,$35                                 ; 0D39 0E35
    RST $10                                  ; 0D3B D7
    EXX                                      ; 0D3C D9
    LD BC,$0020                              ; 0D3D 012000
    ADD HL,BC                                ; 0D40 09
    LD B,$08                                 ; 0D41 0608
    LD C,$6D                                 ; 0D43 0E6D
    RST $10                                  ; 0D45 D7
    POP AF                                   ; 0D46 F1
    JR NZ,$0D4B                              ; 0D47 2002
    LD A,$02                                 ; 0D49 3E02
    CPL                                      ; 0D4B 2F
    ADD A,$09                                ; 0D4C C609
    JR Z,$0D58                               ; 0D4E 2808
    LD B,A                                   ; 0D50 47
    LD A,$20                                 ; 0D51 3E20
    LD C,$0A                                 ; 0D53 0E0A
    RST $10                                  ; 0D55 D7
    DJNZ $0D51                               ; 0D56 10F9
    JR $0DA4                                 ; 0D58 184A
    LD DE,$0000                              ; 0D5A 110000
    LD C,$06                                 ; 0D5D 0E06
    RST $10                                  ; 0D5F D7
    EXX                                      ; 0D60 D9
    INC HL                                   ; 0D61 23
    INC HL                                   ; 0D62 23
    LD B,$0B                                 ; 0D63 060B
    JR $0D43                                 ; 0D65 18DC
    DEFB $0E,$72,$D7,$D9,$ED,$5B,$9E,$F3,$73,$23,$72,$2B,$2B,$11,$EB,$10 ; 0D67 0E72D7D9ED5B9EF37323722B2B11EB10
    DEFB $72,$2B,$73,$ED,$53,$99,$F3,$AF,$0E,$73,$D7,$0E,$10,$D7,$D9,$11 ; 0D77 722B73ED5399F3AF0E73D70E10D7D911
    DEFB $26,$00,$19,$11,$B0,$08,$73,$23,$72,$23,$11,$88,$10,$73,$23,$72 ; 0D87 26001911B00873237223118810732372
    DEFB $0E,$13,$D7,$0C,$D7,$D8,$D9,$11,$09,$00,$19,$CB,$FE ; 0D97 0E13D70CD7D8D911090019CBFE
    LD IX,$F42F                              ; 0DA4 DD212FF4
    XOR A                                    ; 0DA8 AF
    LD C,$0B                                 ; 0DA9 0E0B
    RST $10                                  ; 0DAB D7
    XOR A                                    ; 0DAC AF
    RET                                      ; 0DAD C9
    DEFB $AF,$01,$08,$0A,$18,$05,$3E,$01,$01,$30,$32,$08,$3A,$9B,$F3,$F5 ; 0DAE AF01080A18053E01013032083A9BF3F5
    DEFB $08,$C5,$CD,$77,$14,$C1,$DD,$21,$71,$F6,$DD,$71,$00,$DD,$70,$06 ; 0DBE 08C5CD7714C1DD2171F6DD7100DD7006
    DEFB $DD,$36,$F7,$01,$DD,$36,$02,$02,$21,$7D,$F6,$3A,$FF,$F3,$5F,$06 ; 0DCE DD36F701DD360202217DF63AFFF35F06
    DEFB $08,$3E,$08,$90,$57,$0E,$16,$D7,$38,$51,$BB,$30,$03,$DD,$34,$F7 ; 0DDE 083E0890570E16D73851BB3003DD34F7
    DEFB $D9,$7E,$D9,$D7,$D8,$7A,$C6,$41,$77,$E5,$D9,$D1,$13,$13,$13,$0E ; 0DEE D97ED9D7D87AC64177E5D9D11313130E
    DEFB $0A,$09,$0E,$08,$ED,$B0,$D5,$D9,$E1,$DD,$34,$02,$10,$D3,$3E,$02 ; 0DFE 0A090E08EDB0D5D9E1DD340210D33E02
    DEFB $0E,$61,$D7,$ED,$73,$8C,$0E,$0E,$91,$D7,$C1,$D8,$78,$CD,$C6,$0E ; 0E0E 0E61D7ED738C0E0E91D7C1D878CDC60E
    DEFB $47,$3A,$9B,$F3,$4F,$C5,$B8,$C4,$E3,$0E,$D4,$A2,$0C,$C1,$D8,$78 ; 0E1E 473A9BF34FC5B8C4E30ED4A20CC1D878
    DEFB $B9,$C8,$CD,$77,$14,$D4,$E3,$0E,$D8,$AF,$C9,$FE,$7D,$28,$CD,$37 ; 0E2E B9C8CD7714D4E30ED8AFC9FE7D28CD37
    DEFB $C9,$01,$01,$01,$01,$01,$01,$01,$01,$7C,$0E,$7C,$0E,$7C,$0E,$7C ; 0E3E C901010101010101017C0E7C0E7C0E7C
    DEFB $0E,$7C,$0E,$7C,$0E,$7C,$0E,$7C,$0E,$20,$A6,$0E,$62,$A9,$0E,$63 ; 0E4E 0E7C0E7C0E7C0E7C0E20A60E62A90E63
    DEFB $A9,$0E,$64,$A9,$0E,$65,$A9,$0E,$66,$A9,$0E,$67,$A9,$0E,$68,$A9 ; 0E5E A90E64A90E65A90E66A90E67A90E68A9
    DEFB $0E,$73,$A9,$0E,$74,$A9,$0E,$71,$A9,$0E,$61,$A9,$0E,$FF,$DD,$4E ; 0E6E 0E73A90E74A90E71A90E61A90EFFDD4E
    DEFB $F7,$06,$0B,$AF,$81,$10,$FD,$4F,$21,$72,$F6,$09,$7E,$31,$00,$00 ; 0E7E F7060BAF8110FD4F2172F6097E310000
    DEFB $C1,$0E,$4A,$D7,$20,$30,$47,$0E,$1C,$D7,$D4,$40,$14,$D8,$3A,$9B ; 0E8E C10E4AD72030470E1CD7D44014D83A9B
    DEFB $F3,$CD,$C6,$0E,$3E,$F1,$BF,$C9,$F6,$FF,$C9,$78,$CB,$AF,$0E,$4A ; 0E9E F3CDC60E3EF1BFC9F6FFC978CBAF0E4A
    DEFB $D7,$20,$13,$C6,$41,$DD,$46,$02,$05,$05,$21,$7D,$F6,$BE,$28,$CD ; 0EAE D72013C641DD46020505217DF6BE28CD
    DEFB $11,$0B,$00,$19,$10,$F7,$AF,$C9,$21,$98,$F3,$A7,$CB,$6E,$C8,$D1 ; 0EBE 110B001910F7AFC92198F3A7CB6EC8D1
    DEFB $CB,$AE,$E5,$CD,$77,$14,$E1,$D8,$3E,$0E,$77,$C3,$1C,$0B,$0E,$61 ; 0ECE CBAEE5CD7714E1D83E0E77C31C0B0E61
    DEFB $D7,$0E,$66,$D7,$C9                 ; 0EDE D70E66D7C9
    LD A,($F3FF)                             ; 0EE3 3AFFF3
    CP $FF                                   ; 0EE6 FEFF
    JR NZ,$0EFB                              ; 0EE8 2011
    LD C,$10                                 ; 0EEA 0E10
    RST $10                                  ; 0EEC D7
    LD ($F3FF),A                             ; 0EED 32FFF3
    LD B,A                                   ; 0EF0 47
    LD C,$1C                                 ; 0EF1 0E1C
    RST $10                                  ; 0EF3 D7
    RET C                                    ; 0EF4 D8
    LD C,$20                                 ; 0EF5 0E20
    RST $10                                  ; 0EF7 D7
    RET C                                    ; 0EF8 D8
    JR $0F09                                 ; 0EF9 180E
    LD B,A                                   ; 0EFB 47
    LD C,$1C                                 ; 0EFC 0E1C
    RST $10                                  ; 0EFE D7
    RET C                                    ; 0EFF D8
    LD DE,($F400)                            ; 0F00 ED5B00F4
    LD C,$21                                 ; 0F04 0E21
    RST $10                                  ; 0F06 D7
    JR C,$0F1B                               ; 0F07 3812
    LD HL,$F403                              ; 0F09 2103F4
    XOR A                                    ; 0F0C AF
    BIT 2,(HL)                               ; 0F0D CB56
    SET 2,(HL)                               ; 0F0F CBD6
    RET Z                                    ; 0F11 C8
    LD A,($F402)                             ; 0F12 3A02F4
    LD C,$47                                 ; 0F15 0E47
    RST $10                                  ; 0F17 D7
    RET C                                    ; 0F18 D8
    XOR A                                    ; 0F19 AF
    RET                                      ; 0F1A C9
    CP $56                                   ; 0F1B FE56
    JR Z,$0F23                               ; 0F1D 2804
    CP $57                                   ; 0F1F FE57
    SCF                                      ; 0F21 37
    RET NZ                                   ; 0F22 C0
    CALL $0EF5                               ; 0F23 CDF50E
    RET C                                    ; 0F26 D8
    XOR A                                    ; 0F27 AF
    LD A,$F0                                 ; 0F28 3EF0
    RET                                      ; 0F2A C9
    DEFB $0E,$10,$D7,$D9,$2B,$46,$0E,$1C,$D7,$38,$18,$0E,$20,$D7,$38,$13 ; 0F2B 0E10D7D92B460E1CD738180E20D73813
    DEFB $7B,$18,$10,$31,$B0,$FF,$21,$DA,$0A,$E5,$5F,$FE,$57,$28,$E1,$FE ; 0F3B 7B181031B0FF21DA0AE55FFE5728E1FE
    DEFB $56,$28,$E8,$FE,$06,$CA,$63,$10,$47,$DD,$21,$FD,$F6,$CD,$E0,$12 ; 0F4B 5628E8FE06CA631047DD21FDF6CDE012
    DEFB $AF,$0E,$61,$D7,$78,$FE,$51,$20,$11,$0E,$35,$D7,$D9,$11,$FC,$FF ; 0F5B AF0E61D778FE5120110E35D7D911FCFF
    DEFB $19,$5E,$23,$56,$EB,$CD,$C2,$0F,$18,$0F,$AF,$57,$3E,$03,$58,$21 ; 0F6B 195E2356EBCDC20F180FAF573E035821
    DEFB $12,$F7,$01,$7C,$0A,$D7,$0E,$66,$D7,$0E,$11,$D7,$D9,$36,$00,$0E ; 0F7B 12F7017C0AD70E66D70E11D7D936000E
    DEFB $08,$D7,$0D,$D7,$32,$96,$F3,$DD,$21,$2F,$F4,$CD,$36,$0C,$3A,$96 ; 0F8B 08D70DD73296F3DD212FF4CD360C3A96
    DEFB $F3,$FE,$11,$01,$B4,$0D,$28,$07,$FE,$12,$01,$AE,$0D,$20,$07,$21 ; 0F9B F3FE1101B40D2807FE1201AE0D200721
    DEFB $98,$F3,$CB,$EE,$C5,$C9,$AF,$3E,$F7,$C9,$C3,$E0,$12 ; 0FAB 98F3CBEEC5C9AF3EF7C9C3E012
    LD A,$01                                 ; 0FB8 3E01
    JP $0CFB                                 ; 0FBA C3FB0C
    DEFB $CD,$53,$11,$D9,$C9,$11,$AC,$F3,$D5,$E5,$21,$C0,$10,$01,$03,$00 ; 0FBD CD5311D9C911ACF3D5E521C010010300
    DEFB $ED,$B0,$E1,$0E,$4F,$D7,$E1,$1E,$03,$3E,$C1,$01,$68,$01,$D7,$C9 ; 0FCD EDB0E10E4FD7E11E033EC1016801D7C9
    PUSH DE                                  ; 0FDD D5
    LD IX,$F716                              ; 0FDE DD2116F7
    CALL $12E0                               ; 0FE2 CDE012
    CALL $0CF9                               ; 0FE5 CDF90C
    POP DE                                   ; 0FE8 D1
    LD A,B                                   ; 0FE9 78
    DEC A                                    ; 0FEA 3D
    LD HL,$10CA                              ; 0FEB 21CA10
    JR Z,$1046                               ; 0FEE 2856
    DEC A                                    ; 0FF0 3D
    LD HL,$10BF                              ; 0FF1 21BF10
    JR Z,$1046                               ; 0FF4 2850
    DEC A                                    ; 0FF6 3D
    LD HL,$10D5                              ; 0FF7 21D510
    JR Z,$1046                               ; 0FFA 284A
    LD HL,$10E0                              ; 0FFC 21E010
    LD BC,$0165                              ; 0FFF 016501
    LD A,B                                   ; 1002 78
    RST $10                                  ; 1003 D7
    PUSH DE                                  ; 1004 D5
    LD E,D                                   ; 1005 5A
    LD A,$03                                 ; 1006 3E03
    LD D,$02                                 ; 1008 1602
    LD HL,$F73F                              ; 100A 213FF7
    LD BC,$F745                              ; 100D 0145F7
    CALL $1050                               ; 1010 CD5010
    POP DE                                   ; 1013 D1
    LD A,$02                                 ; 1014 3E02
    LD D,$03                                 ; 1016 1603
    LD HL,$F749                              ; 1018 2149F7
    LD BC,$F750                              ; 101B 0150F7
    CALL $1050                               ; 101E CD5010
    LD IX,$F754                              ; 1021 DD2154F7
    CALL $12E0                               ; 1025 CDE012
    CALL $0CF9                               ; 1028 CDF90C
    LD C,$66                                 ; 102B 0E66
    RST $10                                  ; 102D D7
    LD C,$11                                 ; 102E 0E11
    RST $10                                  ; 1030 D7
    EXX                                      ; 1031 D9
    LD (HL),$00                              ; 1032 3600
    LD C,$08                                 ; 1034 0E08
    RST $10                                  ; 1036 D7
    DEC C                                    ; 1037 0D
    RST $10                                  ; 1038 D7
    RES 5,A                                  ; 1039 CBAF
    CP $49                                   ; 103B FE49
    RET Z                                    ; 103D C8
    CP $52                                   ; 103E FE52
    RET Z                                    ; 1040 C8
    CP $41                                   ; 1041 FE41
    RET Z                                    ; 1043 C8
    JR $1034                                 ; 1044 18EE
    LD DE,$F71E                              ; 1046 111EF7
    LD BC,$000B                              ; 1049 010B00
    LDIR                                     ; 104C EDB0
    JR $102B                                 ; 104E 18DB
    PUSH DE                                  ; 1050 D5
    PUSH HL                                  ; 1051 E5
    LD L,C                                   ; 1052 69
    LD H,B                                   ; 1053 60
    AND A                                    ; 1054 A7
    LD D,$00                                 ; 1055 1600
    LD BC,$0A7C                              ; 1057 017C0A
    RST $10                                  ; 105A D7
    POP HL                                   ; 105B E1
    POP DE                                   ; 105C D1
    LD A,D                                   ; 105D 7A
    LD BC,$0165                              ; 105E 016501
    RST $10                                  ; 1061 D7
    RET                                      ; 1062 C9
    DEFB $DD,$21,$72,$F7,$CD,$E0,$12,$CD,$F9,$0C,$0E,$66,$D7,$21,$09,$02 ; 1063 DD2172F7CDE012CDF90C0E66D7210902
    DEFB $CD,$9A,$0A,$30,$03,$3A,$FF,$F3,$47,$0E,$1C,$D7,$D8,$CD,$40,$14 ; 1073 CD9A0A30033AFFF3470E1CD7D8CD4014
    DEFB $D8,$AF,$3E,$F7,$C9,$C6,$41,$32,$F8,$F6,$DD,$21,$DD,$F6,$3E,$01 ; 1083 D8AF3EF7C9C64132F8F6DD21DDF63E01
    DEFB $0E,$61,$D7,$79,$0E,$0B,$D7,$21,$06,$00,$0E,$6B,$D7,$21,$E5,$F6 ; 1093 0E61D7790E0BD72106000E6BD721E5F6
    DEFB $0C,$D7,$0E,$08,$D7,$0D,$D7,$D6,$0D,$20,$F7,$3C,$0E,$61,$D7,$3A ; 10A3 0CD70E08D70DD7D60D20F73C0E61D73A
    DEFB $9E,$F3,$47,$AF,$0E,$63,$D7,$AF,$0E,$0B,$D7,$C9,$20,$4E,$6F,$20 ; 10B3 9EF347AF0E63D7AF0E0BD7C9204E6F20
    DEFB $44,$69,$73,$6B,$20,$21,$20,$20,$52,$65,$61,$64,$20,$4F,$6E,$6C ; 10C3 4469736B2021202052656164204F6E6C
    DEFB $79,$21,$20,$2E,$2E,$42,$52,$45,$41,$4B,$2E,$2E,$20,$44,$69,$73 ; 10D3 7921202E2E425245414B2E2E20446973
    DEFB $6B,$20,$45,$72,$72,$6F,$72,$21,$0D,$11,$1C,$11,$9D,$11,$BD,$0F ; 10E3 6B204572726F72210D111C119D11BD0F
    DEFB $3D,$11,$45,$11,$4C,$11,$32,$11,$36,$11,$42,$12,$67,$11,$04,$12 ; 10F3 3D1145114C1132113611421267110412
    DEFB $CD,$53,$11,$E5,$21,$92,$F3,$A6,$E1,$C9,$D5,$3A,$04,$F4,$BB,$30 ; 1103 CD5311E52192F3A6E1C9D53A04F4BB30
    DEFB $18,$1D,$CD,$03,$11,$28,$F4,$18,$0D,$D5,$1C,$3A,$06,$F4,$BB,$38 ; 1113 181DCD031128F4180DD51C3A06F4BB38
    DEFB $08,$CD,$03,$11,$28,$F4,$C1,$18,$0D,$D1,$AF,$57,$3C,$D9,$C9,$1E ; 1123 08CD031128F4C1180DD1AF573CD9C91E
    DEFB $00,$18,$03,$CD,$D4,$0C,$AF,$57,$D9,$C9,$C5,$CD,$53,$11,$F1,$77 ; 1133 001803CDD40CAF57D9C9C5CD5311F177
    DEFB $AF,$C9,$CD,$53,$11,$2B,$7E,$D9,$C9,$C5,$CD,$53,$11,$2B,$18,$EE ; 1143 AFC9CD53112B7ED9C9C5CD53112B18EE
    DEFB $D5,$CB,$23,$21,$5D,$F4,$3A,$9B,$F3,$A7,$28,$01,$24,$AF,$57,$19 ; 1153 D5CB23215DF43A9BF3A7280124AF5719
    DEFB $23,$7E,$D1,$C9,$CD,$6F,$11,$D8,$09,$CB,$6E,$C9 ; 1163 237ED1C9CD6F11D809CB6EC9
    LD A,($F40D)                             ; 116F 3A0DF4
    LD E,A                                   ; 1172 5F
    LD C,$27                                 ; 1173 0E27
    RST $10                                  ; 1175 D7
    EXX                                      ; 1176 D9
    LD BC,$000B                              ; 1177 010B00
    RET                                      ; 117A C9
    DEFB $01,$10,$00,$09,$7E,$0E,$07,$09,$B6,$4F,$B7,$20,$04,$3E,$DF,$37 ; 117B 011000097E0E0709B64FB720043EDF37
    DEFB $C9,$41,$3E,$2E,$12,$13,$10,$FC,$3E,$26,$91,$38,$F0,$47,$04,$C3 ; 118B C9413E2E121310FC3E269138F04704C3
    DEFB $23,$3D,$CD,$6F,$11,$D8,$11,$AC,$F3,$ED,$53,$20,$F4,$3A,$0D,$F4 ; 119B 233DCD6F11D811ACF3ED5320F43A0DF4
    DEFB $A7,$28,$CD,$E5,$09,$E3,$01,$08,$00,$ED,$B0,$CD,$E1,$11,$0E,$03 ; 11AB A728CDE509E3010800EDB0CDE1110E03
    DEFB $ED,$B0,$CD,$E1,$11,$E1,$CB,$6E,$28,$0E,$06,$06,$CD,$B5,$21,$0F ; 11BB EDB0CDE111E1CB6E280E0606CDB5210F
    DEFB $06,$1A,$D2,$23,$3D,$C3,$54,$3C,$3A,$03,$F4,$0F,$30,$0E,$E5,$CD ; 11CB 061AD2233DC3543C3A03F40F300EE5CD
    DEFB $ED,$11,$E1,$C3,$54,$3C,$3E,$20,$12,$13,$AF,$C9,$CD,$ED,$11,$C3 ; 11DB ED11E1C3543C3E201213AFC9CDED11C3
    DEFB $1B,$3D,$23,$23,$23,$7E,$23,$4E,$23,$66,$69,$A7,$28,$01,$23,$EB ; 11EB 1B3D2323237E234E236669A7280123EB
    DEFB $3E,$05,$01,$7C,$0A,$D7,$EB,$AF,$C9,$CD,$6F,$11,$D8,$E5,$7E,$3C ; 11FB 3E05017C0AD7EBAFC9CD6F11D8E57E3C
    DEFB $20,$04,$E1,$F6,$FF,$C9,$09,$CB,$46,$28,$F7,$CB,$66,$20,$F3,$CB ; 120B 2004E1F6FFC909CB4628F7CB6620F3CB
    DEFB $6E,$E1,$28,$0E,$3A,$03,$F4,$CB,$4F,$C0,$CB,$6F,$C8,$3A,$0D,$F4 ; 121B 6EE1280E3A03F4CB4FC0CB6FC83A0DF4
    DEFB $A7,$C8,$11,$F4,$F3,$0E,$1A,$1A,$FE,$FF,$28,$03,$BE,$20,$D4,$23 ; 122B A7C811F4F30E1A1AFEFF2803BE20D423
    DEFB $13,$0D,$CB,$61,$20,$F1,$C9,$AF,$21,$98,$F3,$CB,$56,$C8,$21,$43 ; 123B 130DCB6120F1C9AF2198F3CB56C82143
    DEFB $F4,$0E,$34,$D7,$38,$2B,$5F,$D5,$CD,$53,$11,$D1,$CB,$47,$C8,$CD ; 124B F40E34D7382B5FD5CD5311D1CB47C8CD
    DEFB $DB,$0C,$7E,$BB,$20,$23,$23,$56,$6A,$63,$22,$0C,$F4,$3E,$15,$0E ; 125B DB0C7EBB202323566A63220CF43E150E
    DEFB $6A,$D7,$D8                         ; 126B 6AD7D8
    LD HL,($F40C)                            ; 126E 2A0CF4
    LD D,L                                   ; 1271 55
    LD E,H                                   ; 1272 5C
    CALL $0CDB                               ; 1273 CDDB0C
    LD (HL),E                                ; 1276 73
    INC HL                                   ; 1277 23
    LD (HL),D                                ; 1278 72
    OR $FF                                   ; 1279 F6FF
    RET                                      ; 127B C9
    DEFB $FE,$50,$28,$04,$FE,$51,$37,$C0,$AF,$C9,$31,$20,$48,$65,$6C,$70 ; 127C FE502804FE5137C0AFC9312048656C70
    DEFB $20,$20,$32,$20,$55,$73,$65,$72,$20,$20,$33,$20,$56,$69,$65,$77 ; 128C 20203220557365722020332056696577
    DEFB $20,$34,$20,$45,$64,$69,$74,$20,$35,$20,$43,$6F,$70,$79,$20,$20 ; 129C 20342045646974203520436F70792020
    DEFB $36,$20,$52,$65,$6E,$61,$6D,$65,$20,$37,$20,$63,$72,$44,$69,$72 ; 12AC 362052656E616D652037206372446972
    DEFB $20,$38,$20,$44,$65,$6C,$65,$74,$65,$20,$39,$20,$4D,$65,$6E,$75 ; 12BC 20382044656C6574652039204D656E75
    DEFB $20,$20,$30,$20,$51,$75,$69,$74,$20,$20,$08,$08,$07,$07,$08,$09 ; 12CC 20203020517569742020080807070809
    DEFB $08,$09,$08,$08                     ; 12DC 08090808
    LD A,($F42F)                             ; 12E0 3A2FF4
    ADD A,$08                                ; 12E3 C608
    LD (IX+$00),A                            ; 12E5 DD7700
    LD A,($F435)                             ; 12E8 3A35F4
    ADD A,$08                                ; 12EB C608
    LD (IX+$06),A                            ; 12ED DD7706
    RET                                      ; 12F0 C9
    DEFB $00,$00,$00,$00,$11,$00,$01,$CD,$FE,$39,$11,$86,$12,$01,$FD,$7F ; 12F1 00000000110001CDFE3911861201FD7F
    DEFB $3E,$0F,$F3,$ED,$79,$06,$50,$1A,$77,$13,$3E,$20,$CB,$6C,$28,$01 ; 1301 3E0FF3ED7906501A77133E20CB6C2801
    DEFB $23,$AC,$67,$10,$F2,$01,$FD,$7F,$3E,$08,$ED,$79,$FB ; 1311 23AC6710F201FD7F3E08ED79FB
    LD HL,$F397                              ; 131E 2197F3
    BIT 0,(HL)                               ; 1321 CB46
    RET Z                                    ; 1323 C8
    LD DE,($12F6)                            ; 1324 ED5BF612
    LD HL,$12D6                              ; 1328 21D612
    LD A,($F39E)                             ; 132B 3A9EF3
    LD ($133A),A                             ; 132E 323A13
    LD A,($F390)                             ; 1331 3A90F3
    LD ($1347),A                             ; 1334 324713
    LD C,$0A                                 ; 1337 0E0A
    LD A,$00                                 ; 1339 3E00
    PUSH HL                                  ; 133B E5
    LD B,$01                                 ; 133C 0601
    CALL $3830                               ; 133E CD3038
    POP HL                                   ; 1341 E1
    INC E                                    ; 1342 1C
    LD A,(HL)                                ; 1343 7E
    DEC A                                    ; 1344 3D
    LD B,A                                   ; 1345 47
    LD A,$00                                 ; 1346 3E00
    PUSH HL                                  ; 1348 E5
    CALL $3830                               ; 1349 CD3038
    POP HL                                   ; 134C E1
    INC HL                                   ; 134D 23
    LD A,B                                   ; 134E 78
    ADD A,E                                  ; 134F 83
    LD E,A                                   ; 1350 5F
    DEC C                                    ; 1351 0D
    JR NZ,$1339                              ; 1352 20E5
    RET                                      ; 1354 C9
    DEFB $CD,$29,$3C,$21,$97,$F3,$CB,$46,$C8,$CD,$1E,$13,$3A,$96,$F3,$D6 ; 1355 CD293C2197F3CB46C8CD1E133A96F3D6
    DEFB $30,$D8,$FE,$0A,$D0,$B7,$20,$02,$3E,$0A,$47,$AF,$21,$D6,$12,$05 ; 1365 30D8FE0AD0B720023E0A47AF21D61205
    DEFB $28,$04,$86,$23,$18,$F9,$16,$01,$5F,$46,$3A,$91,$F3,$CD,$30,$38 ; 1375 2804862318F916015F463A91F3CD3038
    DEFB $AF,$C9,$F3,$D9,$ED,$4B,$4B,$FE,$78,$32,$D0,$F7,$3A,$4A,$FE,$47 ; 1385 AFC9F3D9ED4B4BFE7832D0F73A4AFE47
    DEFB $AF,$81,$10,$FD,$32,$CF,$F7,$D9,$CD,$C5,$3A,$F6,$FF,$21,$72,$3A ; 1395 AF8110FD32CFF7D9CDC53AF6FF21723A
    DEFB $0E,$1E,$D7,$AF,$CD,$80,$3A,$FB,$C9,$F3,$AF,$21,$72,$3A,$0E,$1E ; 13A5 0E1ED7AFCD803AFBC9F3AF21723A0E1E
    DEFB $D7,$F5,$CD,$BB,$3A,$F1,$FB,$C9     ; 13B5 D7F5CDBB3AF1FBC9
    LD A,($F39B)                             ; 13BD 3A9BF3
    PUSH AF                                  ; 13C0 F5
    XOR $01                                  ; 13C1 EE01
    CALL $13C9                               ; 13C3 CDC913
    POP BC                                   ; 13C6 C1
    RET C                                    ; 13C7 D8
    LD A,B                                   ; 13C8 78
    LD HL,$F398                              ; 13C9 2198F3
    RES 0,(HL)                               ; 13CC CB86
    AND $01                                  ; 13CE E601
    OR (HL)                                  ; 13D0 B6
    RES 5,A                                  ; 13D1 CBAF
    LD (HL),A                                ; 13D3 77
    LD IX,$F42F                              ; 13D4 DD212FF4
    XOR A                                    ; 13D8 AF
    LD HL,$F398                              ; 13D9 2198F3
    PUSH HL                                  ; 13DC E5
    BIT 1,(HL)                               ; 13DD CB4E
    CALL NZ,$145A                            ; 13DF C45A14
    POP HL                                   ; 13E2 E1
    RET C                                    ; 13E3 D8
    PUSH HL                                  ; 13E4 E5
    BIT 4,(HL)                               ; 13E5 CB66
    CALL NZ,$1432                            ; 13E7 C43214
    POP HL                                   ; 13EA E1
    RET C                                    ; 13EB D8
    CALL $0CF9                               ; 13EC CDF90C
    PUSH HL                                  ; 13EF E5
    BIT 3,(HL)                               ; 13F0 CB5E
    CALL NZ,$144B                            ; 13F2 C44B14
    POP HL                                   ; 13F5 E1
    RET C                                    ; 13F6 D8
    CALL $0CFF                               ; 13F7 CDFF0C
    LD HL,$F403                              ; 13FA 2103F4
    SET 7,(HL)                               ; 13FD CBFE
    LD A,($F40F)                             ; 13FF 3A0FF4
    AND A                                    ; 1402 A7
    JR Z,$140D                               ; 1403 2808
    RES 7,(HL)                               ; 1405 CBBE
    LD A,$0E                                 ; 1407 3E0E
    LD C,$6A                                 ; 1409 0E6A
    RST $10                                  ; 140B D7
    RET                                      ; 140C C9
    LD IX,$F6D5                              ; 140D DD21D5F6
    CALL $0CE9                               ; 1411 CDE90C
    LD C,$61                                 ; 1414 0E61
    RST $10                                  ; 1416 D7
    LD HL,$1423                              ; 1417 212314
    LD C,$67                                 ; 141A 0E67
    RST $10                                  ; 141C D7
    LD IX,$F42F                              ; 141D DD212FF4
    XOR A                                    ; 1421 AF
    RET                                      ; 1422 C9
    DEFB $20,$4E,$6F,$20,$55,$73,$65,$72,$20,$46,$69,$6C,$65,$73,$03 ; 1423 204E6F20557365722046696C657303
    CALL $1440                               ; 1432 CD4014
    RET C                                    ; 1435 D8
    LD C,$33                                 ; 1436 0E33
    RST $10                                  ; 1438 D7
    EXX                                      ; 1439 D9
    LD ($F400),HL                            ; 143A 2200F4
    JP $0F09                                 ; 143D C3090F
    LD C,$01                                 ; 1440 0E01
    RST $10                                  ; 1442 D7
    LD C,$0F                                 ; 1443 0E0F
    RST $10                                  ; 1445 D7
    RET C                                    ; 1446 D8
    LD C,$20                                 ; 1447 0E20
    RST $10                                  ; 1449 D7
    RET                                      ; 144A C9
    LD HL,$F437                              ; 144B 2137F4
    LD DE,$F3F4                              ; 144E 11F4F3
    LD C,$46                                 ; 1451 0E46
    RST $10                                  ; 1453 D7
    LD A,$0C                                 ; 1454 3E0C
    LD C,$6A                                 ; 1456 0E6A
    RST $10                                  ; 1458 D7
    RET                                      ; 1459 C9
    LD IX,$F42F                              ; 145A DD212FF4
    LD A,($F398)                             ; 145E 3A98F3
    AND $01                                  ; 1461 E601
    CALL $146A                               ; 1463 CD6A14
    RET C                                    ; 1466 D8
    JP $0EE3                                 ; 1467 C3E30E
    PUSH AF                                  ; 146A F5
    LD C,$33                                 ; 146B 0E33
    RST $10                                  ; 146D D7
    EXX                                      ; 146E D9
    LD ($F3FF),A                             ; 146F 32FFF3
    LD ($F400),HL                            ; 1472 2200F4
    EXX                                      ; 1475 D9
    POP AF                                   ; 1476 F1
    PUSH AF                                  ; 1477 F5
    LD A,($F39B)                             ; 1478 3A9BF3
    CALL $14A4                               ; 147B CDA414
    JR C,$14A2                               ; 147E 3822
    EX DE,HL                                 ; 1480 EB
    LD HL,$F3FF                              ; 1481 21FFF3
    LD BC,$005E                              ; 1484 015E00
    POP AF                                   ; 1487 F1
    PUSH AF                                  ; 1488 F5
    PUSH HL                                  ; 1489 E5
    PUSH BC                                  ; 148A C5
    LDIR                                     ; 148B EDB0
    CALL $14A4                               ; 148D CDA414
    POP BC                                   ; 1490 C1
    POP DE                                   ; 1491 D1
    JR C,$14A2                               ; 1492 380E
    LDIR                                     ; 1494 EDB0
    XOR A                                    ; 1496 AF
    SBC HL,HL                                ; 1497 ED62
    LD C,$70                                 ; 1499 0E70
    RST $10                                  ; 149B D7
    POP AF                                   ; 149C F1
    LD ($F39B),A                             ; 149D 329BF3
    XOR A                                    ; 14A0 AF
    RET                                      ; 14A1 C9
    POP BC                                   ; 14A2 C1
    RET                                      ; 14A3 C9
    LD HL,$F39C                              ; 14A4 219CF3
    AND A                                    ; 14A7 A7
    JR Z,$14AB                               ; 14A8 2801
    INC HL                                   ; 14AA 23
    LD A,(HL)                                ; 14AB 7E
    LD C,$16                                 ; 14AC 0E16
    RST $10                                  ; 14AE D7
    EXX                                      ; 14AF D9
    RET                                      ; 14B0 C9
    DEFB $ED,$73,$BA,$F3,$32,$BC,$F3,$0E,$42,$D7,$D8,$20,$15,$D9,$0E,$34 ; 14B1 ED73BAF332BCF30E42D7D82015D90E34
    DEFB $D7,$30,$3F,$FE,$51,$20,$03,$CD,$D3,$14,$ED,$7B,$BA,$F3,$0E,$41 ; 14C1 D7303FFE512003CDD314ED7BBAF30E41
    DEFB $D7,$C9,$F6,$FF,$3A,$BC,$F3,$C9,$E5,$D5,$2A,$BD,$F3,$A7,$23,$ED ; 14D1 D7C9F6FF3ABCF3C9E5D52ABDF3A723ED
    DEFB $5B,$B8,$F3,$ED,$52,$D1,$E1,$30,$DE,$AF,$23,$DD,$34,$00,$C0,$DD ; 14E1 5BB8F3ED52D1E130DEAF23DD3400C0DD
    DEFB $34,$01,$D5,$DD,$5E,$01,$16,$00,$0E,$2D,$D7,$C5,$D9,$C1,$D1,$38 ; 14F1 3401D5DD5E0116000E2DD7C5D9C1D138
    DEFB $C9,$C9,$0E,$35,$D7,$D9,$11,$0E,$00,$19,$5E,$23,$56,$ED,$53,$B8 ; 1501 C9C90E35D7D9110E00195E2356ED53B8
    DEFB $F3,$21,$00,$00,$22,$BD,$F3,$DD,$21,$BD,$F3,$CD,$F3,$14,$7E,$FE ; 1511 F321000022BDF3DD21BDF3CDF3147EFE
    DEFB $0D,$20,$05,$CD,$D9,$14,$18,$F6,$FE,$20,$28,$F7,$FE,$27,$20,$2E ; 1521 0D2005CDD91418F6FE2028F7FE27202E
    DEFB $CD,$D9,$14,$7E,$FE,$0D,$28,$EB,$11,$AC,$F3,$06,$04,$7E,$FE,$30 ; 1531 CDD9147EFE0D28EB11ACF306047EFE30
    DEFB $38,$09,$12,$13,$CD,$D9,$14,$10,$F4,$18,$1A,$3E,$04,$90,$28,$15 ; 1541 38091213CDD91410F4181A3E04902815
    DEFB $E5,$21,$AC,$F3,$01,$7D,$00,$D7,$E1,$38,$0A,$D9,$7D,$D9,$47,$3A ; 1551 E521ACF3017D00D7E1380AD97DD9473A
    DEFB $BC,$F3,$B8,$28,$0A,$CD,$D9,$14,$7E,$FE,$0D,$28,$B6,$18,$F6,$0E ; 1561 BCF3B8280ACDD9147EFE0D28B618F60E
    DEFB $45,$D7,$D9,$E5,$D9,$D1,$CD,$D9,$14,$7E,$FE,$0D,$28,$A5,$12,$13 ; 1571 45D7D9E5D9D1CDD9147EFE0D28A51213
    DEFB $CD,$D9,$14,$7E,$FE,$0D,$20,$F6,$12,$AF,$0E,$41,$D7,$D8,$AF,$0E ; 1581 CDD9147EFE0D20F612AF0E41D7D8AF0E
    DEFB $44,$D7,$C9,$3E,$F7,$18,$08,$CB,$C6,$3E,$F5,$18,$02,$3E,$F3,$C3 ; 1591 44D7C93EF71808CBC63EF518023EF3C3
    DEFB $CF,$0A,$21,$DF,$0A,$E5,$DD,$21,$2F,$F4,$21,$97,$F3,$CB,$86,$C9 ; 15A1 CF0A21DF0AE5DD212FF42197F3CB86C9
    DEFB $32,$92,$F3,$C9,$2A,$04,$F4,$3A,$06,$F4,$67,$3A,$11,$F4,$11,$FF ; 15B1 3292F3C92A04F43A06F4673A11F411FF
    DEFB $F3,$01,$9C,$F3,$D9,$C9,$31,$B0,$FF,$0E,$45,$D7,$D9,$2B,$7E,$A7 ; 15C1 F3019CF3D9C931B0FF0E45D7D92B7EA7
    DEFB $28,$05,$0E,$4D,$D7,$38,$14,$AF,$0E,$44,$D7,$21,$95,$F3,$30,$B7 ; 15D1 28050E4DD73814AF0E44D72195F330B7
    DEFB $CB,$46,$CB,$C6,$20,$05,$FE,$51,$28,$AD,$37,$C3,$DA,$0A,$2A,$0C ; 15E1 CB46CBC62005FE5128AD37C3DA0A2A0C
    DEFB $F4,$5C,$55,$3A,$9B,$F3,$47,$7B,$21,$2F,$F4,$D9,$C9,$3E,$32,$CD ; 15F1 F45C553A9BF3477B212FF4D9C93E32CD
    DEFB $55,$13,$3A,$0C,$F4,$57,$21,$E2,$F3,$DD,$21,$2F,$F4,$01,$65,$01 ; 1601 55133A0CF45721E2F3DD212FF4016501
    DEFB $D7,$21,$A0,$F3,$46,$7A,$0E,$64,$D7,$C9,$32,$AC,$F3,$ED,$53,$AD ; 1611 D721A0F3467A0E64D7C932ACF3ED53AD
    DEFB $F3,$22,$AF,$F3,$2A,$AD,$F3,$0E,$6B,$D7,$ED,$5B,$AF,$F3,$21,$B1 ; 1621 F322AFF32AADF30E6BD7ED5BAFF321B1
    DEFB $F3,$3A,$AC,$F3,$A7,$01,$7C,$0A,$D7,$D8,$3A,$AC,$F3,$11,$01,$00 ; 1631 F33AACF3A7017C0AD7D83AACF3110100
    DEFB $01,$6E,$61,$D7,$D8,$C0,$B7,$28,$DB,$AF,$3A,$AC,$F3,$01,$7D,$0A ; 1641 016E61D7D8C0B728DBAF3AACF3017D0A
    DEFB $D7,$38,$D1,$C9,$0E,$08,$D7,$3A,$9C,$F3,$0E,$16,$D7,$D8,$3A,$9D ; 1651 D738D1C90E08D73A9CF30E16D7D83A9D
    DEFB $F3,$D9,$E5,$D9,$D7,$D9,$D1,$D8,$06,$03,$1A,$BE,$20,$07,$13,$23 ; 1661 F3D9E5D9D7D9D1D806031ABE20071323
    DEFB $10,$F8,$3E,$F2,$C9,$AF,$3E,$F0,$C9,$23,$48,$68,$90,$2E,$64,$8A ; 1671 10F83EF2C9AF3EF0C9234868902E648A
    DEFB $25,$62,$82,$4F,$6F,$88,$B7,$CC,$C5,$16,$D8,$11,$D8,$16,$D5,$11 ; 1681 2562824F6F88B7CCC516D811D816D511
    DEFB $7A,$16,$4F,$18,$04,$23,$0D,$28,$3C,$7E,$FE,$20,$28,$F7,$EB,$C5 ; 1691 7A164F1804230D283C7EFE2028F7EBC5
    DEFB $06,$0D,$2B,$23,$BE,$28,$0D,$10,$FA,$C1,$78,$41,$4F,$B7,$20,$29 ; 16A1 060D2B23BE280D10FAC178414FB72029
    DEFB $0E,$0A,$18,$25,$23,$CB,$7E,$28,$FB,$0D,$28,$19,$41,$4E,$CB,$B9 ; 16B1 0E0A182523CB7E28FB0D2819414ECBB9
    DEFB $13,$E1,$18,$15,$E5,$1E,$FF,$3E,$0D,$BE,$20,$04,$E1,$7B,$2F,$C9 ; 16C1 13E11815E51EFF3E0DBE2004E17B2FC9
    DEFB $23,$1D,$20,$F5,$E1,$37,$C9,$D9,$C9,$ED,$62,$E5,$D9,$E1,$D9,$1A ; 16D1 231D20F5E137C9D9C9ED62E5D9E1D91A
    DEFB $FE,$20,$28,$1D,$13,$D5,$C5,$C5,$11,$14,$17,$EB,$06,$FF,$0C,$04 ; 16E1 FE20281D13D5C5C5111417EB06FF0C04
    DEFB $0D,$28,$17,$BE,$23,$20,$F8,$68,$C1,$CD,$24,$17,$C1,$D1,$3E,$01 ; 16F1 0D2817BE2320F868C1CD2417C1D13E01
    DEFB $D8,$10,$DC,$D5,$C1,$D9,$E5,$D9,$D1,$C9,$AF,$37,$C1,$C1,$EB,$C1 ; 1701 D810DCD5C1D9E5D9D1C9AF37C1C1EBC1
    DEFB $0B,$18,$F2,$30,$31,$32,$33,$34,$35,$36,$37,$38,$39,$41,$42,$43 ; 1711 0B18F230313233343536373839414243
    DEFB $44,$45,$46,$AF,$67,$D9,$57,$5F,$EB,$D9,$CB,$39,$30,$08,$19,$D9 ; 1721 444546AF67D9575FEBD9CB39300819D9
    DEFB $ED,$5A,$D9,$D8,$AF,$B1,$C8,$CD,$3D,$17,$18,$EE,$CB,$13,$CB,$12 ; 1731 ED5AD9D8AFB1C8CD3D1718EECB13CB12
    DEFB $D9,$CB,$13,$CB,$12,$D9,$C9,$7A,$B3,$D9,$B2,$B3,$D9,$C9,$E5,$30 ; 1741 D9CB13CB12D9C97AB3D9B2B3D9C9E530
    DEFB $04,$EB,$5E,$23,$56,$D5,$11,$00,$00,$30,$04,$23,$5E,$23,$56,$D5 ; 1751 04EB5E2356D51100003004235E2356D5
    DEFB $D9,$D1,$D9,$D1,$E1,$05,$37,$C8,$04,$C8,$48,$47,$78,$3D,$85,$6F ; 1761 D9D1D9D1E10537C804C84847783D856F
    DEFB $30,$01,$24,$CD,$48,$17,$28,$2A,$C5,$CD,$48,$17,$28,$19,$06,$21 ; 1771 300124CD4817282AC5CD481728190621
    DEFB $AF,$17,$91,$30,$01,$81,$3F,$CD,$3D,$17,$10,$F5,$E5,$21,$14,$17 ; 1781 AF17913001813FCD3D1710F5E5211417
    DEFB $4F,$09,$7E,$E1,$B7,$77,$2B,$C1,$28,$0D,$10,$DC,$CD,$48,$17,$C8 ; 1791 4F097EE1B7772BC1280D10DCCD4817C8
    DEFB $37,$C9,$36,$30,$05,$C8,$2B,$36,$20,$2B,$10,$FB,$C9,$76,$1A,$67 ; 17A1 37C9363005C82B36202B10FBC9761A67
    DEFB $19,$21,$19,$BA,$19,$46,$18,$C2,$17,$CB,$19,$F9,$19,$DB,$19,$02 ; 17B1 192119BA194618C217CB19F919DB1902
    DEFB $1B,$CD,$F9,$19,$DD,$6E,$FC,$DD,$66,$FD,$CD,$75,$1D,$D8,$CD,$3A ; 17C1 1BCDF919DD6EFCDD66FDCD751DD8CD3A
    DEFB $3C,$D8,$DD,$CB,$D4,$7E,$C0,$F5,$CD,$DB,$19,$F1,$21,$E8,$17,$0E ; 17D1 3CD8DDCBD47EC0F5CDDB19F121E8170E
    DEFB $7E,$D7,$D8,$C0,$18,$DB,$00,$1B,$7F,$1B,$0B,$24,$18,$0A,$50,$18 ; 17E1 7ED7D8C018DB001B7F1B0B24180A5018
    DEFB $51,$89,$18,$05,$89,$18,$41,$9C,$18,$0F,$9C,$18,$20,$09,$18,$FF ; 17F1 518918058918419C180F9C18200918FF
    DEFB $7F,$1B,$71,$24,$18,$61,$50,$18,$DD,$CB,$D4,$76,$28,$0F,$3E,$0A ; 1801 7F1B712418615018DDCBD476280F3E0A
    DEFB $CD,$F9,$18,$D8,$20,$07,$CD,$0D,$1A,$D4,$DB,$19,$D8,$DD,$CB,$D4 ; 1811 CDF918D82007CD0D1AD4DB19D8DDCBD4
    DEFB $5E,$28,$2C,$DD,$CB,$D4,$DE,$2E,$DE,$CD,$8E,$1B,$D8,$DD,$7E,$DD ; 1821 5E282CDDCBD4DE2EDECD8E1BD8DD7EDD
    DEFB $DD,$96,$EF,$38,$08,$28,$06,$57,$DD,$72,$DD,$AF,$C9,$2E,$D9,$CD ; 1831 DD96EF3808280657DD72DDAFC92ED9CD
    DEFB $8E,$1B,$D8,$20,$30,$2E,$DB,$CD,$8E,$1B,$1E,$02,$C3,$C1,$19,$DD ; 1841 8E1BD820302EDBCD8E1B1E02C3C119DD
    DEFB $CB,$D4,$9E,$2E,$DE,$CD,$91,$1B,$D8,$CD,$AE,$1B,$57,$CD,$4E,$1B ; 1851 CBD49E2EDECD911BD8CDAE1B57CD4E1B
    DEFB $38,$02,$7B,$3D,$BA,$30,$D1,$CD,$4E,$1B,$38,$09,$2E,$DB,$CD,$91 ; 1861 38027B3DBA30D1CD4E1B38092EDBCD91
    DEFB $1B,$D8,$CA,$BA,$19,$3E,$08,$DD,$AE,$D4,$DD,$77,$D4,$DD,$46,$E4 ; 1871 1BD8CABA193E08DDAED4DD77D4DD46E4
    DEFB $CD,$E9,$19,$0E,$08,$D7,$AF,$C9,$DD,$CB,$D4,$9E,$CD,$4E,$1B,$F5 ; 1881 CDE9190E08D7AFC9DDCBD49ECD4E1BF5
    DEFB $CD,$F1,$1A,$F1,$3F,$DC,$21,$19,$D8,$18,$E2,$DD,$CB,$D4,$DE,$CD ; 1891 CDF11AF13FDC2119D818E2DDCBD4DECD
    DEFB $4E,$1B,$38,$04,$7B,$DD,$96,$EF,$DD,$77,$DD,$F5,$2E,$D7,$CD,$A4 ; 18A1 4E1B38047BDD96EFDD77DDF52ED7CDA4
    DEFB $1B,$CD,$AB,$19,$2E,$DB,$CD,$AD,$19,$F1,$3F,$DC,$67,$19,$18,$D8 ; 18B1 1BCDAB192EDBCDAD19F13FDC671918D8
    DEFB $3E,$0B,$CD,$F9,$18,$D8,$C0,$2E,$E0,$CD,$A4,$1B,$7A,$B3,$20,$0A ; 18C1 3E0BCDF918D8C02EE0CDA41B7AB3200A
    DEFB $D5,$CD,$A2,$1B,$2E,$D5,$CD,$AD,$19,$D1,$13,$2E,$E0,$CD,$AD,$19 ; 18D1 D5CDA21B2ED5CDAD19D1132EE0CDAD19
    DEFB $CD,$A2,$1B,$2E,$D7,$CD,$AD,$19,$CD,$81,$1B,$D8,$47,$3A,$DE,$F7 ; 18E1 CDA21B2ED7CDAD19CD811BD8473ADEF7
    DEFB $A8,$47,$3E,$04,$18,$02,$3E,$05,$2A,$D2,$F7,$FE,$0C,$38,$0D,$FE ; 18F1 A8473E0418023E052AD2F7FE0C380DFE
    DEFB $16,$38,$04,$3E,$62,$37,$C9,$21,$AE,$17,$D6,$0C,$C5,$87,$4F,$06 ; 1901 1638043E6237C921AE17D60CC5874F06
    DEFB $00,$09,$4E,$23,$46,$69,$60,$C1,$DD,$E5,$CD,$78,$1D,$DD,$E1,$C9 ; 1911 00094E23466960C1DDE5CD781DDDE1C9
    DEFB $CD,$A2,$1B,$D5,$2E,$D9,$CD,$A4,$1B,$CD,$AB,$19,$DD,$56,$DD,$D5 ; 1921 CDA21BD52ED9CDA41BCDAB19DD56DDD5
    DEFB $DD,$36,$DD,$01,$CD,$CB,$19,$38,$2A,$CD,$AE,$1B,$DD,$77,$DD,$30 ; 1931 DD36DD01CDCB19382ACDAE1BDD77DD30
    DEFB $0E,$2E,$DE,$CD,$91,$1B,$38,$1B,$28,$EA,$18,$0A,$CD,$AE,$1B,$2E ; 1941 0E2EDECD911B381B28EA180ACDAE1B2E
    DEFB $DB,$30,$4A,$DD,$77,$DD,$3E,$20,$CD,$6B,$1B,$DD,$46,$E5,$CD,$E9 ; 1951 DB304ADD77DD3E20CD6B1BDD46E5CDE9
    DEFB $19,$18,$E9,$D1,$D1,$C9,$CD,$A2,$1B,$D5,$2E,$DB,$CD,$A4,$1B,$CD ; 1961 1918E9D1D1C9CDA21BD52EDBCDA41BCD
    DEFB $AB,$19,$DD,$56,$DD,$D5,$CD,$4E,$1B,$7B,$DD,$96,$EF,$DD,$77,$DD ; 1971 AB19DD56DDD5CD4E1B7BDD96EFDD77DD
    DEFB $CD,$CB,$19,$38,$DE,$DD,$7E,$DD,$DD,$96,$EF,$38,$0E,$28,$0C,$DD ; 1981 CDCB1938DEDD7EDDDD96EF380E280CDD
    DEFB $77,$DD,$2E,$DE,$CD,$8E,$1B,$38,$CA,$28,$E5,$2E,$D9,$E5,$CD,$A2 ; 1991 77DD2EDECD8E1B38CA28E52ED9E5CDA2
    DEFB $1B,$E1,$CD,$AD,$19,$D1,$DD,$72,$DD,$D1,$2E,$DE,$D5,$DD,$E5,$D1 ; 19A1 1BE1CDAD19D1DD72DDD12EDED5DDE5D1
    DEFB $26,$FF,$19,$D1,$73,$23,$72,$AF,$C9,$2E,$D9,$CD,$91,$1B,$1E,$01 ; 19B1 26FF19D1732372AFC92ED9CD911B1E01
    DEFB $D8,$DD,$46,$EF,$0E,$70,$7B,$D7,$10,$FC,$3E,$02,$CD,$F9,$18,$D8 ; 19C1 D8DD46EF0E707BD710FC3E02CDF918D8
    DEFB $AF,$CD,$6B,$1B,$CD,$81,$1B,$D8,$18,$04,$CD,$81,$1B,$D8,$DD,$46 ; 19D1 AFCD6B1BCD811BD81804CD811BD8DD46
    DEFB $E5,$E6,$02,$28,$03,$DD,$46,$E7,$DD,$7E,$DD,$DD,$6E,$EF,$F5,$0E ; 19E1 E5E6022803DD46E7DD7EDDDD6EEFF50E
    DEFB $64,$D7,$F1,$3C,$2D,$20,$F7,$C9,$DD,$CB,$D4,$7E,$C0,$CD,$81,$1B ; 19F1 64D7F13C2D20F7C9DDCBD47EC0CD811B
    DEFB $DD,$46,$E6,$CB,$4F,$28,$E1,$DD,$46,$E8,$18,$DC,$3E,$02,$32,$DE ; 1A01 DD46E6CB4F28E1DD46E818DC3E0232DE
    DEFB $F7,$2E,$E2,$CD,$A4,$1B,$CD,$81,$1B,$D8,$EE,$02,$CB,$4F,$1B,$28 ; 1A11 F72EE2CDA41BCD811BD8EE02CB4F1B28
    DEFB $02,$13,$13,$47,$C5,$2E,$E2,$CD,$AD,$19,$CD,$A2,$1B,$C1,$D5,$CD ; 1A21 02131347C52EE2CDAD19CDA21BC1D5CD
    DEFB $F3,$18,$D1,$D8,$AF,$DD,$CB,$D4,$66,$C8,$D5,$CD,$F7,$18,$D1,$D8 ; 1A31 F318D1D8AFDDCBD466C8D5CDF718D1D8
    DEFB $A7,$28,$2A,$06,$00,$4F,$C5,$CD,$71,$1A,$C1,$D8,$51,$DD,$46,$D7 ; 1A41 A7282A06004FC5CD711AC1D851DD46D7
    DEFB $1E,$01,$D5,$C5,$CD,$F7,$18,$C1,$D1,$BA,$30,$05,$1C,$10,$F3,$AF ; 1A51 1E01D5C5CDF718C1D1BA30051C10F3AF
    DEFB $C9,$3D,$D5,$C5,$47,$CD,$71,$1A,$C1,$D1,$D8,$18,$EF,$DD,$46,$E2 ; 1A61 C93DD5C547CD711AC1D1D818EFDD46E2
    DEFB $3E,$06,$C3,$F9,$18,$DD,$CB,$D4,$9E,$11,$00,$00,$2E,$E0,$CD,$AD ; 1A71 3E06C3F918DDCBD49E1100002EE0CDAD
    DEFB $19,$2E,$E2,$CD,$AD,$19,$3E,$07,$CD,$F9,$18,$D8,$D9,$2E,$D5,$CD ; 1A81 192EE2CDAD193E07CDF918D8D92ED5CD
    DEFB $AD,$19,$CD,$F6,$1A,$3E,$08,$CD,$F9,$18,$D8,$D9,$2E,$D7,$CD,$AD ; 1A91 AD19CDF61A3E08CDF918D8D92ED7CDAD
    DEFB $19,$7B,$B2,$C8,$DD,$CB,$D4,$76,$C8,$D5,$43,$11,$00,$00,$C5,$D5 ; 1AA1 197BB2C8DDCBD476C8D543110000C5D5
    DEFB $06,$00,$D4,$F3,$18,$D1,$D5,$06,$00,$D4,$71,$1A,$D1,$C1,$13,$10 ; 1AB1 0600D4F318D1D50600D4711AD1C11310
    DEFB $ED,$D1,$D8,$1B,$D5,$2E,$D5,$CD,$A4,$1B,$CD,$AB,$19,$AF,$3C,$32 ; 1AC1 EDD1D81BD52ED5CDA41BCDAB19AF3C32
    DEFB $DE,$F7,$CD,$C1,$18,$E1,$D8,$E5,$CD,$A2,$1B,$E1,$13,$B7,$ED,$52 ; 1AD1 DEF7CDC118E1D8E5CDA21BE113B7ED52
    DEFB $19,$38,$06,$E5,$CD,$AB,$19,$18,$E9,$3E,$09,$CD,$F9,$18,$D8,$C0 ; 1AE1 193806E5CDAB1918E93E09CDF918D8C0
    DEFB $2E,$D5,$CD,$A4,$1B,$2E,$D9,$CD,$AD,$19,$DD,$36,$DD,$01,$C3,$AB ; 1AF1 2ED5CDA41B2ED9CDAD19DD36DD01C3AB
    DEFB $19,$CD,$4E,$1B,$7B,$0E,$FF,$F5,$CD,$A2,$1B,$F1,$30,$27,$DD,$71 ; 1B01 19CD4E1B7B0EFFF5CDA21BF13027DD71
    DEFB $DD,$0E,$01,$79,$DD,$BE,$DD,$30,$11,$AF,$C5,$CD,$F9,$18,$D9,$C1 ; 1B11 DD0E0179DDBEDD3011AFC5CDF918D9C1
    DEFB $D8,$20,$07,$DD,$7E,$EF,$81,$4F,$18,$E9,$DD,$71,$DD,$2E,$D9,$C3 ; 1B21 D82007DD7EEF814F18E9DD71DD2ED9C3
    DEFB $AD,$19,$37,$18,$D2,$DD,$96,$EF,$4F,$DD,$7E,$DD,$B9,$30,$F3,$3E ; 1B31 AD193718D2DD96EF4FDD7EDDB930F33E
    DEFB $01,$C5,$CD,$F9,$18,$D9,$C1,$D8,$20,$E8,$79,$18,$E8,$C5,$DD,$4E ; 1B41 01C5CDF918D9C1D820E87918E8C5DD4E
    DEFB $EF,$DD,$46,$02,$3E,$01,$81,$B8,$38,$FC,$91,$5F,$3E,$01,$DD,$46 ; 1B51 EFDD46023E0181B838FC915F3E01DD46
    DEFB $E0,$05,$28,$03,$81,$10,$FD,$C1,$BB,$C9,$47,$DD,$7E,$DD,$DD,$86 ; 1B61 E00528038110FDC1BBC947DD7EDDDD86
    DEFB $01,$DD,$77,$ED,$DD,$7E,$06,$DD,$77,$EC,$78,$0E,$71,$D7,$A7,$C9 ; 1B71 01DD77EDDD7E06DD77EC780E71D7A7C9
    DEFB $D5,$CD,$A2,$1B,$3E,$03,$CD,$F9,$18,$D8,$D9,$D1,$C9,$AF,$18,$02 ; 1B81 D5CDA21B3E03CDF918D8D9D1C9AF1802
    DEFB $3E,$01,$CD,$A4,$1B,$E5,$CD,$F9,$18,$D9,$E1,$D8,$C0,$72,$2B,$73 ; 1B91 3E01CDA41BE5CDF918D9E1D8C0722B73
    DEFB $C9,$2E,$DE,$DD,$E5,$D1,$26,$FF,$19,$5E,$23,$56,$C9,$DD,$7E,$DD ; 1BA1 C92EDEDDE5D126FF195E2356C9DD7EDD
    DEFB $DD,$86,$EF,$3C,$DD,$BE,$02,$3D,$C9,$DD,$21,$F6,$F7,$32,$E4,$F7 ; 1BB1 DD86EF3CDDBE023DC9DD21F6F732E4F7
    DEFB $78,$CB,$68,$DD,$CB,$F0,$AE,$28,$06,$CB,$F0,$DD,$CB,$F0,$EE,$E6 ; 1BC1 78CB68DDCBF0AE2806CBF0DDCBF0EEE6
    DEFB $1F,$32,$E5,$F7,$C5,$ED,$53,$E0,$F7,$22,$E7,$F7,$0E,$12,$D7,$D9 ; 1BD1 1F32E5F7C5ED53E0F722E7F70E12D7D9
    DEFB $23,$11,$E2,$F7,$ED,$A0,$ED,$A0,$AF,$DD,$77,$F3,$DD,$77,$F7,$DD ; 1BE1 2311E2F7EDA0EDA0AFDD77F3DD77F7DD
    DEFB $77,$F5,$DD,$CB,$F0,$B6,$DD,$CB,$F0,$86,$CD,$3A,$1F,$3D,$DD,$77 ; 1BF1 77F5DDCBF0B6DDCBF086CD3A1F3DDD77
    DEFB $F4,$DD,$77,$F6,$CD,$B1,$1E,$CD,$3D,$1D,$D1,$D8,$78,$A7,$28,$12 ; 1C01 F4DD77F6CDB11ECD3D1DD1D878A72812
    DEFB $3D,$28,$0F,$CD,$47,$1C,$DD,$77,$F3,$CB,$72,$20,$05,$CD,$0A,$1E ; 1C11 3D280FCD471CDD77F3CB722005CD0A1E
    DEFB $18,$00,$0E,$08,$D7,$CD,$A4,$1C,$38,$FB,$20,$F9,$FE,$0D,$28,$10 ; 1C21 18000E08D7CDA41C38FB20F9FE0D2810
    DEFB $38,$F3,$CD,$D7,$08,$30,$EE,$C5,$CD,$32,$1D,$C1,$D8,$78,$A7,$C9 ; 1C31 38F3CDD70830EEC5CD321DC1D878A7C9
    DEFB $CD,$32,$1D,$D8,$78,$C9,$CB,$72,$28,$02,$AF,$C9,$CB,$7A,$C8,$CD ; 1C41 CD321DD878C9CB722802AFC9CB7AC8CD
    DEFB $28,$1F,$3E,$20,$0E,$00,$BE,$28,$04,$0C,$23,$10,$F9,$79,$3D,$C9 ; 1C51 281F3E200E00BE28040C2310F9793DC9
    DEFB $DD,$7E,$F4,$3C,$3C,$DD,$96,$FA,$30,$07,$AF,$3E,$2B,$DD,$77,$F9 ; 1C61 DD7EF43C3CDD96FA3007AF3E2BDD77F9
    DEFB $C9,$28,$10,$CD,$19,$1F,$36,$20,$3D,$28,$08,$4F,$06,$00,$5D,$54 ; 1C71 C92810CD191F36203D28084F06005D54
    DEFB $13,$ED,$B0,$DD,$CB,$F0,$BE,$CD,$A4,$1C,$F5,$CD,$3D,$1D,$C1,$D8 ; 1C81 13EDB0DDCBF0BECDA41CF5CD3D1DC1D8
    DEFB $C5,$DD,$34,$FA,$F1,$D0,$DD,$46,$F9,$DD,$77,$F9,$DD,$70,$FB,$47 ; 1C91 C5DD34FAF1D0DD46F9DD77F9DD70FB47
    DEFB $AF,$78,$C9,$CD,$F7,$1E,$0E,$76,$D7,$CD,$6F,$1D,$DD,$7E,$FB,$DD ; 1CA1 AF78C9CDF71E0E76D7CD6F1DDD7EFBDD
    DEFB $36,$FB,$00,$A7,$20,$18,$0E,$11,$D7,$D9,$DD,$56,$EB,$DD,$7E,$EA ; 1CB1 36FB00A720180E11D7D9DD56EBDD7EEA
    DEFB $E6,$8F,$5F,$3E,$78,$A6,$B3,$77,$23,$72,$FB,$0E,$07,$D7,$DD,$77 ; 1CC1 E68F5F3E78A6B3772372FB0E07D7DD77
    DEFB $F9,$21,$11,$1D,$F5,$0E,$77,$D7,$F1,$0E,$7E,$D7,$D8,$A7,$28,$C3 ; 1CD1 F921111DF50E77D7F10E7ED7D8A728C3
    DEFB $FE,$20,$38,$BB,$CD,$EB,$1C,$D8,$18,$B9,$A7,$DD,$CB,$F0,$4E,$C4 ; 1CE1 FE2038BBCDEB1CD818B9A7DDCBF04EC4
    DEFB $63,$1E,$D8,$DD,$CB,$F0,$6E,$C4,$D8,$1E,$CD,$28,$1F,$DD,$7E,$F9 ; 1CF1 631ED8DDCBF06EC4D81ECD281FDD7EF9
    DEFB $77,$CD,$F7,$1E,$0E,$0A,$D7,$CD,$F7,$1E,$CD,$0A,$1E,$D8,$AF,$C9 ; 1D01 77CDF71E0E0AD7CDF71ECD0A1ED8AFC9
    DEFB $04,$51,$1D,$07,$5F,$1D,$06,$5B,$1D,$08,$79,$1D,$09,$83,$1D,$0B ; 1D11 04511D075F1D065B1D08791D09831D0B
    DEFB $D1,$1D,$0A,$E2,$1D,$0C,$8D,$1D,$13,$A0,$1E,$14,$88,$1D,$FF,$40 ; 1D21 D11D0AE21D0C8D1D13A01E14881DFF40
    DEFB $1C,$0E,$11,$D7,$D9,$7E,$E6,$08,$77,$23,$36,$01,$CD,$23,$1F,$04 ; 1D31 1C0E11D7D97EE60877233601CD231F04
    DEFB $3E,$20,$BE,$20,$03,$2B,$10,$FA,$AF,$DD,$70,$FA,$DD,$7E,$F9,$C9 ; 1D41 3E20BE20032B10FAAFDD70FADD7EF9C9
    DEFB $3E,$02,$DD,$AE,$F0,$DD,$77,$F0,$AF,$C9,$0E,$01,$18,$02,$0E,$02 ; 1D51 3E02DDAEF0DD77F0AFC90E0118020E02
    DEFB $DD,$7E,$EB,$A1,$C8,$79,$DD,$AE,$EA,$DD,$77,$EA,$AF,$C9,$DD,$6E ; 1D61 DD7EEBA1C879DDAEEADD77EAAFC9DD6E
    DEFB $FC,$DD,$66,$FD,$7D,$B4,$C8,$E9,$CD,$38,$1E,$DD,$CB,$F0,$76,$C0 ; 1D71 FCDD66FD7DB4C8E9CD381EDDCBF076C0
    DEFB $AF,$C9,$CD,$0A,$1E,$18,$F4,$CD,$63,$1E,$18,$EF,$DD,$7E,$F4,$DD ; 1D81 AFC9CD0A1E18F4CD631E18EFDD7EF4DD
    DEFB $BE,$F3,$20,$08,$CD,$28,$1F,$3E,$20,$BE,$20,$11,$CD,$38,$1E,$30 ; 1D91 BEF32008CD281F3E20BE2011CD381E30
    DEFB $07,$3C,$DD,$CB,$F0,$76,$20,$17,$CD,$28,$1F,$3E,$20,$77,$CD,$F7 ; 1DA1 073CDDCBF0762017CD281F3E2077CDF7
    DEFB $1E,$0E,$0A,$D7,$CD,$33,$1E,$DD,$CB,$F0,$4E,$C8,$C3,$A0,$1E,$FE ; 1DB1 1E0E0AD7CD331EDDCBF04EC8C3A01EFE
    DEFB $28,$37,$C0,$DD,$46,$F8,$04,$05,$C8,$CD,$A9,$1D,$3E,$27,$37,$C9 ; 1DC1 2837C0DD46F80405C8CDA91D3E2737C9
    DEFB $CD,$F8,$1D,$C0,$DD,$7E,$F3,$DD,$96,$EE,$38,$2A,$DD,$77,$F3,$18 ; 1DD1 CDF81DC0DD7EF3DD96EE382ADD77F318
    DEFB $51,$CD,$F8,$1D,$C0,$DD,$7E,$F3,$DD,$86,$EE,$38,$19,$4F,$DD,$7E ; 1DE1 51CDF81DC0DD7EF3DD86EE38194FDD7E
    DEFB $F4,$B9,$38,$12,$79,$18,$E5,$47,$DD,$7E,$F7,$A7,$20,$08,$DD,$7E ; 1DF1 F4B938127918E547DD7EF7A72008DD7E
    DEFB $EF,$3D,$28,$02,$AF,$C9,$78,$A7,$C9,$DD,$7E,$F4,$DD,$4E,$F3,$0C ; 1E01 EF3D2802AFC978A7C9DD7EF4DD4EF30C
    DEFB $B9,$3E,$20,$D8,$DD,$7E,$F6,$B9,$30,$07,$DD,$CB,$F0,$46,$3E,$23 ; 1E11 B93E20D8DD7EF6B93007DDCBF0463E23
    DEFB $C0,$DD,$71,$F3,$DD,$7E,$F7,$DD,$86,$EE,$3D,$DD,$96,$F8,$B9,$3E ; 1E21 C0DD71F3DD7EF7DD86EE3DDD96F8B93E
    DEFB $26,$D8,$CD,$F7,$1E,$AF,$C9,$DD,$7E,$F3,$A7,$20,$04,$3E,$21,$37 ; 1E31 26D8CDF71EAFC9DD7EF3A720043E2137
    DEFB $C9,$3D,$DD,$BE,$F5,$30,$09,$DD,$CB,$F0,$46,$28,$03,$3E,$24,$C9 ; 1E41 C93DDDBEF53009DDCBF04628033E24C9
    DEFB $F5,$DD,$7E,$F7,$DD,$86,$F8,$47,$F1,$B8,$3E,$27,$DD,$35,$F3,$D8 ; 1E51 F5DD7EF7DD86F847F1B83E27DD35F3D8
    DEFB $18,$D0,$CD,$3D,$1D,$78,$A7,$C8,$05,$78,$DD,$BE,$F4,$30,$1E,$DD ; 1E61 18D0CD3D1D78A7C80578DDBEF4301EDD
    DEFB $CB,$F0,$46,$28,$05,$DD,$BE,$F6,$30,$17,$CD,$23,$1F,$5D,$54,$2B ; 1E71 CBF0462805DDBEF63017CD231F5D542B
    DEFB $CD,$96,$1E,$C8,$ED,$B8,$DD,$CB,$F0,$FE,$23,$18,$21,$3E,$29,$37 ; 1E81 CD961EC8EDB8DDCBF0FE2318213E2937
    DEFB $C9,$3E,$2A,$37,$C9,$DD,$7E,$F4,$DD,$96,$F3,$4F,$06,$00,$C9,$CD ; 1E91 C93E2A37C9DD7EF4DD96F34F0600C9CD
    DEFB $96,$1E,$C8,$CD,$28,$1F,$06,$00,$5D,$54,$23,$ED,$B0,$2B,$36,$20 ; 1EA1 961EC8CD281F06005D5423EDB02B3620
    DEFB $CD,$3A,$1F,$DD,$86,$F7,$DD,$96,$F3,$C8,$CD,$2C,$1F,$47,$DD,$7E ; 1EB1 CD3A1FDD86F7DD96F3C8CD2C1F47DD7E
    DEFB $F3,$F5,$E5,$CD,$F7,$1E,$E1,$7E,$0E,$0A,$D7,$23,$DD,$34,$F3,$10 ; 1EC1 F3F5E5CDF71EE17E0E0AD723DD34F310
    DEFB $F1,$F1,$DD,$77,$F3,$AF,$C9,$3E,$20,$DD,$CB,$F0,$AE,$A7,$C4,$E4 ; 1ED1 F1F1DD77F3AFC93E20DDCBF0AEA7C4E4
    DEFB $1E,$18,$CD,$5F,$CD,$96,$1E,$7B,$CD,$28,$1F,$42,$77,$0C,$0D,$C8 ; 1EE1 1E18CD5FCD961E7BCD281F42770C0DC8
    DEFB $5D,$54,$13,$ED,$B0,$C9,$F5,$DD,$7E,$F3,$DD,$96,$F7,$26,$00,$DD ; 1EF1 5D5413EDB0C9F5DD7EF3DD96F72600DD
    DEFB $6E,$EE,$BD,$38,$04,$95,$24,$18,$F9,$DD,$6E,$EC,$85,$6F,$DD,$7E ; 1F01 6EEEBD3804952418F9DD6EEC856FDD7E
    DEFB $ED,$84,$67,$0E,$0C,$D7,$F1,$C9,$DD,$46,$FA,$04,$05,$28,$0F,$05 ; 1F11 ED84670E0CD7F1C9DD46FA0405280F05
    DEFB $18,$0C,$DD,$46,$F4,$18,$07,$DD,$CB,$F0,$FE,$DD,$46,$F3,$DD,$6E ; 1F21 180CDD46F41807DDCBF0FEDD46F3DD6E
    DEFB $F1,$DD,$66,$F2,$58,$16,$00,$19,$C9,$AF,$DD,$46,$EF,$DD,$86,$EE ; 1F31 F1DD66F258160019C9AFDD46EFDD86EE
    DEFB $10,$FB,$C9,$37,$3E,$8C,$C9,$1D,$28,$1C,$1D,$28,$3C,$1D,$28,$11 ; 1F41 10FBC9373E8CC91D281C1D283C1D2811
    DEFB $4F,$5E,$23,$56,$23,$7E,$FE,$FF,$28,$E9,$B8,$23,$20,$F6,$46,$79 ; 1F51 4F5E2356237EFEFF28E9B82320F64679
    DEFB $EB,$CD,$8A,$1F,$D9,$D8,$E5,$67,$2E,$00,$17,$30,$0C,$DD,$7E,$07 ; 1F61 EBCD8A1FD9D8E5672E0017300CDD7E07
    DEFB $90,$38,$06,$CB,$74,$28,$01,$1F,$6F,$7C,$E6,$3F,$67,$0E,$6B,$D7 ; 1F71 903806CB7428011F6F7CE63F670E6BD7
    DEFB $E1,$0E,$0A,$7E,$D7,$23,$10,$FB,$C9,$F5,$5D,$54,$7E,$23,$FE,$0D ; 1F81 E10E0A7ED72310FBC9F55D547E23FE0D
    DEFB $28,$09,$FE,$03,$20,$F6,$F1,$3E,$8D,$37,$C9,$10,$ED,$F1,$B7,$ED ; 1F91 2809FE0320F6F13E8D37C910EDF1B7ED
    DEFB $52,$45,$05,$EB,$D9,$C9,$0E,$0A,$7E,$FE,$0D,$C8,$D7,$23,$18,$F8 ; 1FA1 524505EBD9C90E0A7EFE0DC8D72318F8
    DEFB $21,$D4,$F7,$D9,$C9,$DD,$7E,$01,$84,$67,$DD,$7E,$06,$85,$6F,$22 ; 1FB1 21D4F7D9C9DD7E018467DD7E06856F22
    DEFB $4B,$FE,$44,$4D,$CD,$47,$FE,$D9,$ED,$53,$4D,$FE,$D9,$C9,$E5,$D9 ; 1FC1 4BFE444DCD47FED9ED534DFED9C9E5D9
    DEFB $E1,$47,$08,$7E,$FE,$FF,$28,$08,$B8,$28,$05,$23,$23,$23,$18,$F3 ; 1FD1 E147087EFEFF2808B8280523232318F3
    DEFB $23,$4E,$23,$46,$C5,$D9,$08,$C9,$50,$14,$DD,$5E,$07,$DD,$4E,$06 ; 1FE1 234E2346C5D908C95014DD5E07DD4E06
    DEFB $80,$DD,$86,$01,$47,$18,$16,$DD,$E5,$E1,$11,$08,$00,$19,$DD,$56 ; 1FF1 80DD8601471816DDE5E111080019DD56
    DEFB $02,$15,$DD,$5E,$07,$DD,$7E,$01,$82,$47,$DD,$4E,$06,$C5,$15,$C1 ; 2001 0215DD5E07DD7E018247DD4E06C515C1
    DEFB $C8,$CD,$49,$20,$C5,$43,$7E,$FE,$03,$28,$1C,$FE,$0D,$28,$0E,$CD ; 2011 C8CD4920C5437EFE03281CFE0D280ECD
    DEFB $41,$FE,$23,$10,$F1,$7E,$FE,$0D,$20,$E4,$23,$18,$E1,$3E,$20,$CD ; 2021 41FE2310F17EFE0D20E42318E13E20CD
    DEFB $41,$FE,$10,$F9,$23,$18,$D7,$3E,$20,$CD,$41,$FE,$10,$F9,$15,$C1 ; 2031 41FE10F92318D73E20CD41FE10F915C1
    DEFB $C8,$CD,$49,$20,$C5,$43,$18,$EF,$7A,$C5,$D9,$C1,$90,$ED,$44,$47 ; 2041 C8CD4920C54318EF7AC5D9C190ED4447
    DEFB $C3,$47,$FE,$3A,$5C,$FE,$07,$D2,$31,$33,$CD,$53,$36,$D8,$24,$13 ; 2051 C347FE3A5CFE07D23133CD5336D82413
    DEFB $10,$F8,$C9,$E5,$21,$54,$20,$18,$0A ; 2061 10F8C9E5215420180A
    PUSH HL                                  ; 206A E5
    LD HL,$34A3                              ; 206B 21A334
    JR $207F                                 ; 206E 180F
; API entries $2C
    PUSH HL                                  ; 2070 E5
    LD HL,$3331                              ; 2071 213133
    CALL $2EA8                               ; 2074 CDA82E
    JR NC,$2084                              ; 2077 300B
    POP HL                                   ; 2079 E1
    RET                                      ; 207A C9
; API entries $2B
    PUSH HL                                  ; 207B E5
    LD HL,$3325                              ; 207C 212533
    CALL $2E99                               ; 207F CD992E
    JR C,$2079                               ; 2082 38F5
    LD ($20B4),HL                            ; 2084 22B420
    POP HL                                   ; 2087 E1
    CALL $333D                               ; 2088 CD3D33
    XOR A                                    ; 208B AF
    OR B                                     ; 208C B0
    RET Z                                    ; 208D C8
    PUSH DE                                  ; 208E D5
    EX DE,HL                                 ; 208F EB
    LD C,B                                   ; 2090 48
    LD B,$00                                 ; 2091 0600
    ADD HL,BC                                ; 2093 09
    EX DE,HL                                 ; 2094 EB
    DEC DE                                   ; 2095 1B
    CALL $293A                               ; 2096 CD3A29
    POP DE                                   ; 2099 D1
    RET C                                    ; 209A D8
    LD ($20BD),DE                            ; 209B ED53BD20
    LD B,C                                   ; 209F 41
    PUSH BC                                  ; 20A0 C5
    CALL $294A                               ; 20A1 CD4A29
    SUB C                                    ; 20A4 91
    POP BC                                   ; 20A5 C1
    LD B,A                                   ; 20A6 47
    LD A,C                                   ; 20A7 79
    SUB B                                    ; 20A8 90
    JR C,$20AE                               ; 20A9 3803
    LD C,A                                   ; 20AB 4F
    JR $20B1                                 ; 20AC 1803
    LD B,C                                   ; 20AE 41
    LD C,$00                                 ; 20AF 0E00
    PUSH HL                                  ; 20B1 E5
    PUSH BC                                  ; 20B2 C5
    CALL $3331                               ; 20B3 CD3133
    POP BC                                   ; 20B6 C1
    POP HL                                   ; 20B7 E1
    RET C                                    ; 20B8 D8
    XOR A                                    ; 20B9 AF
    OR C                                     ; 20BA B1
    RET Z                                    ; 20BB C8
    LD DE,$0000                              ; 20BC 110000
    INC H                                    ; 20BF 24
    INC DE                                   ; 20C0 13
    DJNZ $20BF                               ; 20C1 10FC
    JR $209B                                 ; 20C3 18D6
; API entries $2A
    CALL $2EA8                               ; 20C5 CDA82E
    RET C                                    ; 20C8 D8
    EX AF,AF'                                ; 20C9 08
    PUSH HL                                  ; 20CA E5
    LD A,$EB                                 ; 20CB 3EEB
    LD HL,$2064                              ; 20CD 216420
    JR $20DC                                 ; 20D0 180A
; API entries $29
    CALL $2E99                               ; 20D2 CD992E
    RET C                                    ; 20D5 D8
    EX AF,AF'                                ; 20D6 08
    PUSH HL                                  ; 20D7 E5
    XOR A                                    ; 20D8 AF
    LD HL,$206A                              ; 20D9 216A20
    LD ($212D),A                             ; 20DC 322D21
    LD ($215D),A                             ; 20DF 325D21
    LD ($214B),HL                            ; 20E2 224B21
    POP HL                                   ; 20E5 E1
    EX AF,AF'                                ; 20E6 08
    EX DE,HL                                 ; 20E7 EB
    LD B,E                                   ; 20E8 43
    LD E,D                                   ; 20E9 5A
    LD D,A                                   ; 20EA 57
    CALL $2168                               ; 20EB CD6821
    RET C                                    ; 20EE D8
    LD A,L                                   ; 20EF 7D
    OR H                                     ; 20F0 B4
    LD A,$AA                                 ; 20F1 3EAA
    SCF                                      ; 20F3 37
    RET Z                                    ; 20F4 C8
    LD ($2113),IX                            ; 20F5 DD221321
    XOR A                                    ; 20F9 AF
    OR B                                     ; 20FA B0
    JR Z,$2141                               ; 20FB 2844
    LD ($211C),HL                            ; 20FD 221C21
    PUSH DE                                  ; 2100 D5
    PUSH BC                                  ; 2101 C5
    CALL $2E4C                               ; 2102 CD4C2E
    POP BC                                   ; 2105 C1
    POP DE                                   ; 2106 D1
    RET C                                    ; 2107 D8
    LD C,B                                   ; 2108 48
    PUSH DE                                  ; 2109 D5
    LD B,$00                                 ; 210A 0600
    ADD HL,BC                                ; 210C 09
    LD A,C                                   ; 210D 79
    CPL                                      ; 210E 2F
    INC A                                    ; 210F 3C
    LD C,A                                   ; 2110 4F
    PUSH HL                                  ; 2111 E5
    LD HL,$0000                              ; 2112 210000
    LD D,H                                   ; 2115 54
    LD E,L                                   ; 2116 5D
    ADD HL,BC                                ; 2117 09
    LD ($2113),HL                            ; 2118 221321
    LD HL,$0000                              ; 211B 210000
    SBC HL,BC                                ; 211E ED42
    JR NC,$2129                              ; 2120 3007
    LD BC,($211C)                            ; 2122 ED4B1C21
    LD HL,$0000                              ; 2126 210000
    LD ($211C),HL                            ; 2129 221C21
    POP HL                                   ; 212C E1
    NOP                                      ; 212D 00
    LDIR                                     ; 212E EDB0
    POP DE                                   ; 2130 D1
    LD A,($212D)                             ; 2131 3A2D21
    AND A                                    ; 2134 A7
    JR Z,$213D                               ; 2135 2806
    PUSH DE                                  ; 2137 D5
    CALL $3679                               ; 2138 CD7936
    POP DE                                   ; 213B D1
    RET C                                    ; 213C D8
    INC DE                                   ; 213D 13
    LD HL,($211C)                            ; 213E 2A1C21
    LD B,H                                   ; 2141 44
    LD C,L                                   ; 2142 4D
    XOR A                                    ; 2143 AF
    OR B                                     ; 2144 B0
    LD HL,($2113)                            ; 2145 2A1321
    JR Z,$2152                               ; 2148 2808
    CALL $206A                               ; 214A CD6A20
    RET C                                    ; 214D D8
    INC H                                    ; 214E 24
    INC DE                                   ; 214F 13
    DJNZ $214E                               ; 2150 10FC
    XOR A                                    ; 2152 AF
    OR C                                     ; 2153 B1
    RET Z                                    ; 2154 C8
    PUSH HL                                  ; 2155 E5
    PUSH BC                                  ; 2156 C5
    CALL $2E4C                               ; 2157 CD4C2E
    POP BC                                   ; 215A C1
    POP DE                                   ; 215B D1
    RET C                                    ; 215C D8
    NOP                                      ; 215D 00
    LDIR                                     ; 215E EDB0
    LD A,($215D)                             ; 2160 3A5D21
    AND A                                    ; 2163 A7
    RET Z                                    ; 2164 C8
    JP $3679                                 ; 2165 C37936
    CALL $333D                               ; 2168 CD3D33
    XOR A                                    ; 216B AF
    PUSH DE                                  ; 216C D5
    LD D,E                                   ; 216D 53
    LD E,B                                   ; 216E 58
    ADD HL,DE                                ; 216F 19
    EX DE,HL                                 ; 2170 EB
    LD HL,($FC6F)                            ; 2171 2A6FFC
    EXX                                      ; 2174 D9
    POP DE                                   ; 2175 D1
    LD E,D                                   ; 2176 5A
    LD D,A                                   ; 2177 57
    LD H,A                                   ; 2178 67
    LD L,A                                   ; 2179 6F
    ADC HL,DE                                ; 217A ED5A
    EX DE,HL                                 ; 217C EB
    LD HL,($FC71)                            ; 217D 2A71FC
    LD H,A                                   ; 2180 67
    EXX                                      ; 2181 D9
    SBC HL,DE                                ; 2182 ED52
    EXX                                      ; 2184 D9
    SBC HL,DE                                ; 2185 ED52
    EXX                                      ; 2187 D9
    LD A,$64                                 ; 2188 3E64
    RET                                      ; 218A C9
    DEFB $65,$78,$74,$70,$72,$69,$6E,$74,$74,$78,$74,$0D,$65,$78,$74,$76 ; 218B 6578747072696E747478740D65787476
    DEFB $69,$65,$77,$2E,$74,$78,$74,$0D,$00,$00,$00,$00,$00,$00,$00,$00 ; 219B 6965772E7478740D0000000000000000
    DEFB $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$D5,$CD,$23,$3D,$D1,$3A ; 21AB 00000000000000000000D5CD233DD13A
    DEFB $03,$F4,$C9,$AF,$DD,$E5,$DD,$21,$8B,$FB,$D7,$DD,$E1,$C9,$3E,$13 ; 21BB 03F4C9AFDDE5DD218BFBD7DDE1C93E13
    DEFB $0E,$6A,$D7,$11,$AC,$F3,$7E,$12,$FE,$0D,$28,$04,$13,$23,$18,$F6 ; 21CB 0E6AD711ACF37E12FE0D2804132318F6
    DEFB $21,$A4,$F3,$C9,$11,$CB,$FA,$AF,$32,$BE,$FA,$0E,$0F,$7E,$2B,$41 ; 21DB 21A4F3C911CBFAAF32BEFA0E0F7E2B41
    DEFB $FE,$0D,$28,$15,$FE,$5C,$28,$11,$FE,$20,$28,$0D,$23,$FE,$2A,$28 ; 21EB FE0D2815FE5C2811FE20280D23FE2A28
    DEFB $12,$FE,$2E,$20,$08,$CB,$61,$20,$17,$3E,$20,$18,$0B,$06,$08,$FE ; 21FB 12FE2E2008CB6120173E20180B0608FE
    DEFB $3F,$20,$05,$3E,$FF,$32,$BE,$FA,$12,$13,$05,$0D,$CB,$58,$20,$F8 ; 220B 3F20053EFF32BEFA1213050DCB5820F8
    DEFB $23,$CB,$59,$20,$C8,$CB,$61,$0E,$1A,$28,$C2,$3A,$BE,$FA,$B7,$C8 ; 221B 23CB5920C8CB610E1A28C23ABEFAB7C8
    DEFB $37,$C9,$CD,$40,$22,$E1,$D8,$C0,$E5,$AF,$DD,$21,$C2,$FA,$0E,$37 ; 222B 37C9CD4022E1D8C0E5AFDD21C2FA0E37
    DEFB $D7,$D8,$F6,$FF,$C9,$E5,$2A,$C0,$FA,$22,$EE,$FA,$CD,$B6,$28,$E1 ; 223B D7D8F6FFC9E52AC0FA22EEFACDB628E1
    DEFB $D8,$C0,$11,$CB,$FA,$01,$0B,$00,$ED,$B0,$7E,$CB,$6F,$C0,$21,$C2 ; 224B D8C011CBFA010B00EDB07ECB6FC021C2
    DEFB $FA,$11,$C8,$FA,$0E,$03,$ED,$B0,$50,$58,$ED,$53,$D7,$FA,$0E,$2D ; 225B FA11C8FA0E03EDB05058ED53D7FA0E2D
    DEFB $D7,$D8,$D9,$EB,$0E,$00,$1A,$FE,$20,$20,$05,$CD,$C2,$22,$18,$F7 ; 226B D7D8D9EB0E001AFE202005CDC22218F7
    DEFB $21,$D3,$FA,$06,$03,$BE,$20,$2E,$10,$26,$CD,$C2,$22,$FE,$3A,$20 ; 227B 21D3FA0603BE202E1026CDC222FE3A20
    DEFB $25,$21,$F3,$FA,$CD,$C2,$22,$FE,$20,$28,$F9,$06,$6E,$77,$CD,$BF ; 228B 2521F3FACDC222FE2028F9066E77CDBF
    DEFB $22,$23,$20,$F9,$2B,$11,$C6,$FA,$01,$11,$00,$EB,$ED,$B0,$AF,$C9 ; 229B 222320F92B11C6FA011100EBEDB0AFC9
    DEFB $CD,$C2,$22,$23,$18,$CF,$CD,$BF,$22,$20,$FB,$CD,$C2,$22,$FE,$03 ; 22AB CDC2222318CFCDBF2220FBCDC222FE03
    DEFB $28,$20,$18,$B3,$FE,$0D,$C8,$13,$0D,$1A,$C0,$E5,$C5,$ED,$5B,$D7 ; 22BB 282018B3FE0DC8130D1AC0E5C5ED5BD7
    DEFB $FA,$13,$ED,$53,$D7,$FA,$0E,$2D,$D7,$D9,$C1,$EB,$E1,$38,$05,$1A ; 22CB FA13ED53D7FA0E2DD7D9C1EBE138051A
    DEFB $0E,$00,$B7,$C9,$E1,$C9,$0E,$35,$D7,$D9,$2B,$7E,$32,$C5,$FA,$D9 ; 22DB 0E00B7C9E1C90E35D7D92B7E32C5FAD9
    DEFB $C9,$CD,$E4,$28,$D8,$AF,$B7,$20,$03,$11,$DB,$FA,$ED,$53,$C0,$FA ; 22EB C9CDE428D8AFB7200311DBFAED53C0FA
    DEFB $CD,$E1,$22,$CD,$C6,$23,$38,$44,$CC,$15,$25,$38,$3F,$CD,$89,$23 ; 22FB CDE122CDC6233844CC1525383FCD8923
    DEFB $20,$79,$21,$B5,$FA,$11,$D3,$FA,$06,$03,$1A,$BE,$20,$6A,$23,$13 ; 230B 207921B5FA11D3FA06031ABE206A2313
    DEFB $10,$F8,$0E,$35,$D7,$D9,$01,$1A,$00,$09,$5E,$23,$56,$ED,$53,$73 ; 231B 10F80E35D7D9011A00095E2356ED5373
    DEFB $FB,$01,$F4,$FF,$09,$56,$2B,$5E,$2B,$46,$2B,$6E,$60,$E5,$DD,$E1 ; 232B FB01F4FF09562B5E2B462B6E60E5DDE1
    DEFB $19,$D5,$ED,$5B,$71,$FE,$EB,$ED,$52,$3E,$82,$D1,$38,$3D,$AF,$67 ; 233B 19D5ED5B71FEEBED523E82D1383DAF67
    DEFB $6F,$0E,$29,$D7,$38,$35,$DD,$E5,$DD,$21,$EA,$FA,$AF,$0E,$36,$D7 ; 234B 6F0E29D73835DDE5DD21EAFAAF0E36D7
    DEFB $CD,$34,$22,$E1,$D8,$3A,$E8,$FA,$1F,$30,$1A,$DD,$2A,$73,$FB,$06 ; 235B CD3422E1D83AE8FA1F301ADD2A73FB06
    DEFB $00,$E5,$4E,$DD,$09,$23,$1B,$7A,$B3,$20,$F7,$DD,$E5,$D1,$7A,$B3 ; 236B 00E54EDD09231B7AB320F7DDE5D17AB3
    DEFB $3E,$FA,$37,$E1,$C0,$C3,$6E,$26,$CD,$22,$25,$CD,$99,$28,$21,$F3 ; 237B 3EFA37E1C0C36E26CD2225CD992821F3
    DEFB $FA,$36,$0D,$C9,$CD,$E1,$22,$CD,$10,$25,$CD,$00,$25,$2A,$EE,$FA ; 238B FA360DC9CDE122CD1025CD00252AEEFA
    DEFB $AF,$CD,$EC,$23,$38,$03,$CC,$15,$25,$18,$E0,$7E,$FE,$20,$23,$28 ; 239B AFCDEC233803CC152518E07EFE202328
    DEFB $FA,$2B,$C9,$23,$11,$C8,$FA,$01,$0E,$00,$ED,$B0,$CD,$34,$22,$D8 ; 23AB FA2BC92311C8FA010E00EDB0CD3422D8
    DEFB $E5,$21,$CB,$FA,$0E,$25,$D7,$E1,$D8,$AF,$C9,$E5,$CD,$10,$25,$CD ; 23BB E521CBFA0E25D7E1D8AFC9E5CD1025CD
    DEFB $00,$25,$3A,$F3,$FA,$E1,$FE,$0D,$CC,$2D,$22,$21,$F3,$FA,$CD,$A6 ; 23CB 00253AF3FAE1FE0DCC2D2221F3FACDA6
    DEFB $23,$FE,$40,$CA,$4B,$26,$FE,$3B,$CA,$DD,$22,$FE,$2A,$28,$F9,$3E ; 23DB 23FE40CA4B26FE3BCADD22FE2A28F93E
    DEFB $04,$22,$D9,$FA,$32,$D7,$FA,$CD,$A6,$23,$FE,$0D,$28,$EA,$FE,$2F ; 23EB 0422D9FA32D7FACDA623FE0D28EAFE2F
    DEFB $28,$2D,$FE,$08,$28,$AD,$23,$7E,$2B,$FE,$3A,$7E,$20,$49,$E5,$CD ; 23FB 282DFE0828AD237E2BFE3A7E2049E5CD
    DEFB $34,$28,$E1,$20,$42,$47,$7B,$B7,$20,$35,$78,$BA,$28,$31,$D9,$21 ; 240B 3428E12042477BB7203578BA2831D921
    DEFB $D7,$FA,$7E,$EE,$80,$77,$D9,$07,$38,$20,$3E,$53,$E5,$18,$E0,$3A ; 241B D7FA7EEE8077D90738203E53E518E03A
    DEFB $D7,$FA,$CB,$57,$20,$27,$CB,$EF,$32,$D7,$FA,$22,$D3,$FA,$23,$7E ; 242B D7FACB572027CBEF32D7FA22D3FA237E
    DEFB $32,$D5,$FA,$CD,$18,$25,$C8,$23,$18,$F9,$CD,$E4,$24,$38,$CF,$E5 ; 243B 32D5FACD1825C82318F9CDE42438CFE5
    DEFB $CD,$F7,$24,$E1,$D8,$23,$23,$7E,$FE,$5C,$20,$01,$23,$CD,$DF,$21 ; 244B CDF724E1D823237EFE5C200123CDDF21
    DEFB $E5,$3A,$D7,$FA,$CB,$57,$28,$1A,$7E,$FE,$0D,$28,$04,$FE,$20,$20 ; 245B E53AD7FACB57281A7EFE0D2804FE2020
    DEFB $11,$11,$B5,$FA,$21,$D3,$FA,$3E,$20,$BE,$20,$06,$EB,$01,$03,$00 ; 246B 1111B5FA21D3FA3E20BE2006EB010300
    DEFB $ED,$B0,$21,$CB,$FA,$0E,$25,$D7,$E1,$38,$12,$CB,$6F,$C8,$E5,$CD ; 247B EDB021CBFA0E25D7E13812CB6FC8E5CD
    DEFB $FB,$24,$E1,$7E,$FE,$0D,$20,$BF,$CD,$DF,$21,$18,$06,$FE,$51,$28 ; 248B FB24E17EFE0D20BFCDDF211806FE5128
    DEFB $02,$37,$C9,$3A,$D7,$FA,$CB,$7F,$28,$20,$CB,$77,$20,$06,$2A,$D9 ; 249B 0237C93AD7FACB7F2820CB7720062AD9
    DEFB $FA,$C3,$F2,$23,$CD,$18,$25,$20,$0A,$21,$F3,$FA,$3E,$06,$CD,$EF ; 24AB FAC3F223CD1825200A21F3FA3E06CDEF
    DEFB $23,$D8,$C8,$3E,$80,$32,$D7,$FA,$18,$E4,$3A,$D7,$FA,$CB,$57,$C2 ; 24BB 23D8C83E8032D7FA18E43AD7FACB57C2
    DEFB $38,$27,$11,$CB,$FA,$1A,$FE,$20,$20,$08,$E5,$21,$B8,$FA,$CD,$E2 ; 24CB 382711CBFA1AFE202008E521B8FACDE2
    DEFB $21,$E1,$AF,$C9,$3E,$10,$32,$D7,$FA,$0E,$1C,$D7,$D8,$3A,$D7,$FA ; 24DB 21E1AFC93E1032D7FA0E1CD7D83AD7FA
    DEFB $0E,$0F,$E6,$10,$C4,$10,$00,$D8,$0E,$20,$D7,$C9,$CD,$E4,$24,$D8 ; 24EB 0E0FE610C41000D80E20D7C9CDE424D8
    DEFB $21,$D7,$FA,$CB,$C6,$21,$C8,$FA,$0E,$33,$D7,$77,$E5,$D9,$EB,$E1 ; 24FB 21D7FACBC621C8FA0E33D777E5D9EBE1
    DEFB $23,$73,$23,$72,$C9,$21,$C2,$FA,$18,$EE,$22,$EE,$FA,$7E,$FE,$20 ; 250B 23732372C921C2FA18EE22EEFA7EFE20
    DEFB $C8,$FE,$0D,$C8,$FE,$2F,$C8,$0E,$AF,$AF,$91,$C9,$14,$00,$43,$41 ; 251B C8FE0DC8FE2FC80EAFAF91C914004341
    DEFB $54,$0D,$4C,$5F,$53,$0D,$4C,$5F,$51,$0D,$4C,$5F,$54,$0D,$4F,$06 ; 252B 540D4C5F530D4C5F510D4C5F540D4F06
    DEFB $08,$7E,$FE,$21,$38,$58,$CD,$4D,$25,$D8,$06,$03,$CB,$69,$20,$15 ; 253B 087EFE213858CD4D25D80603CB692015
    DEFB $38,$4C,$7E,$FE,$21,$38,$0E,$C5,$E5,$CD,$77,$25,$E1,$C1,$D8,$77 ; 254B 384C7EFE21380EC5E5CD7725E1C1D877
    DEFB $23,$10,$EF,$AF,$C9,$36,$20,$23,$10,$FB,$AF,$C9,$23,$24,$2D,$26 ; 255B 2310EFAFC936202310FBAFC923242D26
    DEFB $5F,$60,$2B,$3D,$30,$3A,$41,$5B,$61,$7B,$80,$A0,$06,$08,$21,$67 ; 256B 5F602B3D303A415B617B80A006082167
    DEFB $25,$BE,$C8,$23,$10,$FB,$06,$04,$BE,$38,$13,$23,$BE,$38,$13,$23 ; 257B 25BEC82310FB0604BE381323BE381323
    DEFB $10,$F6,$FE,$B0,$38,$1B,$FE,$E0,$38,$04,$FE,$F0,$38,$0D,$3E,$1F ; 258B 10F6FEB0381BFEE03804FEF0380D3E1F
    DEFB $37,$C9,$FE,$61,$38,$11,$FE,$7B,$38,$07,$C9,$CB,$69,$28,$08,$D6 ; 259B 37C9FE613811FE7B3807C9CB692808D6
    DEFB $30,$CB,$69,$28,$02,$D6,$20,$A7,$C9,$14,$00,$72,$65,$73,$0D,$6B ; 25AB 30CB692802D620A7C914007265730D6B
    DEFB $65,$79,$0D,$74,$79,$70,$0D,$6C,$70,$72,$0D,$62,$6C,$6B,$0D,$D8 ; 25BB 65790D7479700D6C70720D626C6B0DD8
    DEFB $10,$E8,$08,$F0,$08,$F0,$08,$F8,$08,$62,$61,$74,$20,$2A,$EE,$FA ; 25CB 10E808F008F008F808626174202AEEFA
    DEFB $06,$80,$7E,$FE,$20,$20,$06,$23,$10,$F8,$F6,$FF,$C9,$FE,$21,$38 ; 25DB 06807EFE2020062310F8F6FFC9FE2138
    DEFB $F9,$0E,$FF,$11,$CB,$FA,$D5,$7E,$FE,$21,$30,$07,$22,$EE,$FA,$0C ; 25EB F90EFF11CBFAD57EFE21300722EEFA0C
    DEFB $21,$D4,$25,$C5,$CD,$E2,$21,$C1,$0C,$20,$03,$22,$EE,$FA,$21,$D3 ; 25FB 21D425C5CDE221C10C200322EEFA21D3
    DEFB $FA,$11,$B4,$25,$3E,$20,$BE,$3E,$00,$C4,$EF,$26,$D1,$C0,$32,$75 ; 260B FA11B4253E20BE3E00C4EF26D1C03275
    DEFB $FB,$87,$21,$CA,$25,$4F,$06,$00,$09,$7E,$23,$46,$EB,$4F,$C5,$E5 ; 261B FB8721CA254F0600097E2346EB4FC5E5
    DEFB $E5,$79,$0E,$16,$D7,$38,$5A,$D9,$D1,$E5,$01,$0A,$00,$09,$06,$08 ; 262B E5790E16D7385AD9D1E5010A00090608
    DEFB $1A,$BE,$20,$52,$23,$13,$10,$F8,$D9,$E1,$D1,$C1,$D8,$79,$D9,$C9 ; 263B 1ABE2052231310F8D9E1D1C1D879D9C9
    DEFB $23,$CD,$EC,$25,$CD,$89,$23,$E1,$D8,$C0,$3A,$75,$FB,$B7,$C0,$D9 ; 264B 23CDEC25CD8923E1D8C03A75FBB7C0D9
    DEFB $11,$04,$00,$19,$5E,$23,$66,$6B,$23,$23,$5E,$23,$56,$23,$7B,$B2 ; 265B 110400195E23666B23235E2356237BB2
    DEFB $28,$01,$EB,$D1,$D1,$C1,$DD,$E1,$E3,$F1,$33,$33,$33,$33,$33,$33 ; 266B 2801EBD1D1C1DDE1E3F1333333333333
    DEFB $F5,$AF,$C9,$FE,$D8,$38,$15,$FE,$E9,$30,$11,$0E,$16,$D7,$D8,$18 ; 267B F5AFC9FED83815FEE930110E16D7D818
    DEFB $CE,$FE,$7D,$37,$20,$B3,$E1,$E1,$C1,$0C,$10,$92,$3E,$25,$37,$C9 ; 268B CEFE7D3720B3E1E1C10C10923E2537C9
    DEFB $21,$CB,$FA,$11,$27,$25,$CD,$EF,$26,$C0,$B7,$28,$28,$47,$0E,$10 ; 269B 21CBFA112725CDEF26C0B72828470E10
    DEFB $D7,$C5,$D9,$C1,$2B,$10,$FD,$CD,$C0,$26,$D8,$E5,$CD,$34,$28,$E1 ; 26AB D7C5D9C12B10FDCDC026D8E5CD3428E1
    DEFB $20,$0D,$77,$AF,$C9,$E5,$CD,$C8,$28,$E1,$D8,$20,$02,$B7,$C0,$0E ; 26BB 200D77AFC9E5CDC828E1D82002B7C00E
    DEFB $B1,$D1,$C3,$24,$25,$CD,$C8,$28,$D8,$20,$F4,$B7,$20,$F1,$3D,$D9 ; 26CB B1D1C32425CDC828D820F4B720F13DD9
    DEFB $BE,$0E,$AF,$20,$EC,$2B,$11,$C5,$FA,$12,$1B,$01,$03,$00,$ED,$B8 ; 26DB BE0EAF20EC2B11C5FA121B010300EDB8
    DEFB $AF,$3E,$F3,$C9,$DD,$21,$01,$00,$3E,$20,$2B,$23,$BE,$28,$FC,$3E ; 26EB AF3EF3C9DD2101003E202B23BE28FC3E
    DEFB $40,$BE,$30,$2D,$08,$EB,$4E,$23,$46,$23,$1A,$08,$D5,$08,$ED,$A1 ; 26FB 40BE302D08EB4E2346231A08D508EDA1
    DEFB $E2,$2B,$27,$20,$0B,$13,$1A,$08,$BE,$38,$F2,$08,$FE,$41,$38,$14 ; 270B E22B27200B131A08BE38F208FE413814
    DEFB $DD,$23,$D1,$1A,$08,$BE,$ED,$A1,$E2,$2A,$27,$38,$F8,$18,$DD,$D5 ; 271B DD23D11A08BEEDA1E22A2738F818DDD5
    DEFB $D1,$F6,$FF,$C9,$DD,$45,$05,$EB,$F1,$AF,$78,$D9,$C9,$CB,$4F,$C0 ; 272B D1F6FFC9DD4505EBF1AF78D9C9CB4FC0
    DEFB $CB,$47,$20,$43,$CD,$15,$25,$C0,$D4,$99,$28,$D4,$9B,$26,$D8,$D1 ; 273B CB472043CD1525C0D49928D49B26D8D1
    DEFB $CA,$89,$23,$D5,$3A,$BF,$FA,$B7,$28,$2D,$0E,$16,$D7,$D9,$22,$BC ; 274B CA8923D53ABFFAB7282D0E16D7D922BC
    DEFB $FA,$3E,$40,$CD,$EC,$23,$D8,$22,$BC,$FA,$CD,$15,$25,$20,$0A,$21 ; 275B FA3E40CDEC23D822BCFACD1525200A21
    DEFB $F3,$FA,$3E,$06,$CD,$EC,$23,$D8,$C8,$2A,$BC,$FA,$7E,$23,$FE,$0D ; 276B F3FA3E06CDEC23D8C82ABCFA7E23FE0D
    DEFB $20,$FA,$7E,$FE,$03,$20,$DA,$C3,$22,$25,$0E,$16,$D7,$38,$19,$D9 ; 277B 20FA7EFE0320DAC322250E16D73819D9
    DEFB $11,$04,$00,$19,$46,$FE,$18,$38,$0F,$FE,$D8,$30,$0B,$0E,$17,$D7 ; 278B 1104001946FE18380FFED8300B0E17D7
    DEFB $78,$A7,$20,$E6,$32,$F2,$FA,$C9,$3E,$8A,$37,$C9,$E5,$2A,$BC,$FA ; 279B 78A720E632F2FAC93E8A37C9E52ABCFA
    DEFB $37,$ED,$52,$E1,$D0,$12,$1B,$C9,$F5,$0E,$33,$D7,$D9,$22,$76,$FB ; 27AB 37ED52E1D0121BC9F50E33D7D92276FB
    DEFB $D9,$F1,$B7,$4B,$42,$28,$05,$0E,$16,$D7,$D8,$D9,$0B,$22,$BC,$FA ; 27BB D9F1B74B4228050E16D7D8D90B22BCFA
    DEFB $09,$36,$5C,$22,$78,$FB,$2B,$EB,$D5,$0E,$35,$D7,$D9,$D1,$01,$20 ; 27CB 09365C2278FB2BEBD50E35D7D9D10120
    DEFB $00,$09,$7E,$3C,$28,$20,$0E,$08,$09,$41,$2B,$7E,$FE,$20,$C4,$A7 ; 27DB 00097E3C28200E0809412B7EFE20C4A7
    DEFB $27,$10,$F7,$3E,$5C,$CD,$A7,$27,$0E,$0C,$09,$D5,$5E,$23,$56,$0E ; 27EB 2710F73E5CCDA7270E0C09D55E23560E
    DEFB $21,$D7,$D1,$D8,$18,$D2,$13,$3E,$3A,$CD,$A7,$27,$0E,$33,$D7,$C6 ; 27FB 21D7D1D818D2133E3ACDA7270E33D7C6
    DEFB $41,$CD,$A7,$27,$2A,$78,$FB,$B7,$ED,$52,$4D,$44,$2A,$BC,$FA,$13 ; 280B 41CDA7272A78FBB7ED524D442ABCFA13
    DEFB $EB,$ED,$52,$19,$28,$0B,$ED,$B0,$ED,$52,$45,$EB,$36,$20,$23,$10 ; 281B EBED5219280BEDB0ED5245EB36202310
    DEFB $FB,$ED,$5B,$76,$FB,$0E,$21,$D7,$C9,$CB,$AF,$FE,$49,$30,$07,$D6 ; 282B FBED5B76FB0E21D7C9CBAFFE493007D6
    DEFB $41,$38,$0F,$4F,$18,$13,$FE,$51,$28,$14,$FE,$53,$28,$17,$FE,$54 ; 283B 41380F4F1813FE512814FE532817FE54
    DEFB $28,$03,$F6,$FF,$C9,$CD,$66,$28,$4D,$1E,$01,$AF,$79,$C9,$CD,$66 ; 284B 2803F6FFC9CD66284D1E01AF79C9CD66
    DEFB $28,$1E,$00,$18,$F6,$CD,$66,$28,$4A,$18,$EE,$0E,$10,$D7,$D9,$2B ; 285B 281E0018F6CD66284A18EE0E10D7D92B
    DEFB $56,$2B,$4E,$2B,$6E,$C9,$06,$08,$E5,$7E,$FE,$20,$28,$05,$12,$13 ; 286B 562B4E2B6EC90608E57EFE2028051213
    DEFB $23,$10,$F6,$3E,$2E,$12,$13,$E1,$01,$08,$00,$09,$01,$03,$00,$ED ; 287B 2310F63E2E1213E101080009010300ED
    DEFB $B0,$3E,$0D,$12,$D9,$AF,$C9,$CD,$8F,$23,$38,$02,$28,$09,$F5,$CD ; 288B B03E0D12D9AFC9CD8F2338022809F5CD
    DEFB $34,$22,$C1,$D8,$C5,$F1,$C9,$3A,$C8,$FA,$47,$0E,$1C,$D7,$38,$EE ; 289B 3422C1D8C5F1C93AC8FA470E1CD738EE
    DEFB $ED,$5B,$C9,$FA,$0E,$21,$D7,$38,$E5,$AF,$C9,$CD,$92,$28,$D8,$C0 ; 28AB ED5BC9FA0E21D738E5AFC9CD9228D8C0
    DEFB $21,$CB,$FA,$0E,$25,$D7,$38,$D6,$AF,$C9,$22,$EE,$FA,$CD,$92,$28 ; 28BB 21CBFA0E25D738D6AFC922EEFACD9228
    DEFB $D8,$20,$11,$AF,$21,$D7,$FA,$CB,$6E,$28,$09,$AF,$3A,$D5,$FA,$2A ; 28CB D82011AF21D7FACB6E2809AF3AD5FA2A
    DEFB $D3,$FA,$D9,$C9,$21,$CB,$FA,$D9,$C9,$11,$F3,$FA,$ED,$53,$EE,$FA ; 28DB D3FAD9C921CBFAD9C911F3FAED53EEFA
    DEFB $06,$80,$7E,$FE,$0D,$12,$C8,$13,$23,$10,$F7,$3E,$8B,$37,$C9,$21 ; 28EB 06807EFE0D12C8132310F73E8B37C921
    DEFB $F3,$FA,$11,$C2,$FA,$D9,$C9,$2A,$EE,$FA,$3E,$10,$CD,$EC,$23,$D8 ; 28FB F3FA11C2FAD9C92AEEFA3E10CDEC23D8
    DEFB $CC,$15,$25,$18,$BB                 ; 290B CC152518BB
    LD HL,($FC70)                            ; 2910 2A70FC
    LD A,($FC6F)                             ; 2913 3A6FFC
    OR A                                     ; 2916 B7
    RET Z                                    ; 2917 C8
    INC HL                                   ; 2918 23
    RET                                      ; 2919 C9
    LD BC,($FC5B)                            ; 291A ED4B5BFC
    LD A,B                                   ; 291E 78
    OR C                                     ; 291F B1
    LD A,$6B                                 ; 2920 3E6B
    SCF                                      ; 2922 37
    RET Z                                    ; 2923 C8
    LD A,C                                   ; 2924 79
    LD C,B                                   ; 2925 48
    LD B,$00                                 ; 2926 0600
    OR A                                     ; 2928 B7
    JR Z,$292C                               ; 2929 2801
    INC C                                    ; 292B 0C
    INC C                                    ; 292C 0C
    PUSH HL                                  ; 292D E5
    SBC HL,BC                                ; 292E ED42
    POP HL                                   ; 2930 E1
    LD A,$6C                                 ; 2931 3E6C
    RET                                      ; 2933 C9
    DEFB $C5,$CD,$86,$29,$C1,$C9             ; 2934 C5CD8629C1C9
    PUSH BC                                  ; 293A C5
    CALL $294A                               ; 293B CD4A29
    POP BC                                   ; 293E C1
    RET                                      ; 293F C9
    LD A,($FC5F)                             ; 2940 3A5FFC
    AND A                                    ; 2943 A7
    INC A                                    ; 2944 3C
    RET NZ                                   ; 2945 C0
    LD A,$6A                                 ; 2946 3E6A
    SCF                                      ; 2948 37
    RET                                      ; 2949 C9
    CALL $2940                               ; 294A CD4029
    RET C                                    ; 294D D8
    LD A,($FC6C)                             ; 294E 3A6CFC
    BIT 0,A                                  ; 2951 CB47
    JP Z,$2A8D                               ; 2953 CA8D2A
    BIT 6,A                                  ; 2956 CB77
    JR Z,$2972                               ; 2958 2818
    PUSH HL                                  ; 295A E5
    CALL $2910                               ; 295B CD1029
    DEC HL                                   ; 295E 2B
    SBC HL,DE                                ; 295F ED52
    JR C,$299D                               ; 2961 383A
    LD HL,($FC72)                            ; 2963 2A72FC
    CALL $291A                               ; 2966 CD1A29
    JR C,$2984                               ; 2969 3819
    ADD HL,DE                                ; 296B 19
    EX DE,HL                                 ; 296C EB
    POP HL                                   ; 296D E1
    XOR A                                    ; 296E AF
    LD C,A                                   ; 296F 4F
    CPL                                      ; 2970 2F
    RET                                      ; 2971 C9
    PUSH HL                                  ; 2972 E5
    PUSH DE                                  ; 2973 D5
    LD DE,($FC72)                            ; 2974 ED5B72FC
    LD H,D                                   ; 2978 62
    LD L,E                                   ; 2979 6B
    CALL $291A                               ; 297A CD1A29
    CALL NC,$3581                            ; 297D D48135
    POP DE                                   ; 2980 D1
    CALL NC,$29A8                            ; 2981 D4A829
    POP HL                                   ; 2984 E1
    RET                                      ; 2985 C9
    CALL $2B60                               ; 2986 CD602B
    JR Z,$29A0                               ; 2989 2815
    LD A,D                                   ; 298B 7A
    AND A                                    ; 298C A7
    JR NZ,$29C5                              ; 298D 2036
    PUSH HL                                  ; 298F E5
    LD HL,($FC8F)                            ; 2990 2A8FFC
    CALL $2C37                               ; 2993 CD372C
    DEC A                                    ; 2996 3D
    CP E                                     ; 2997 BB
    LD HL,($FC94)                            ; 2998 2A94FC
    JR NC,$2966                              ; 299B 30C9
    POP HL                                   ; 299D E1
    JR $29C5                                 ; 299E 1825
    PUSH HL                                  ; 29A0 E5
    PUSH DE                                  ; 29A1 D5
    LD DE,($FC92)                            ; 29A2 ED5B92FC
    JR $2978                                 ; 29A6 18D0
    PUSH HL                                  ; 29A8 E5
    EX DE,HL                                 ; 29A9 EB
    LD D,$00                                 ; 29AA 1600
    LD B,D                                   ; 29AC 42
    EXX                                      ; 29AD D9
    POP HL                                   ; 29AE E1
    CALL $29D5                               ; 29AF CDD529
    RET C                                    ; 29B2 D8
    INC HL                                   ; 29B3 23
    INC HL                                   ; 29B4 23
    INC HL                                   ; 29B5 23
    LD A,(HL)                                ; 29B6 7E
    AND A                                    ; 29B7 A7
    JR Z,$29DE                               ; 29B8 2824
    EXX                                      ; 29BA D9
    LD E,A                                   ; 29BB 5F
    LD C,L                                   ; 29BC 4D
    AND A                                    ; 29BD A7
    SBC HL,DE                                ; 29BE ED52
    JR C,$29C9                               ; 29C0 3807
    EXX                                      ; 29C2 D9
    DJNZ $29B3                               ; 29C3 10EE
    LD A,$65                                 ; 29C5 3E65
    SCF                                      ; 29C7 37
    RET                                      ; 29C8 C9
    EXX                                      ; 29C9 D9
    DEC HL                                   ; 29CA 2B
    LD D,(HL)                                ; 29CB 56
    DEC HL                                   ; 29CC 2B
    LD E,(HL)                                ; 29CD 5E
    PUSH DE                                  ; 29CE D5
    EXX                                      ; 29CF D9
    POP HL                                   ; 29D0 E1
    ADD HL,BC                                ; 29D1 09
    EX DE,HL                                 ; 29D2 EB
    AND A                                    ; 29D3 A7
    RET                                      ; 29D4 C9
    LD A,(HL)                                ; 29D5 7E
    AND A                                    ; 29D6 A7
    JR Z,$29DE                               ; 29D7 2805
    CP $56                                   ; 29D9 FE56
    CCF                                      ; 29DB 3F
    LD B,A                                   ; 29DC 47
    RET NC                                   ; 29DD D0
    LD A,$55                                 ; 29DE 3E55
    SCF                                      ; 29E0 37
    RET                                      ; 29E1 C9
    LD A,($FC5F)                             ; 29E2 3A5FFC
    LD HL,$FC96                              ; 29E5 2196FC
    CP (HL)                                  ; 29E8 BE
    CCF                                      ; 29E9 3F
    RET NC                                   ; 29EA D0
    LD A,$50                                 ; 29EB 3E50
    RET                                      ; 29ED C9
    CALL $29E2                               ; 29EE CDE229
    RET C                                    ; 29F1 D8
    AND $F8                                  ; 29F2 E6F8
    RRCA                                     ; 29F4 0F
    RRCA                                     ; 29F5 0F
    RRCA                                     ; 29F6 0F
    LD E,A                                   ; 29F7 5F
    LD D,$00                                 ; 29F8 1600
    CALL $2986                               ; 29FA CD8629
    RET C                                    ; 29FD D8
    JP $3581                                 ; 29FE C38135
    LD DE,($FC5D)                            ; 2A01 ED5B5DFC
    LD A,($FC5F)                             ; 2A05 3A5FFC
    AND $07                                  ; 2A08 E607
    LD B,$00                                 ; 2A0A 0600
    RRCA                                     ; 2A0C 0F
    RRCA                                     ; 2A0D 0F
    RRCA                                     ; 2A0E 0F
    LD C,A                                   ; 2A0F 4F
    ADD HL,BC                                ; 2A10 09
    LD C,$20                                 ; 2A11 0E20
    RET                                      ; 2A13 C9
    LD HL,$FC6C                              ; 2A14 216CFC
    SET 0,(HL)                               ; 2A17 CBC6
    XOR A                                    ; 2A19 AF
    LD ($FC71),A                             ; 2A1A 3271FC
    CALL $2B65                               ; 2A1D CD652B
    JR Z,$2A32                               ; 2A20 2810
    LD HL,($FC6F)                            ; 2A22 2A6FFC
    CALL $2C37                               ; 2A25 CD372C
    CALL NZ,$2FC6                            ; 2A28 C4C62F
    RET C                                    ; 2A2B D8
    LD ($FC72),BC                            ; 2A2C ED4372FC
    JR $2A74                                 ; 2A30 1842
    LD A,$01                                 ; 2A32 3E01
    CALL $2FC6                               ; 2A34 CDC62F
    RET C                                    ; 2A37 D8
    LD ($FC72),BC                            ; 2A38 ED4372FC
    LD D,B                                   ; 2A3C 50
    LD E,C                                   ; 2A3D 59
    CALL $3581                               ; 2A3E CD8135
    RET C                                    ; 2A41 D8
    LD BC,$00FF                              ; 2A42 01FF00
    CALL $3433                               ; 2A45 CD3334
    CALL $3679                               ; 2A48 CD7936
    RET C                                    ; 2A4B D8
    LD HL,($FC6F)                            ; 2A4C 2A6FFC
    CALL $2C37                               ; 2A4F CD372C
    JR Z,$2A74                               ; 2A52 2820
    LD ($FC99),A                             ; 2A54 3299FC
    CALL $2FC6                               ; 2A57 CDC62F
    RET C                                    ; 2A5A D8
    LD DE,($FC72)                            ; 2A5B ED5B72FC
    PUSH BC                                  ; 2A5F C5
    CALL $3581                               ; 2A60 CD8135
    POP BC                                   ; 2A63 C1
    RET C                                    ; 2A64 D8
    LD (HL),$01                              ; 2A65 3601
    INC HL                                   ; 2A67 23
    LD (HL),C                                ; 2A68 71
    INC HL                                   ; 2A69 23
    LD (HL),B                                ; 2A6A 70
    INC HL                                   ; 2A6B 23
    LD A,($FC99)                             ; 2A6C 3A99FC
    LD (HL),A                                ; 2A6F 77
    CALL $3679                               ; 2A70 CD7936
    RET C                                    ; 2A73 D8
    CALL $29EE                               ; 2A74 CDEE29
    RET C                                    ; 2A77 D8
    CALL $2A01                               ; 2A78 CD012A
    EX DE,HL                                 ; 2A7B EB
    LD HL,$FC61                              ; 2A7C 2161FC
    LDIR                                     ; 2A7F EDB0
    CALL $3679                               ; 2A81 CD7936
    RET C                                    ; 2A84 D8
    LD A,($FC5F)                             ; 2A85 3A5FFC
    LD ($FC60),A                             ; 2A88 3260FC
    XOR A                                    ; 2A8B AF
    RET                                      ; 2A8C C9
    LD A,$58                                 ; 2A8D 3E58
    SCF                                      ; 2A8F 37
    RET                                      ; 2A90 C9
    LD HL,$FC6C                              ; 2A91 216CFC
    BIT 0,(HL)                               ; 2A94 CB46
    JR Z,$2A8D                               ; 2A96 28F5
    BIT 7,(HL)                               ; 2A98 CB7E
    LD A,$59                                 ; 2A9A 3E59
    JR NZ,$2A8F                              ; 2A9C 20F1
    RES 0,(HL)                               ; 2A9E CB86
    CALL $2A74                               ; 2AA0 CD742A
    RET C                                    ; 2AA3 D8
    LD DE,($FC72)                            ; 2AA4 ED5B72FC
    CALL $2B65                               ; 2AA8 CD652B
    JR Z,$2AD0                               ; 2AAB 2823
    CALL $2910                               ; 2AAD CD1029
    LD A,H                                   ; 2AB0 7C
    OR A                                     ; 2AB1 B7
    JR Z,$2AC7                               ; 2AB2 2813
    ADD A,A                                  ; 2AB4 87
    LD B,A                                   ; 2AB5 47
    PUSH BC                                  ; 2AB6 C5
    PUSH DE                                  ; 2AB7 D5
    LD A,$80                                 ; 2AB8 3E80
    CALL $309A                               ; 2ABA CD9A30
    POP DE                                   ; 2ABD D1
    POP BC                                   ; 2ABE C1
    RET C                                    ; 2ABF D8
    LD HL,$0080                              ; 2AC0 218000
    ADD HL,DE                                ; 2AC3 19
    EX DE,HL                                 ; 2AC4 EB
    DJNZ $2AB6                               ; 2AC5 10EF
    CALL $2910                               ; 2AC7 CD1029
    LD A,L                                   ; 2ACA 7D
    OR A                                     ; 2ACB B7
    RET Z                                    ; 2ACC C8
    JP $309A                                 ; 2ACD C39A30
    LD HL,$FC6F                              ; 2AD0 216FFC
    LD A,(HL)                                ; 2AD3 7E
    INC HL                                   ; 2AD4 23
    OR (HL)                                  ; 2AD5 B6
    INC HL                                   ; 2AD6 23
    OR (HL)                                  ; 2AD7 B6
    LD A,$01                                 ; 2AD8 3E01
    JP Z,$309A                               ; 2ADA CA9A30
    PUSH DE                                  ; 2ADD D5
    CALL $3581                               ; 2ADE CD8135
    POP DE                                   ; 2AE1 D1
    RET C                                    ; 2AE2 D8
    CALL $29D5                               ; 2AE3 CDD529
    RET C                                    ; 2AE6 D8
    INC B                                    ; 2AE7 04
    LD A,$01                                 ; 2AE8 3E01
    SBC HL,HL                                ; 2AEA ED62
    AND A                                    ; 2AEC A7
    JP Z,$29DE                               ; 2AED CADE29
    PUSH HL                                  ; 2AF0 E5
    CALL $2F51                               ; 2AF1 CD512F
    POP DE                                   ; 2AF4 D1
    RET C                                    ; 2AF5 D8
    ADD HL,DE                                ; 2AF6 19
    PUSH DE                                  ; 2AF7 D5
    INC HL                                   ; 2AF8 23
    LD E,(HL)                                ; 2AF9 5E
    INC HL                                   ; 2AFA 23
    LD D,(HL)                                ; 2AFB 56
    INC HL                                   ; 2AFC 23
    LD A,(HL)                                ; 2AFD 7E
    POP HL                                   ; 2AFE E1
    INC HL                                   ; 2AFF 23
    INC HL                                   ; 2B00 23
    INC HL                                   ; 2B01 23
    DJNZ $2AEC                               ; 2B02 10E8
    RET                                      ; 2B04 C9
    LD ($FC5D),HL                            ; 2B05 225DFC
    LD A,$0E                                 ; 2B08 3E0E
    LD ($FC99),A                             ; 2B0A 3299FC
    OR A                                     ; 2B0D B7
    JR Z,$2B12                               ; 2B0E 2802
    LD A,$01                                 ; 2B10 3E01
    LD ($FC5F),A                             ; 2B12 325FFC
    CALL $29E2                               ; 2B15 CDE229
    INC A                                    ; 2B18 3C
    RET C                                    ; 2B19 D8
    CALL $29EE                               ; 2B1A CDEE29
    RET C                                    ; 2B1D D8
    PUSH HL                                  ; 2B1E E5
    CALL $2B35                               ; 2B1F CD352B
    POP HL                                   ; 2B22 E1
    JR NC,$2B2B                              ; 2B23 3006
    LD HL,$FC5F                              ; 2B25 215FFC
    INC (HL)                                 ; 2B28 34
    JR $2B15                                 ; 2B29 18EA
    CALL $2A01                               ; 2B2B CD012A
    LD DE,$FC61                              ; 2B2E 1161FC
    LDIR                                     ; 2B31 EDB0
    XOR A                                    ; 2B33 AF
    RET                                      ; 2B34 C9
    CALL $2A01                               ; 2B35 CD012A
    LD A,($FC99)                             ; 2B38 3A99FC
    BIT 1,A                                  ; 2B3B CB4F
    LD BC,$000B                              ; 2B3D 010B00
    JR NZ,$2B48                              ; 2B40 2006
    ADD HL,BC                                ; 2B42 09
    EX DE,HL                                 ; 2B43 EB
    ADD HL,BC                                ; 2B44 09
    EX DE,HL                                 ; 2B45 EB
    JR $2B51                                 ; 2B46 1809
    LD B,C                                   ; 2B48 41
    LD A,(DE)                                ; 2B49 1A
    CP (HL)                                  ; 2B4A BE
    JR NZ,$2B73                              ; 2B4B 2026
    INC HL                                   ; 2B4D 23
    INC DE                                   ; 2B4E 13
    DJNZ $2B49                               ; 2B4F 10F8
    LD A,($FC99)                             ; 2B51 3A99FC
    AND A                                    ; 2B54 A7
    BIT 2,A                                  ; 2B55 CB57
    RET Z                                    ; 2B57 C8
    LD C,(HL)                                ; 2B58 4E
    RRC C                                    ; 2B59 CB09
    BIT 3,A                                  ; 2B5B CB5F
    RET Z                                    ; 2B5D C8
    CCF                                      ; 2B5E 3F
    RET                                      ; 2B5F C9
    LD A,($FC8C)                             ; 2B60 3A8CFC
    JR $2B68                                 ; 2B63 1803
    LD A,($FC6C)                             ; 2B65 3A6CFC
    AND $40                                  ; 2B68 E640
    RET                                      ; 2B6A C9
; API entries $24
    CALL $2B05                               ; 2B6B CD052B
    JR NC,$2B75                              ; 2B6E 3005
    CP $51                                   ; 2B70 FE51
    RET Z                                    ; 2B72 C8
    SCF                                      ; 2B73 37
    RET                                      ; 2B74 C9
; API entries $3C
    CALL $2940                               ; 2B75 CD4029
    RET C                                    ; 2B78 D8
    LD A,($FC6C)                             ; 2B79 3A6CFC
    BIT 5,A                                  ; 2B7C CB6F
    LD A,$53                                 ; 2B7E 3E53
    SCF                                      ; 2B80 37
    RET NZ                                   ; 2B81 C0
    CALL $2A91                               ; 2B82 CD912A
    RET C                                    ; 2B85 D8
    LD HL,$FC97                              ; 2B86 2197FC
    DEC (HL)                                 ; 2B89 35
    LD DE,($FC94)                            ; 2B8A ED5B94FC
    CALL $3581                               ; 2B8E CD8135
    RET C                                    ; 2B91 D8
    EX DE,HL                                 ; 2B92 EB
    LD HL,$FC81                              ; 2B93 2181FC
    LD BC,$0018                              ; 2B96 011800
    LDIR                                     ; 2B99 EDB0
    JP $3679                                 ; 2B9B C37936
    DEFB $44,$53,$4B                         ; 2B9E 44534B
    SCF                                      ; 2BA1 37
    LD A,$57                                 ; 2BA2 3E57
    RET                                      ; 2BA4 C9
; API entries $20
    LD DE,$0000                              ; 2BA5 110000
    CALL $3581                               ; 2BA8 CD8135
    RET C                                    ; 2BAB D8
    LD BC,$000D                              ; 2BAC 010D00
    ADD HL,BC                                ; 2BAF 09
    LD B,$03                                 ; 2BB0 0603
    LD DE,$2B9E                              ; 2BB2 119E2B
    LD A,(DE)                                ; 2BB5 1A
    CP (HL)                                  ; 2BB6 BE
    JR NZ,$2BA1                              ; 2BB7 20E8
    INC DE                                   ; 2BB9 13
    INC HL                                   ; 2BBA 23
    DJNZ $2BB5                               ; 2BBB 10F8
    INC HL                                   ; 2BBD 23
    INC HL                                   ; 2BBE 23
    LD A,(HL)                                ; 2BBF 7E
    AND $07                                  ; 2BC0 E607
    JR NZ,$2BA1                              ; 2BC2 20DD
    LD E,(HL)                                ; 2BC4 5E
    INC HL                                   ; 2BC5 23
    LD D,(HL)                                ; 2BC6 56
    EX DE,HL                                 ; 2BC7 EB
    LD A,H                                   ; 2BC8 7C
    OR L                                     ; 2BC9 B5
    JR Z,$2BA1                               ; 2BCA 28D5
    PUSH HL                                  ; 2BCC E5
    CALL $2C3F                               ; 2BCD CD3F2C
    POP BC                                   ; 2BD0 C1
    LD (HL),C                                ; 2BD1 71
    INC HL                                   ; 2BD2 23
    LD (HL),B                                ; 2BD3 70
    EX DE,HL                                 ; 2BD4 EB
    INC HL                                   ; 2BD5 23
    LD E,(HL)                                ; 2BD6 5E
    INC HL                                   ; 2BD7 23
    LD D,(HL)                                ; 2BD8 56
    JR $2BDF                                 ; 2BD9 1804
    LD DE,($FC94)                            ; 2BDB ED5B94FC
; API entries $21
    CALL $2C3F                               ; 2BDF CD3F2C
    LD C,(HL)                                ; 2BE2 4E
    INC HL                                   ; 2BE3 23
    LD H,(HL)                                ; 2BE4 66
    LD L,C                                   ; 2BE5 69
    LD ($FC59),HL                            ; 2BE6 2259FC
    CALL $3140                               ; 2BE9 CD4031
    LD ($FC5B),HL                            ; 2BEC 225BFC
    LD HL,$FFFF                              ; 2BEF 21FFFF
    LD ($FC5F),HL                            ; 2BF2 225FFC
    PUSH DE                                  ; 2BF5 D5
    CALL $3581                               ; 2BF6 CD8135
    POP DE                                   ; 2BF9 D1
    RET C                                    ; 2BFA D8
    PUSH HL                                  ; 2BFB E5
    LD BC,$2C32                              ; 2BFC 01322C
    PUSH BC                                  ; 2BFF C5
    LD BC,$0008                              ; 2C00 010800
    ADD HL,BC                                ; 2C03 09
    LD B,$03                                 ; 2C04 0603
    LD C,B                                   ; 2C06 48
    LD A,$20                                 ; 2C07 3E20
    CP (HL)                                  ; 2C09 BE
    RET NZ                                   ; 2C0A C0
    INC HL                                   ; 2C0B 23
    DJNZ $2C09                               ; 2C0C 10FB
    LD A,(HL)                                ; 2C0E 7E
    CPL                                      ; 2C0F 2F
    AND $21                                  ; 2C10 E621
    RET NZ                                   ; 2C12 C0
    ADD HL,BC                                ; 2C13 09
    LD A,(HL)                                ; 2C14 7E
    AND $1F                                  ; 2C15 E61F
    RET NZ                                   ; 2C17 C0
    INC HL                                   ; 2C18 23
    LD A,(HL)                                ; 2C19 7E
    AND A                                    ; 2C1A A7
    RET Z                                    ; 2C1B C8
    CP $11                                   ; 2C1C FE11
    RET NC                                   ; 2C1E D0
    ADD HL,BC                                ; 2C1F 09
    INC HL                                   ; 2C20 23
    LD A,(HL)                                ; 2C21 7E
    INC HL                                   ; 2C22 23
    LD H,(HL)                                ; 2C23 66
    LD L,A                                   ; 2C24 6F
    SBC HL,DE                                ; 2C25 ED52
    RET NZ                                   ; 2C27 C0
    POP HL                                   ; 2C28 E1
    POP HL                                   ; 2C29 E1
    LD DE,$FC81                              ; 2C2A 1181FC
    LD C,$18                                 ; 2C2D 0E18
    LDIR                                     ; 2C2F EDB0
    RET                                      ; 2C31 C9
    DEFB $F1,$3E,$56,$37,$C9                 ; 2C32 F13E5637C9
    LD A,L                                   ; 2C37 7D
    OR A                                     ; 2C38 B7
    JR Z,$2C3C                               ; 2C39 2801
    INC H                                    ; 2C3B 24
    LD A,H                                   ; 2C3C 7C
    OR A                                     ; 2C3D B7
    RET                                      ; 2C3E C9
    LD A,($FE52)                             ; 2C3F 3A52FE
    AND $07                                  ; 2C42 E607
    RLCA                                     ; 2C44 07
    LD C,A                                   ; 2C45 4F
    LD B,$00                                 ; 2C46 0600
    LD HL,$FC49                              ; 2C48 2149FC
    ADD HL,BC                                ; 2C4B 09
    RET                                      ; 2C4C C9
    LD H,A                                   ; 2C4D 67
    LD L,$00                                 ; 2C4E 2E00
    LD A,($FC6C)                             ; 2C50 3A6CFC
    RLCA                                     ; 2C53 07
    RLCA                                     ; 2C54 07
    LD A,H                                   ; 2C55 7C
    RET NC                                   ; 2C56 D0
    POP HL                                   ; 2C57 E1
    LD A,$66                                 ; 2C58 3E66
    RET                                      ; 2C5A C9
; API entries $2F
    OR A                                     ; 2C5B B7
    JR Z,$2C89                               ; 2C5C 282B
    CALL $2C4D                               ; 2C5E CD4D2C
    PUSH HL                                  ; 2C61 E5
    CALL $2F65                               ; 2C62 CD652F
    POP BC                                   ; 2C65 C1
    RET C                                    ; 2C66 D8
    SCF                                      ; 2C67 37
    LD HL,($FC6F)                            ; 2C68 2A6FFC
    LD A,($FC71)                             ; 2C6B 3A71FC
    JR C,$2C77                               ; 2C6E 3807
    SBC HL,BC                                ; 2C70 ED42
    JR NC,$2C7B                              ; 2C72 3007
    DEC A                                    ; 2C74 3D
    JR $2C7B                                 ; 2C75 1804
    ADD HL,BC                                ; 2C77 09
    JR NC,$2C7B                              ; 2C78 3001
    INC A                                    ; 2C7A 3C
    LD ($FC6F),HL                            ; 2C7B 226FFC
    LD ($FC71),A                             ; 2C7E 3271FC
    JP $2A74                                 ; 2C81 C3742A
    LD B,D                                   ; 2C84 42
    LD C,E                                   ; 2C85 4B
    LD A,D                                   ; 2C86 7A
    OR E                                     ; 2C87 B3
    RET NZ                                   ; 2C88 C0
    LD A,$67                                 ; 2C89 3E67
    SCF                                      ; 2C8B 37
    RET                                      ; 2C8C C9
; API entries $30
    OR A                                     ; 2C8D B7
    JR Z,$2C89                               ; 2C8E 28F9
    CALL $2C4D                               ; 2C90 CD4D2C
    PUSH HL                                  ; 2C93 E5
    CALL $2EB4                               ; 2C94 CDB42E
    POP BC                                   ; 2C97 C1
    RET C                                    ; 2C98 D8
    JR $2C68                                 ; 2C99 18CD
; API entries $31
    CALL $2C84                               ; 2C9B CD842C
    RET C                                    ; 2C9E D8
    LD A,E                                   ; 2C9F 7B
    OR A                                     ; 2CA0 B7
    JR Z,$2CAF                               ; 2CA1 280C
    LD A,($FC6F)                             ; 2CA3 3A6FFC
    OR A                                     ; 2CA6 B7
    JR Z,$2CAE                               ; 2CA7 2805
    ADD A,E                                  ; 2CA9 83
    JR NC,$2CAF                              ; 2CAA 3003
    JR Z,$2CAF                               ; 2CAC 2801
    INC D                                    ; 2CAE 14
    LD A,D                                   ; 2CAF 7A
    OR A                                     ; 2CB0 B7
    JR Z,$2C67                               ; 2CB1 28B4
    CALL $2C4D                               ; 2CB3 CD4D2C
    LD A,D                                   ; 2CB6 7A
    LD DE,$FFFF                              ; 2CB7 11FFFF
    PUSH BC                                  ; 2CBA C5
    JR $2C62                                 ; 2CBB 18A5
    LD A,$68                                 ; 2CBD 3E68
    SCF                                      ; 2CBF 37
    RET                                      ; 2CC0 C9
; API entries $32
    CALL $2C84                               ; 2CC1 CD842C
    RET C                                    ; 2CC4 D8
    LD HL,($FC6F)                            ; 2CC5 2A6FFC
    SBC HL,DE                                ; 2CC8 ED52
    JR NC,$2CD2                              ; 2CCA 3006
    LD A,($FC71)                             ; 2CCC 3A71FC
    OR A                                     ; 2CCF B7
    JR Z,$2CBD                               ; 2CD0 28EB
    ADD HL,DE                                ; 2CD2 19
    LD A,L                                   ; 2CD3 7D
    OR A                                     ; 2CD4 B7
    JR Z,$2CDD                               ; 2CD5 2806
    SUB E                                    ; 2CD7 93
    JR C,$2CDC                               ; 2CD8 3802
    JR NZ,$2CDD                              ; 2CDA 2001
    INC D                                    ; 2CDC 14
    PUSH BC                                  ; 2CDD C5
    LD A,D                                   ; 2CDE 7A
    OR A                                     ; 2CDF B7
    JR Z,$2C97                               ; 2CE0 28B5
    LD C,A                                   ; 2CE2 4F
    LD B,$00                                 ; 2CE3 0600
    LD HL,($FC70)                            ; 2CE5 2A70FC
    LD A,($FC6F)                             ; 2CE8 3A6FFC
    OR A                                     ; 2CEB B7
    JR Z,$2CEF                               ; 2CEC 2801
    INC HL                                   ; 2CEE 23
    SBC HL,BC                                ; 2CEF ED42
    EX DE,HL                                 ; 2CF1 EB
    CALL $2B65                               ; 2CF2 CD652B
    LD A,H                                   ; 2CF5 7C
    JR NZ,$2CFD                              ; 2CF6 2005
    CALL $2EB4                               ; 2CF8 CDB42E
    JR $2C97                                 ; 2CFB 189A
    LD HL,($FC72)                            ; 2CFD 2A72FC
    ADD HL,DE                                ; 2D00 19
    EX DE,HL                                 ; 2D01 EB
    CALL $309A                               ; 2D02 CD9A30
    JR $2C97                                 ; 2D05 1890
; API entries $23
    CALL $2B05                               ; 2D07 CD052B
    JR NC,$2D12                              ; 2D0A 3006
    CP $51                                   ; 2D0C FE51
    JR Z,$2D16                               ; 2D0E 2806
    SCF                                      ; 2D10 37
    RET                                      ; 2D11 C9
    LD A,$52                                 ; 2D12 3E52
    SCF                                      ; 2D14 37
    RET                                      ; 2D15 C9
    LD A,$04                                 ; 2D16 3E04
    CALL $2B0A                               ; 2D18 CD0A2B
    JR NC,$2D54                              ; 2D1B 3037
    CP $51                                   ; 2D1D FE51
    SCF                                      ; 2D1F 37
    RET NZ                                   ; 2D20 C0
    LD HL,($FC8F)                            ; 2D21 2A8FFC
    CALL $313D                               ; 2D24 CD3D31
    LD A,($FC96)                             ; 2D27 3A96FC
    CP L                                     ; 2D2A BD
    JR C,$2D4C                               ; 2D2B 381F
    INC A                                    ; 2D2D 3C
    RLCA                                     ; 2D2E 07
    LD A,$54                                 ; 2D2F 3E54
    RET C                                    ; 2D31 D8
    XOR A                                    ; 2D32 AF
    CALL $2B0A                               ; 2D33 CD0A2B
    RET C                                    ; 2D36 D8
    LD DE,$0020                              ; 2D37 112000
    CALL $2C9B                               ; 2D3A CD9B2C
    JR NC,$2D47                              ; 2D3D 3008
    CP $66                                   ; 2D3F FE66
    SCF                                      ; 2D41 37
    RET NZ                                   ; 2D42 C0
    LD A,$69                                 ; 2D43 3E69
    SCF                                      ; 2D45 37
    RET                                      ; 2D46 C9
    RET C                                    ; 2D47 D8
    CALL $2BDB                               ; 2D48 CDDB2B
    RET C                                    ; 2D4B D8
    LD HL,$FC96                              ; 2D4C 2196FC
    LD A,(HL)                                ; 2D4F 7E
    INC (HL)                                 ; 2D50 34
    LD ($FC5F),A                             ; 2D51 325FFC
    LD HL,($FC5D)                            ; 2D54 2A5DFC
    LD DE,$FC61                              ; 2D57 1161FC
    LD BC,$0020                              ; 2D5A 012000
    LDIR                                     ; 2D5D EDB0
    CALL $2A14                               ; 2D5F CD142A
    RET C                                    ; 2D62 D8
    LD HL,$FC97                              ; 2D63 2197FC
    INC (HL)                                 ; 2D66 34
    CALL $2B8A                               ; 2D67 CD8A2B
    LD HL,$FC61                              ; 2D6A 2161FC
    EXX                                      ; 2D6D D9
    RET                                      ; 2D6E C9
; API entries $39
    LD C,A                                   ; 2D6F 4F
    EX DE,HL                                 ; 2D70 EB
    OR A                                     ; 2D71 B7
    SBC HL,DE                                ; 2D72 ED52
    EX DE,HL                                 ; 2D74 EB
    ADD HL,DE                                ; 2D75 19
    EX DE,HL                                 ; 2D76 EB
    PUSH BC                                  ; 2D77 C5
    EX (SP),HL                               ; 2D78 E3
    POP BC                                   ; 2D79 C1
    ADD HL,DE                                ; 2D7A 19
    DEC HL                                   ; 2D7B 2B
    LD D,(HL)                                ; 2D7C 56
    DEC HL                                   ; 2D7D 2B
    LD E,(HL)                                ; 2D7E 5E
    INC DE                                   ; 2D7F 13
    LD A,D                                   ; 2D80 7A
    OR E                                     ; 2D81 B3
    RET Z                                    ; 2D82 C8
    PUSH HL                                  ; 2D83 E5
    PUSH DE                                  ; 2D84 D5
    DEC DE                                   ; 2D85 1B
    EX DE,HL                                 ; 2D86 EB
    ADD HL,BC                                ; 2D87 09
    EX DE,HL                                 ; 2D88 EB
    LD (HL),E                                ; 2D89 73
    INC HL                                   ; 2D8A 23
    LD (HL),D                                ; 2D8B 72
    POP HL                                   ; 2D8C E1
    ADD HL,BC                                ; 2D8D 09
    LD E,(HL)                                ; 2D8E 5E
    INC HL                                   ; 2D8F 23
    LD D,(HL)                                ; 2D90 56
    DEC HL                                   ; 2D91 2B
    EX DE,HL                                 ; 2D92 EB
    ADD HL,BC                                ; 2D93 09
    EX DE,HL                                 ; 2D94 EB
    LD (HL),E                                ; 2D95 73
    INC HL                                   ; 2D96 23
    LD (HL),D                                ; 2D97 72
    POP HL                                   ; 2D98 E1
    JR $2D7B                                 ; 2D99 18E0
; API entries $36
    AND A                                    ; 2D9B A7
    CALL NZ,$335B                            ; 2D9C C45B33
    RET C                                    ; 2D9F D8
    LD A,($FE52)                             ; 2DA0 3A52FE
    LD (IX+$00),A                            ; 2DA3 DD7700
    LD DE,($FC94)                            ; 2DA6 ED5B94FC
    LD (IX+$01),E                            ; 2DAA DD7301
    LD (IX+$02),D                            ; 2DAD DD7202
    LD B,A                                   ; 2DB0 47
    LD A,($FC60)                             ; 2DB1 3A60FC
    LD (IX+$03),A                            ; 2DB4 DD7703
    PUSH IX                                  ; 2DB7 DDE5
    POP HL                                   ; 2DB9 E1
    LD A,(IX-$03)                            ; 2DBA DD7EFD
    EXX                                      ; 2DBD D9
    RET                                      ; 2DBE C9
; API entries $37
    AND A                                    ; 2DBF A7
    CALL NZ,$335B                            ; 2DC0 C45B33
    RET C                                    ; 2DC3 D8
    LD B,(IX+$00)                            ; 2DC4 DD4600
    PUSH IX                                  ; 2DC7 DDE5
    CALL $31EC                               ; 2DC9 CDEC31
    POP IX                                   ; 2DCC DDE1
    RET C                                    ; 2DCE D8
    LD E,(IX+$01)                            ; 2DCF DD5E01
    LD D,(IX+$02)                            ; 2DD2 DD5602
    PUSH IX                                  ; 2DD5 DDE5
    CALL $2BDF                               ; 2DD7 CDDF2B
    POP IX                                   ; 2DDA DDE1
    RET C                                    ; 2DDC D8
    LD A,(IX+$03)                            ; 2DDD DD7E03
    CP $FF                                   ; 2DE0 FEFF
    JR Z,$2DB7                               ; 2DE2 28D3
    PUSH IX                                  ; 2DE4 DDE5
    CALL $2E21                               ; 2DE6 CD212E
    POP IX                                   ; 2DE9 DDE1
    RET C                                    ; 2DEB D8
    JR $2DB7                                 ; 2DEC 18C9
; API entries $33
    LD BC,($FC8D)                            ; 2DEE ED4B8DFC
    LD DE,($FC96)                            ; 2DF2 ED5B96FC
    LD A,($FC98)                             ; 2DF6 3A98FC
    LD D,A                                   ; 2DF9 57
    LD HL,($FC94)                            ; 2DFA 2A94FC
    LD A,($FE52)                             ; 2DFD 3A52FE
    EXX                                      ; 2E00 D9
    RET                                      ; 2E01 C9
; API entries $3B
    LD ($FC5D),HL                            ; 2E02 225DFC
    JP $2D16                                 ; 2E05 C3162D
; API entries $38
    CALL $2FC6                               ; 2E08 CDC62F
    EXX                                      ; 2E0B D9
    RET                                      ; 2E0C C9
; API entries $35
    LD HL,$FC61                              ; 2E0D 2161FC
    EXX                                      ; 2E10 D9
    XOR A                                    ; 2E11 AF
    RET                                      ; 2E12 C9
; API entries $3D
    CALL $294A                               ; 2E13 CD4A29
    RET C                                    ; 2E16 D8
    JP $356B                                 ; 2E17 C36B35
; API entries $3E
    CALL $294A                               ; 2E1A CD4A29
    RET C                                    ; 2E1D D8
    JP $3653                                 ; 2E1E C35336
; API entries $26
    LD E,A                                   ; 2E21 5F
    PUSH DE                                  ; 2E22 D5
    CALL $2E56                               ; 2E23 CD562E
    POP DE                                   ; 2E26 D1
    RET C                                    ; 2E27 D8
    LD A,E                                   ; 2E28 7B
    EXX                                      ; 2E29 D9
    LD BC,$0020                              ; 2E2A 012000
    LD DE,$FC5F                              ; 2E2D 115FFC
    LD (DE),A                                ; 2E30 12
    INC DE                                   ; 2E31 13
    LD (DE),A                                ; 2E32 12
    INC DE                                   ; 2E33 13
    PUSH DE                                  ; 2E34 D5
    LDIR                                     ; 2E35 EDB0
    POP HL                                   ; 2E37 E1
    EXX                                      ; 2E38 D9
    RET                                      ; 2E39 C9
; API entries $2D
    CALL $2E4C                               ; 2E3A CD4C2E
    PUSH IX                                  ; 2E3D DDE5
    POP DE                                   ; 2E3F D1
    EXX                                      ; 2E40 D9
    RET                                      ; 2E41 C9
; API entries $2E
    CALL $2EA8                               ; 2E42 CDA82E
    RET C                                    ; 2E45 D8
    PUSH DE                                  ; 2E46 D5
    POP IX                                   ; 2E47 DDE1
    JP $3679                                 ; 2E49 C37936
    CALL $2E99                               ; 2E4C CD992E
    CALL NC,$294A                            ; 2E4F D44A29
    RET C                                    ; 2E52 D8
    JP $3581                                 ; 2E53 C38135
; API entries $27
    LD A,E                                   ; 2E56 7B
    CALL $29E5                               ; 2E57 CDE529
    RET C                                    ; 2E5A D8
    LD D,$00                                 ; 2E5B 1600
    PUSH DE                                  ; 2E5D D5
    CALL $29F2                               ; 2E5E CDF229
    POP BC                                   ; 2E61 C1
    RET C                                    ; 2E62 D8
    LD A,C                                   ; 2E63 79
    AND $07                                  ; 2E64 E607
    RRCA                                     ; 2E66 0F
    RRCA                                     ; 2E67 0F
    RRCA                                     ; 2E68 0F
    LD C,A                                   ; 2E69 4F
    ADD HL,BC                                ; 2E6A 09
    EXX                                      ; 2E6B D9
    XOR A                                    ; 2E6C AF
    RET                                      ; 2E6D C9
; API entries $28
    LD A,($FC60)                             ; 2E6E 3A60FC
    LD ($FC5F),A                             ; 2E71 325FFC
    JP $2A74                                 ; 2E74 C3742A
; API entries $34
    CALL $2B05                               ; 2E77 CD052B
    RET C                                    ; 2E7A D8
    LD HL,$FC5F                              ; 2E7B 215FFC
    LD A,(HL)                                ; 2E7E 7E
    INC HL                                   ; 2E7F 23
    LD (HL),A                                ; 2E80 77
    INC HL                                   ; 2E81 23
    EXX                                      ; 2E82 D9
    RET                                      ; 2E83 C9
; API entries $25
    CALL $2E77                               ; 2E84 CD772E
    RET C                                    ; 2E87 D8
    LD A,($FC6C)                             ; 2E88 3A6CFC
    BIT 5,A                                  ; 2E8B CB6F
    RET Z                                    ; 2E8D C8
    LD DE,($FC74)                            ; 2E8E ED5B74FC
    CALL $2BDF                               ; 2E92 CDDF2B
    RET C                                    ; 2E95 D8
    LD A,$21                                 ; 2E96 3E21
    RET                                      ; 2E98 C9
    EX AF,AF'                                ; 2E99 08
    LD A,($FC6C)                             ; 2E9A 3A6CFC
    BIT 2,A                                  ; 2E9D CB57
    JR Z,$2EA5                               ; 2E9F 2804
    LD A,$AB                                 ; 2EA1 3EAB
    SCF                                      ; 2EA3 37
    RET                                      ; 2EA4 C9
    EX AF,AF'                                ; 2EA5 08
    AND A                                    ; 2EA6 A7
    RET                                      ; 2EA7 C9
    EX AF,AF'                                ; 2EA8 08
    LD A,($FC6C)                             ; 2EA9 3A6CFC
    BIT 3,A                                  ; 2EAC CB5F
    JR Z,$2EA5                               ; 2EAE 28F5
    LD A,$AC                                 ; 2EB0 3EAC
    SCF                                      ; 2EB2 37
    RET                                      ; 2EB3 C9
    LD ($FDD9),SP                            ; 2EB4 ED73D9FD
    LD HL,$30D1                              ; 2EB8 21D130
    PUSH HL                                  ; 2EBB E5
    PUSH DE                                  ; 2EBC D5
    PUSH AF                                  ; 2EBD F5
    CALL $2F55                               ; 2EBE CD552F
    LD ($FDD7),HL                            ; 2EC1 22D7FD
    POP AF                                   ; 2EC4 F1
    POP DE                                   ; 2EC5 D1
    CALL $2FAC                               ; 2EC6 CDAC2F
    RET NC                                   ; 2EC9 D0
    LD B,A                                   ; 2ECA 47
    INC L                                    ; 2ECB 2C
    LD A,C                                   ; 2ECC 79
    SUB L                                    ; 2ECD 95
    LD (DE),A                                ; 2ECE 12
    EX DE,HL                                 ; 2ECF EB
    LD C,E                                   ; 2ED0 4B
    CALL $2FA2                               ; 2ED1 CDA22F
    EX AF,AF'                                ; 2ED4 08
    SUB C                                    ; 2ED5 91
    JR C,$2EEC                               ; 2ED6 3814
    CALL $2EFA                               ; 2ED8 CDFA2E
    INC HL                                   ; 2EDB 23
    LD E,(HL)                                ; 2EDC 5E
    INC HL                                   ; 2EDD 23
    LD D,(HL)                                ; 2EDE 56
    INC HL                                   ; 2EDF 23
    LD C,(HL)                                ; 2EE0 4E
    SUB C                                    ; 2EE1 91
    JR C,$2EE9                               ; 2EE2 3805
    LD (HL),$00                              ; 2EE4 3600
    DJNZ $2ED8                               ; 2EE6 10F0
    XOR A                                    ; 2EE8 AF
    DEC HL                                   ; 2EE9 2B
    DEC HL                                   ; 2EEA 2B
    OR A                                     ; 2EEB B7
    PUSH DE                                  ; 2EEC D5
    PUSH AF                                  ; 2EED F5
    ADD A,C                                  ; 2EEE 81
    LD C,A                                   ; 2EEF 4F
    ADD A,E                                  ; 2EF0 83
    LD E,A                                   ; 2EF1 5F
    JR NC,$2EF5                              ; 2EF2 3001
    INC D                                    ; 2EF4 14
    POP AF                                   ; 2EF5 F1
    CALL $2F1F                               ; 2EF6 CD1F2F
    POP DE                                   ; 2EF9 D1
    INC C                                    ; 2EFA 0C
    DEC C                                    ; 2EFB 0D
    RET Z                                    ; 2EFC C8
    PUSH AF                                  ; 2EFD F5
    PUSH BC                                  ; 2EFE C5
    PUSH HL                                  ; 2EFF E5
    LD A,C                                   ; 2F00 79
    PUSH AF                                  ; 2F01 F5
    PUSH DE                                  ; 2F02 D5
    CALL $2F9C                               ; 2F03 CD9C2F
    POP DE                                   ; 2F06 D1
    POP AF                                   ; 2F07 F1
    CALL NZ,$30A4                            ; 2F08 C4A430
    JR C,$2F5F                               ; 2F0B 3852
    CALL $2F55                               ; 2F0D CD552F
    LD DE,($FDD7)                            ; 2F10 ED5BD7FD
    LD ($FDD7),HL                            ; 2F14 22D7FD
    SBC HL,DE                                ; 2F17 ED52
    POP DE                                   ; 2F19 D1
    ADD HL,DE                                ; 2F1A 19
    POP BC                                   ; 2F1B C1
    POP AF                                   ; 2F1C F1
    OR A                                     ; 2F1D B7
    RET                                      ; 2F1E C9
    PUSH BC                                  ; 2F1F C5
    JR NC,$2F48                              ; 2F20 3026
    PUSH AF                                  ; 2F22 F5
    PUSH DE                                  ; 2F23 D5
    LD DE,($FDD7)                            ; 2F24 ED5BD7FD
    LD A,(DE)                                ; 2F28 1A
    CP $54                                   ; 2F29 FE54
    LD A,$5E                                 ; 2F2B 3E5E
    JR NC,$2F5F                              ; 2F2D 3030
    LD A,(DE)                                ; 2F2F 1A
    INC A                                    ; 2F30 3C
    LD (DE),A                                ; 2F31 12
    DEC B                                    ; 2F32 05
    JR Z,$2F45                               ; 2F33 2810
    LD A,B                                   ; 2F35 78
    ADD A,A                                  ; 2F36 87
    ADD A,B                                  ; 2F37 80
    LD B,$00                                 ; 2F38 0600
    LD C,A                                   ; 2F3A 4F
    LD D,H                                   ; 2F3B 54
    LD E,L                                   ; 2F3C 5D
    INC HL                                   ; 2F3D 23
    INC HL                                   ; 2F3E 23
    INC HL                                   ; 2F3F 23
    ADD HL,BC                                ; 2F40 09
    EX DE,HL                                 ; 2F41 EB
    ADD HL,BC                                ; 2F42 09
    LDDR                                     ; 2F43 EDB8
    POP DE                                   ; 2F45 D1
    INC HL                                   ; 2F46 23
    POP AF                                   ; 2F47 F1
    NEG                                      ; 2F48 ED44
    LD (HL),E                                ; 2F4A 73
    INC HL                                   ; 2F4B 23
    LD (HL),D                                ; 2F4C 72
    INC HL                                   ; 2F4D 23
    LD (HL),A                                ; 2F4E 77
    POP BC                                   ; 2F4F C1
    RET                                      ; 2F50 C9
    CALL $309A                               ; 2F51 CD9A30
    RET C                                    ; 2F54 D8
    PUSH BC                                  ; 2F55 C5
    LD DE,($FC72)                            ; 2F56 ED5B72FC
    CALL $3581                               ; 2F5A CD8135
    POP BC                                   ; 2F5D C1
    RET NC                                   ; 2F5E D0
    SCF                                      ; 2F5F 37
    LD SP,($FDD9)                            ; 2F60 ED7BD9FD
    RET                                      ; 2F64 C9
    LD ($FDD9),SP                            ; 2F65 ED73D9FD
    LD HL,$30D1                              ; 2F69 21D130
    PUSH HL                                  ; 2F6C E5
    PUSH AF                                  ; 2F6D F5
    PUSH DE                                  ; 2F6E D5
    PUSH DE                                  ; 2F6F D5
    XOR A                                    ; 2F70 AF
    CALL $2EBC                               ; 2F71 CDBC2E
    POP DE                                   ; 2F74 D1
    CALL $2FAC                               ; 2F75 CDAC2F
    LD B,A                                   ; 2F78 47
    EX DE,HL                                 ; 2F79 EB
    POP DE                                   ; 2F7A D1
    JR NC,$2F80                              ; 2F7B 3003
    DEC HL                                   ; 2F7D 2B
    DEC HL                                   ; 2F7E 2B
    DEC HL                                   ; 2F7F 2B
    LD A,(HL)                                ; 2F80 7E
    CALL $2FA2                               ; 2F81 CDA22F
    POP AF                                   ; 2F84 F1
    PUSH AF                                  ; 2F85 F5
    PUSH BC                                  ; 2F86 C5
    DEC DE                                   ; 2F87 1B
    CALL $2FC9                               ; 2F88 CDC92F
    JR C,$2F5F                               ; 2F8B 38D2
    XOR A                                    ; 2F8D AF
    CALL $2EFD                               ; 2F8E CDFD2E
    LD D,B                                   ; 2F91 50
    LD E,C                                   ; 2F92 59
    POP BC                                   ; 2F93 C1
    POP AF                                   ; 2F94 F1
    NEG                                      ; 2F95 ED44
    INC B                                    ; 2F97 04
    SCF                                      ; 2F98 37
    CALL $2F1F                               ; 2F99 CD1F2F
    CALL $3137                               ; 2F9C CD3731
    RET NC                                   ; 2F9F D0
    JR $2F5F                                 ; 2FA0 18BD
    DEC HL                                   ; 2FA2 2B
    LD D,(HL)                                ; 2FA3 56
    DEC HL                                   ; 2FA4 2B
    ADD A,(HL)                               ; 2FA5 86
    LD E,A                                   ; 2FA6 5F
    INC HL                                   ; 2FA7 23
    INC HL                                   ; 2FA8 23
    RET NC                                   ; 2FA9 D0
    INC D                                    ; 2FAA 14
    RET                                      ; 2FAB C9
    EX AF,AF'                                ; 2FAC 08
    OR A                                     ; 2FAD B7
    SBC HL,HL                                ; 2FAE ED62
    LD B,H                                   ; 2FB0 44
    SCF                                      ; 2FB1 37
    SBC HL,DE                                ; 2FB2 ED52
    LD DE,($FDD7)                            ; 2FB4 ED5BD7FD
    LD A,(DE)                                ; 2FB8 1A
    OR A                                     ; 2FB9 B7
    RET Z                                    ; 2FBA C8
    INC DE                                   ; 2FBB 13
    INC DE                                   ; 2FBC 13
    INC DE                                   ; 2FBD 13
    EX DE,HL                                 ; 2FBE EB
    LD C,(HL)                                ; 2FBF 4E
    EX DE,HL                                 ; 2FC0 EB
    ADD HL,BC                                ; 2FC1 09
    RET C                                    ; 2FC2 D8
    DEC A                                    ; 2FC3 3D
    JR $2FBA                                 ; 2FC4 18F4
    LD DE,$0000                              ; 2FC6 110000
    OR A                                     ; 2FC9 B7
    JR Z,$3043                               ; 2FCA 2877
    PUSH AF                                  ; 2FCC F5
    PUSH DE                                  ; 2FCD D5
    PUSH HL                                  ; 2FCE E5
    LD H,A                                   ; 2FCF 67
    EX AF,AF'                                ; 2FD0 08
    LD A,H                                   ; 2FD1 7C
    LD ($FDDB),SP                            ; 2FD2 ED73DBFD
    LD L,$C9                                 ; 2FD6 2EC9
    PUSH HL                                  ; 2FD8 E5
    LD HL,$09CB                              ; 2FD9 21CB09
    LD BC,$00CE                              ; 2FDC 01CE00
    RRCA                                     ; 2FDF 0F
    RRCA                                     ; 2FE0 0F
    RRCA                                     ; 2FE1 0F
    JR $2FE6                                 ; 2FE2 1802
    PUSH BC                                  ; 2FE4 C5
    PUSH HL                                  ; 2FE5 E5
    SUB $20                                  ; 2FE6 D620
    JR NC,$2FE4                              ; 2FE8 30FA
    ADD A,$20                                ; 2FEA C620
    LD B,A                                   ; 2FEC 47
    PUSH BC                                  ; 2FED C5
    LD ($FDE2),SP                            ; 2FEE ED73E2FD
    EX AF,AF'                                ; 2FF2 08
    LD B,A                                   ; 2FF3 47
    CALL $3011                               ; 2FF4 CD1130
    LD DE,$0000                              ; 2FF7 110000
    CALL C,$3011                             ; 2FFA DC1130
    JR C,$3007                               ; 2FFD 3808
    SCF                                      ; 2FFF 37
    EX DE,HL                                 ; 3000 EB
    PUSH DE                                  ; 3001 D5
    LD A,B                                   ; 3002 78
    CALL $30A5                               ; 3003 CDA530
    POP BC                                   ; 3006 C1
    LD SP,($FDDB)                            ; 3007 ED7BDBFD
    POP HL                                   ; 300B E1
    POP DE                                   ; 300C D1
    JR C,$3040                               ; 300D 3831
    POP AF                                   ; 300F F1
    RET                                      ; 3010 C9
    CALL $3086                               ; 3011 CD8630
    RET C                                    ; 3014 D8
    CALL $3069                               ; 3015 CD6930
    CALL NC,$3047                            ; 3018 D44730
    JR $3022                                 ; 301B 1805
    POP AF                                   ; 301D F1
    LD B,A                                   ; 301E 47
    CALL $3069                               ; 301F CD6930
    RET C                                    ; 3022 D8
    LD A,(HL)                                ; 3023 7E
    AND C                                    ; 3024 A1
    JR NZ,$301F                              ; 3025 20F8
    PUSH BC                                  ; 3027 C5
    JR $3033                                 ; 3028 1809
    CALL $3047                               ; 302A CD4730
    JR C,$3040                               ; 302D 3811
    LD A,(HL)                                ; 302F 7E
    AND C                                    ; 3030 A1
    JR NZ,$301D                              ; 3031 20EA
    DJNZ $302A                               ; 3033 10F5
    EX DE,HL                                 ; 3035 EB
    ADD HL,HL                                ; 3036 29
    ADD HL,HL                                ; 3037 29
    ADD HL,HL                                ; 3038 29
    DEC HL                                   ; 3039 2B
    INC HL                                   ; 303A 23
    RLC C                                    ; 303B CB01
    JR NC,$303A                              ; 303D 30FB
    OR A                                     ; 303F B7
    POP BC                                   ; 3040 C1
    RET                                      ; 3041 C9
    INC A                                    ; 3042 3C
    ADD A,$A2                                ; 3043 C6A2
    SCF                                      ; 3045 37
    RET                                      ; 3046 C9
    RLC C                                    ; 3047 CB01
    RET NC                                   ; 3049 D0
    LD A,E                                   ; 304A 7B
    DEC E                                    ; 304B 1D
    OR A                                     ; 304C B7
    CALL Z,$3052                             ; 304D CC5230
    JR $307C                                 ; 3050 182A
    DEC D                                    ; 3052 15
    SCF                                      ; 3053 37
    RET M                                    ; 3054 F8
    DEC D                                    ; 3055 15
    INC D                                    ; 3056 14
    CALL $333D                               ; 3057 CD3D33
    LD E,D                                   ; 305A 5A
    LD D,$00                                 ; 305B 1600
    INC E                                    ; 305D 1C
    CALL $3581                               ; 305E CD8135
    LD ($FDDD),IX                            ; 3061 DD22DDFD
    LD ($FDDF),HL                            ; 3065 22DFFD
    RET                                      ; 3068 C9
    XOR A                                    ; 3069 AF
    CALL $FDE1                               ; 306A CDE1FD
    RET Z                                    ; 306D C8
    ADD A,E                                  ; 306E 83
    LD E,A                                   ; 306F 5F
    CALL C,$3056                             ; 3070 DC5630
    RET C                                    ; 3073 D8
    SCF                                      ; 3074 37
    LD HL,($FC5B)                            ; 3075 2A5BFC
    SBC HL,DE                                ; 3078 ED52
    LD A,$5C                                 ; 307A 3E5C
    RET C                                    ; 307C D8
    LD HL,($FDDF)                            ; 307D 2ADFFD
    LD A,D                                   ; 3080 7A
    LD D,$00                                 ; 3081 1600
    ADD HL,DE                                ; 3083 19
    LD D,A                                   ; 3084 57
    RET                                      ; 3085 C9
    LD A,$07                                 ; 3086 3E07
    AND E                                    ; 3088 A3
    LD C,$01                                 ; 3089 0E01
    INC A                                    ; 308B 3C
    RRC C                                    ; 308C CB09
    DEC A                                    ; 308E 3D
    JR NZ,$308C                              ; 308F 20FB
    EX DE,HL                                 ; 3091 EB
    CALL $3140                               ; 3092 CD4031
    EX DE,HL                                 ; 3095 EB
    DEC D                                    ; 3096 15
    SCF                                      ; 3097 37
    JR $3070                                 ; 3098 18D6
; API entries $3F
    LD ($FDD9),SP                            ; 309A ED73D9FD
    OR A                                     ; 309E B7
    JR Z,$3042                               ; 309F 28A1
    CALL $333D                               ; 30A1 CD3D33
    OR A                                     ; 30A4 B7
    LD B,A                                   ; 30A5 47
    SBC A,B                                  ; 30A6 98
    PUSH AF                                  ; 30A7 F5
    CALL $3086                               ; 30A8 CD8630
    JR C,$3040                               ; 30AB 3893
    JR $30B6                                 ; 30AD 1807
    RRC C                                    ; 30AF CB09
    CALL C,$30C8                             ; 30B1 DCC830
    JR C,$3040                               ; 30B4 388A
    POP AF                                   ; 30B6 F1
    PUSH AF                                  ; 30B7 F5
    XOR (HL)                                 ; 30B8 AE
    AND C                                    ; 30B9 A1
    XOR (HL)                                 ; 30BA AE
    LD (HL),A                                ; 30BB 77
    DJNZ $30AF                               ; 30BC 10F1
    POP AF                                   ; 30BE F1
    CALL $333D                               ; 30BF CD3D33
    LD IX,($FDDD)                            ; 30C2 DD2ADDFD
    JR $313A                                 ; 30C6 1872
    INC E                                    ; 30C8 1C
    JR NZ,$3074                              ; 30C9 20A9
    CALL $30BF                               ; 30CB CDBF30
    RET C                                    ; 30CE D8
    JR $3097                                 ; 30CF 18C6
    DEFB $2A,$D7,$FD,$7E,$F3,$F9,$33,$D9,$3C,$3D,$28,$55,$D1,$EB,$C1,$3B ; 30D1 2AD7FD7EF3F933D93C3D2855D1EBC13B
    DEFB $0C,$06,$00,$28,$F4,$3D,$28,$44,$0D,$28,$22,$D1,$09,$ED,$52,$20 ; 30E1 0C060028F43D28440D2822D109ED5220
    DEFB $EC,$39,$08,$7E,$81,$38,$07,$70,$3B,$4F,$C5,$08,$18,$29,$3C,$77 ; 30F1 EC39087E813807703B4FC50818293C77
    DEFB $EB,$05,$ED,$42,$E5,$48,$45,$33,$C5,$33,$08,$18,$CB,$21,$FD,$FF ; 3101 EB05ED42E5484533C5330818CB21FDFF
    DEFB $39,$54,$5D,$F9,$23,$23,$23,$4F,$08,$79,$87,$81,$4F,$ED,$B0,$08 ; 3111 39545DF92323234F087987814FEDB008
    DEFB $D9,$35,$BE,$D9,$30,$B2,$3B,$3B,$3B,$3C,$18,$AC,$0D,$20,$02,$D9 ; 3121 D935BED930B23B3B3B3C18AC0D2002D9
    DEFB $35,$ED,$7B,$D9,$FD,$FB             ; 3131 35ED7BD9FDFB
    CALL $2F55                               ; 3137 CD552F
    JP $3679                                 ; 313A C37936
    CALL $3143                               ; 313D CD4331
    CALL $3146                               ; 3140 CD4631
    CALL $3146                               ; 3143 CD4631
    SRL H                                    ; 3146 CB3C
    RR L                                     ; 3148 CB1D
    RET                                      ; 314A C9
    EXX                                      ; 314B D9
    CALL $333D                               ; 314C CD3D33
    PUSH BC                                  ; 314F C5
    EXX                                      ; 3150 D9
    POP BC                                   ; 3151 C1
    EX AF,AF'                                ; 3152 08
    LD A,$1F                                 ; 3153 3E1F
    AND C                                    ; 3155 A1
    LD B,A                                   ; 3156 47
    XOR C                                    ; 3157 A9
    RLCA                                     ; 3158 07
    RLCA                                     ; 3159 07
    RLCA                                     ; 315A 07
    LD C,A                                   ; 315B 4F
    LD A,B                                   ; 315C 78
    LD B,$00                                 ; 315D 0600
    LD HL,$FE74                              ; 315F 2174FE
    ADD HL,BC                                ; 3162 09
    ADD HL,BC                                ; 3163 09
    LD E,(HL)                                ; 3164 5E
    INC HL                                   ; 3165 23
    LD D,(HL)                                ; 3166 56
    EX DE,HL                                 ; 3167 EB
    LD C,A                                   ; 3168 4F
    ADD HL,BC                                ; 3169 09
    ADD HL,BC                                ; 316A 09
    LD E,(HL)                                ; 316B 5E
    INC HL                                   ; 316C 23
    LD D,(HL)                                ; 316D 56
    PUSH DE                                  ; 316E D5
    EX AF,AF'                                ; 316F 08
    EXX                                      ; 3170 D9
    RET                                      ; 3171 C9
    DEFB $3A,$6B,$FE,$21,$6C,$FE,$D9,$C9,$CD,$81,$35,$D8,$DD,$E5,$D1,$79 ; 3172 3A6BFE216CFED9C9CD8135D8DDE5D179
    DEFB $D9,$C9,$CD,$AC,$33,$18,$03,$CD,$C5,$33,$DD,$E5,$E1,$D9,$C9,$11 ; 3182 D9C9CDAC331803CDC533DDE5E1D9C911
    DEFB $2E,$FE,$21,$38,$FE,$18,$06,$11,$40,$FE,$21,$4A,$FE,$1A,$D9,$C9 ; 3192 2EFE2138FE18061140FE214AFE1AD9C9
    DEFB $11,$52,$FE,$21,$5C,$FE,$18,$F5,$CD,$5B,$33,$D8,$D9,$7E,$CD,$5B ; 31A2 1152FE215CFE18F5CD5B33D8D97ECD5B
    DEFB $33,$D8,$DD,$6E,$04,$DD,$66,$05,$D9,$C9,$ED,$5B,$4D,$FE,$21,$4B ; 31B2 33D8DD6E04DD6605D9C9ED5B4DFE214B
    DEFB $FE,$34,$D9,$CD,$41,$FE,$D9,$ED,$53,$4D,$FE,$C9,$22,$4B,$FE,$4D ; 31C2 FE34D9CD41FED9ED534DFEC9224BFE4D
    DEFB $44,$CD,$47,$FE,$18,$F0,$21,$2F,$FE,$11,$2E,$FE,$0E,$10,$18,$12 ; 31D2 44CD47FE18F0212FFE112EFE0E101812
    DEFB $21,$41,$FE,$11,$40,$FE,$0E,$08,$18,$08,$11,$52,$FE,$0E,$00,$21 ; 31E2 2141FE1140FE0E0818081152FE0E0021
    DEFB $53,$FE,$78,$E6,$07,$81,$47,$1A,$B8,$C8,$4F,$ED,$43,$9A,$FE,$22 ; 31F2 53FE78E60781471AB8C84FED439AFE22
    DEFB $9C,$FE,$78,$CD,$5B,$33,$38,$0A,$DD,$E5,$3A,$9A,$FE,$CD,$5B,$33 ; 3202 9CFE78CD5B33380ADDE53A9AFECD5B33
    DEFB $D9,$D1,$3E,$79,$D8,$D5,$1A,$BE,$47,$13,$23,$1A,$20,$01,$BE,$C4 ; 3212 D9D13E79D8D51ABE4713231A2001BEC4
    DEFB $F9,$32,$38,$01,$AF,$32,$9E,$FE,$CD,$79,$32,$D1,$D5,$1A,$CD,$5B ; 3222 F9323801AF329EFECD7932D1D51ACD5B
    DEFB $33,$DD,$6E,$04,$DD,$66,$05,$23,$23,$ED,$5B,$9C,$FE,$3A,$9B,$FE ; 3232 33DD6E04DD66052323ED5B9CFE3A9BFE
    DEFB $1B,$12,$13,$01,$FF,$03,$13,$ED,$A0,$ED,$A0,$10,$F9,$E1,$23,$23 ; 3242 1B121301FF0313EDA0EDA010F9E12323
    DEFB $0E,$08,$ED,$B0,$3A,$9E,$FE,$A7,$C8,$37,$C9,$32,$9B,$FE,$22,$9C ; 3252 0E08EDB03A9EFEA7C837C9329BFE229C
    DEFB $FE,$CD,$5B,$33,$38,$AC,$D9,$E5,$46,$23,$4E,$CD,$04,$33,$D1,$38 ; 3262 FECD5B3338ACD9E546234ECD0433D138
    DEFB $01,$AF,$32,$9E,$FE,$18,$B5,$3A,$9A,$FE,$CD,$5B,$33,$D9,$EB,$13 ; 3272 01AF329EFE18B53A9AFECD5B33D9EB13
    DEFB $13,$2A,$9C,$FE,$01,$09,$00,$09,$18,$C6,$A7,$28,$27,$CD,$9D,$32 ; 3282 132A9CFE0109000918C6A72827CD9D32
    DEFB $C8,$EB,$71,$23,$70,$AF,$0B,$02,$0B,$02,$C9,$4D,$44,$2A,$28,$FE ; 3292 C8EB712370AF0B020B02C94D442A28FE
    DEFB $5D,$54,$7D,$B4,$28,$0B,$ED,$42,$C8,$09,$2B,$56,$2B,$5E,$EB,$18 ; 32A2 5D547DB4280BED42C8092B562B5EEB18
    DEFB $F1,$F6,$FF,$C9,$CD,$9D,$32,$20,$09,$0B,$0B,$0A,$12,$03,$13,$0A ; 32B2 F1F6FFC9CD9D3220090B0B0A1203130A
    DEFB $12,$C9,$3E,$27,$37,$C9,$3E,$F3,$32,$AE,$FE,$D5,$E5,$DD,$E5,$CD ; 32C2 12C93E2737C93EF332AEFED5E5DDE5CD
    DEFB $E7,$32,$DD,$E1,$E1,$D1,$C1,$F1,$D9,$08,$E1,$D1,$C1,$3E,$FB,$32 ; 32D2 E732DDE1E1D1C1F1D908E1D1C13EFB32
    DEFB $AE,$FE,$F1,$FB,$C9,$2A,$28,$FE,$7D,$B4,$C8,$E5,$CD,$1E,$33,$E1 ; 32E2 AEFEF1FBC92A28FE7DB4C8E5CD1E33E1
    DEFB $2B,$56,$2B,$5E,$EB,$18,$F1,$4F,$C5,$0E,$FE,$2B,$46,$CD,$04,$33 ; 32F2 2B562B5EEB18F14FC50EFE2B46CD0433
    DEFB $C1,$D8,$78,$CD,$5B,$33,$3E,$7A,$D8,$DD,$6E,$04,$DD,$66,$05,$5E ; 3302 C1D878CD5B333E7AD8DD6E04DD66055E
    DEFB $23,$56,$EB,$18,$03,$2A,$92,$FE     ; 3312 2356EB18032A92FE
    LD A,L                                   ; 331A 7D
    OR H                                     ; 331B B4
    LD A,C                                   ; 331C 79
    RET Z                                    ; 331D C8
    JP (HL)                                  ; 331E E9
    DEFB $CD,$D0,$FF,$C3,$59,$FE,$CD,$D0,$FF,$CB,$69,$C2,$53,$FE,$3E,$42 ; 331F CDD0FFC359FECDD0FFCB69C253FE3E42
    DEFB $37,$C9,$CD,$D0,$FF,$CB,$71,$C2,$56,$FE,$3E,$43,$37,$C9 ; 332F 37C9CDD0FFCB71C256FE3E4337C9
    EX (SP),HL                               ; 333D E3
    PUSH IX                                  ; 333E DDE5
    PUSH BC                                  ; 3340 C5
    PUSH DE                                  ; 3341 D5
    PUSH HL                                  ; 3342 E5
    LD HL,$3355                              ; 3343 215533
    EX (SP),HL                               ; 3346 E3
    PUSH HL                                  ; 3347 E5
    PUSH DE                                  ; 3348 D5
    PUSH AF                                  ; 3349 F5
    LD HL,$000E                              ; 334A 210E00
    ADD HL,SP                                ; 334D 39
    LD E,(HL)                                ; 334E 5E
    INC HL                                   ; 334F 23
    LD D,(HL)                                ; 3350 56
    EX DE,HL                                 ; 3351 EB
    POP AF                                   ; 3352 F1
    POP DE                                   ; 3353 D1
    RET                                      ; 3354 C9
    DEFB $D1,$C1,$DD,$E1,$E1,$C9,$CD,$66,$33,$D8,$ED,$42,$E5,$D9,$DD,$E1 ; 3355 D1C1DDE1E1C9CD6633D8ED42E5D9DDE1
    DEFB $C9,$B7,$D9,$2A,$8C,$FE,$ED,$5B,$90,$FE,$18,$01,$C8,$ED,$52,$28 ; 3365 C9B7D92A8CFEED5B90FE1801C8ED5228
    DEFB $12,$30,$0A,$19,$BE,$23,$4E,$23,$46,$23,$09,$30,$EF,$08,$3E,$7C ; 3375 12300A19BE234E2346230930EF083E7C
    DEFB $B7,$18,$04,$08,$AF,$3E,$7D,$D9,$37,$C9,$CD,$66,$33,$D8,$E5,$ED ; 3385 B7180408AF3E7DD937C9CD6633D8E5ED
    DEFB $42,$2B,$2B,$2B,$EB,$C1,$ED,$42,$28,$06,$C5,$44,$4D,$E1,$ED,$B0 ; 3395 422B2B2BEBC1ED422806C5444DE1EDB0
    DEFB $B7,$ED,$53,$90,$FE,$D9,$C9,$3E,$18,$CD,$C5,$33,$D0,$20,$08,$08 ; 33A5 B7ED5390FED9C93E18CDC533D0200808
    DEFB $3C,$FE,$D8,$38,$F4,$3E,$81,$37,$C9,$D1,$08,$AF,$3E,$7E,$37,$C9 ; 33B5 3CFED838F43E8137C9D108AF3E7E37C9
    DEFB $D5,$CD,$66,$33,$D9,$30,$F2,$C1,$20,$BD,$3E,$7F,$B7,$ED,$42,$28 ; 33C5 D5CD6633D930F2C120BD3E7FB7ED4228
    DEFB $AF,$2A,$8E,$FE,$2B,$2B,$ED,$52,$38,$04,$ED,$42,$30,$04,$3E,$80 ; 33D5 AF2A8EFE2B2BED523804ED4230043E80
    DEFB $18,$9E,$08,$12,$EB,$23,$71,$23,$70,$23,$E5,$DD,$E1,$54,$5D,$36 ; 33E5 189E0812EB2371237023E5DDE1545D36
    DEFB $00,$ED,$A0,$E2,$A5,$33,$2B,$18,$A5,$3E,$82,$C9,$26,$00,$4C,$6F ; 33F5 00EDA0E2A5332B18A53E82C926004C6F
    DEFB $29,$29,$E5,$47,$09,$C1,$EB,$2A,$8C,$FE,$ED,$52,$38,$EB,$E5,$ED ; 3405 2929E54709C1EB2A8CFEED5238EBE5ED
    DEFB $5B,$6F,$FE,$ED,$52,$E1,$38,$E1,$22,$71,$FE,$32,$73,$FE,$0B,$CD ; 3415 5B6FFEED52E138E12271FE3273FE0BCD
    DEFB $33,$34,$32,$99,$FE,$ED,$53,$67,$FE,$0E,$07,$21,$84,$FE ; 3425 33343299FEED5367FE0E072184FE
    XOR A                                    ; 3433 AF
    LD E,L                                   ; 3434 5D
    LD D,H                                   ; 3435 54
    INC DE                                   ; 3436 13
    LD (HL),A                                ; 3437 77
    LDIR                                     ; 3438 EDB0
    RET                                      ; 343A C9
    DEFB $3A,$52,$FE,$CB,$EF,$4F,$CD,$E4,$37,$7E,$E6,$27,$B9,$20,$05,$CB ; 343B 3A52FECBEF4FCDE4377EE627B92005CB
    DEFB $AE,$DD,$35,$00,$23,$23,$23,$23,$10,$EF,$CD,$F0,$37,$AF,$77,$C9 ; 344B AEDD35002323232310EFCDF037AF77C9
    DEFB $CD,$3D,$33,$CD,$25,$33,$D8,$48,$0D,$CD,$D5,$37,$DD,$CB,$00,$7E ; 345B CD3D33CD2533D8480DCDD537DDCB007E
    DEFB $28,$2F,$DD,$BE,$00,$20,$2A,$E5,$DD,$6E,$02,$DD,$66,$03,$B7,$ED ; 346B 282FDDBE00202AE5DD6E02DD6603B7ED
    DEFB $52,$38,$1D,$24,$25,$20,$19,$08,$79,$BD,$38,$13,$7D,$E1,$E5,$84 ; 347B 52381D242520190879BD38137DE1E584
    DEFB $67,$D5,$C5,$E5,$CD,$91,$35,$D1,$01,$00,$01,$ED,$B0,$C1,$D1,$08 ; 348B 67D5C5E5CD9135D1010001EDB0C1D108
    DEFB $E1,$CD,$CD,$37,$10,$C6,$AF,$C9,$E5,$CD,$F0,$37,$E1,$B7,$20,$0F ; 349B E1CDCD3710C6AFC9E5CDF037E1B7200F
    DEFB $3A,$5C,$FE,$E6,$80,$CA,$25,$33,$3A,$73,$FE,$1F,$B8,$38,$A1,$E5 ; 34AB 3A5CFEE680CA25333A73FE1FB838A1E5
    DEFB $D5,$ED,$53,$A0,$FE,$22,$9E,$FE,$22,$9C,$FE,$21,$65,$35,$22,$9A ; 34BB D5ED53A0FE229EFE229CFE216535229A
    DEFB $FE,$AF,$32,$A2,$FE,$C5,$D5,$CD,$87,$35,$0D,$28,$06,$DD,$CB,$00 ; 34CB FEAF32A2FEC5D5CD87350D2806DDCB00
    DEFB $DE,$18,$0C,$ED,$5B,$9C,$FE,$01,$00,$01,$ED,$B0,$CD,$2E,$35,$D1 ; 34DB DE180CED5B9CFE010001EDB0CD2E35D1
    DEFB $C1,$38,$0A,$13,$21,$9D,$FE,$34,$10,$DB,$CD,$2E,$35,$D1,$E1,$D8 ; 34EB C1380A13219DFE3410DBCD2E35D1E1D8
    DEFB $CD,$D5,$37,$DD,$CB,$00,$5E,$28,$23,$DD,$CB,$00,$9E,$E5,$DD,$6E ; 34FB CDD537DDCB005E2823DDCB009EE5DD6E
    DEFB $02,$DD,$66,$03,$B7,$ED,$52,$7D,$E1,$E5,$84,$67,$D5,$C5,$E5,$CD ; 350B 02DD6603B7ED527DE1E58467D5C5E5CD
    DEFB $91,$35,$EB,$E1,$01,$00,$01,$ED,$B0,$C1,$D1,$E1,$CD,$CD,$37,$10 ; 351B 9135EBE1010001EDB0C1D1E1CDCD3710
    DEFB $D2,$AF,$C9,$3A,$A2,$FE,$B7,$20,$0C,$21,$9F,$FE,$34,$2A,$A0,$FE ; 352B D2AFC93AA2FEB7200C219FFE342AA0FE
    DEFB $23,$22,$A0,$FE,$C9,$3C,$ED,$5B,$A0,$FE,$6F,$47,$AF,$67,$4F,$32 ; 353B 2322A0FEC93CED5BA0FE6F47AF674F32
    DEFB $A2,$FE,$19,$22,$A0,$FE,$2A,$9E,$FE,$09,$22,$9E,$FE,$ED,$42,$05 ; 354B A2FE1922A0FE2A9EFE09229EFEED4205
    DEFB $C5,$D5,$E5,$CD,$25,$33,$E1,$D1,$C1,$C9,$21,$A2,$FE,$34,$AF,$C9 ; 355B C5D5E5CD2533E1D1C1C921A2FE34AFC9
    DEFB $06,$01,$3A,$5C,$FE,$07,$D2,$25,$33,$E5,$CD,$81,$35,$D1,$D8,$01 ; 356B 06013A5CFE07D22533E5CD8135D1D801
    DEFB $00,$01,$ED,$B0,$AF,$C9             ; 357B 0001EDB0AFC9
    LD HL,$3325                              ; 3581 212533
    LD ($FE9A),HL                            ; 3584 229AFE
    CALL $360B                               ; 3587 CD0B36
    JR C,$359F                               ; 358A 3813
    PUSH BC                                  ; 358C C5
    CALL $362D                               ; 358D CD2D36
    POP BC                                   ; 3590 C1
    LD A,($FE73)                             ; 3591 3A73FE
    SUB B                                    ; 3594 90
    LD HL,($FE67)                            ; 3595 2A67FE
    LD B,A                                   ; 3598 47
    LD C,$00                                 ; 3599 0E00
    ADD HL,BC                                ; 359B 09
    INC C                                    ; 359C 0C
    XOR A                                    ; 359D AF
    RET                                      ; 359E C9
    PUSH DE                                  ; 359F D5
    CALL $35CA                               ; 35A0 CDCA35
    POP DE                                   ; 35A3 D1
    RET C                                    ; 35A4 D8
    LD (IX+$01),C                            ; 35A5 DD7101
    LD A,C                                   ; 35A8 79
    LD ($FE99),A                             ; 35A9 3299FE
    LD (IX+$02),E                            ; 35AC DD7302
    LD (IX+$03),D                            ; 35AF DD7203
    CALL $3591                               ; 35B2 CD9135
    PUSH IX                                  ; 35B5 DDE5
    PUSH HL                                  ; 35B7 E5
    LD B,$01                                 ; 35B8 0601
    CALL $3605                               ; 35BA CD0536
    POP HL                                   ; 35BD E1
    POP IX                                   ; 35BE DDE1
    PUSH AF                                  ; 35C0 F5
    LD A,($FE52)                             ; 35C1 3A52FE
    SET 5,A                                  ; 35C4 CBEF
    LD C,$00                                 ; 35C6 0E00
    JR $3600                                 ; 35C8 1836
    CALL $37E4                               ; 35CA CDE437
    XOR A                                    ; 35CD AF
    LD C,A                                   ; 35CE 4F
    DEC A                                    ; 35CF 3D
    BIT 5,(HL)                               ; 35D0 CB6E
    JR Z,$35F7                               ; 35D2 2823
    BIT 7,(HL)                               ; 35D4 CB7E
    INC HL                                   ; 35D6 23
    JR NZ,$35E1                              ; 35D7 2008
    CP (HL)                                  ; 35D9 BE
    JR C,$35E1                               ; 35DA 3805
    LD A,(HL)                                ; 35DC 7E
    LD C,B                                   ; 35DD 48
    LD D,H                                   ; 35DE 54
    LD E,L                                   ; 35DF 5D
    DEC DE                                   ; 35E0 1B
    INC HL                                   ; 35E1 23
    INC HL                                   ; 35E2 23
    INC HL                                   ; 35E3 23
    DJNZ $35D0                               ; 35E4 10EA
    LD B,C                                   ; 35E6 41
    LD C,A                                   ; 35E7 4F
    INC B                                    ; 35E8 04
    DEC B                                    ; 35E9 05
    LD A,$41                                 ; 35EA 3E41
    SCF                                      ; 35EC 37
    RET Z                                    ; 35ED C8
    PUSH BC                                  ; 35EE C5
    CALL $363A                               ; 35EF CD3A36
    POP BC                                   ; 35F2 C1
    EX DE,HL                                 ; 35F3 EB
    DEC (IX+$00)                             ; 35F4 DD3500
    LD C,(IX+$00)                            ; 35F7 DD4E00
    INC C                                    ; 35FA 0C
    PUSH HL                                  ; 35FB E5
    POP IX                                   ; 35FC DDE1
    XOR A                                    ; 35FE AF
    PUSH AF                                  ; 35FF F5
    LD (IX+$00),A                            ; 3600 DD7700
    POP AF                                   ; 3603 F1
    RET                                      ; 3604 C9
    PUSH HL                                  ; 3605 E5
    LD HL,($FE9A)                            ; 3606 2A9AFE
    EX (SP),HL                               ; 3609 E3
    RET                                      ; 360A C9
    CALL $37D5                               ; 360B CDD537
    LD C,A                                   ; 360E 4F
    LD A,(IX+$00)                            ; 360F DD7E00
    AND $27                                  ; 3612 E627
    CP C                                     ; 3614 B9
    JR NZ,$3624                              ; 3615 200D
    LD H,(IX+$03)                            ; 3617 DD6603
    LD L,(IX+$02)                            ; 361A DD6E02
    OR A                                     ; 361D B7
    SBC HL,DE                                ; 361E ED52
    JR NZ,$3624                              ; 3620 2002
    XOR A                                    ; 3622 AF
    RET                                      ; 3623 C9
    CALL $37CD                               ; 3624 CDCD37
    DJNZ $360F                               ; 3627 10E6
    LD A,$3D                                 ; 3629 3E3D
    SCF                                      ; 362B 37
    RET                                      ; 362C C9
    LD C,(IX+$01)                            ; 362D DD4E01
    CALL $363A                               ; 3630 CD3A36
    LD A,($FE99)                             ; 3633 3A99FE
    LD (IX+$01),A                            ; 3636 DD7701
    RET                                      ; 3639 C9
    LD A,($FE73)                             ; 363A 3A73FE
    LD B,A                                   ; 363D 47
    PUSH HL                                  ; 363E E5
    LD HL,($FE71)                            ; 363F 2A71FE
    BIT 5,(HL)                               ; 3642 CB6E
    INC HL                                   ; 3644 23
    JR Z,$364C                               ; 3645 2805
    LD A,(HL)                                ; 3647 7E
    CP C                                     ; 3648 B9
    JR C,$364C                               ; 3649 3801
    DEC (HL)                                 ; 364B 35
    INC HL                                   ; 364C 23
    INC HL                                   ; 364D 23
    INC HL                                   ; 364E 23
    DJNZ $3642                               ; 364F 10F1
    POP HL                                   ; 3651 E1
    RET                                      ; 3652 C9
    CALL $333D                               ; 3653 CD3D33
    DEFB $06,$01,$3A,$5C,$FE,$07,$D2,$31,$33,$E5,$21,$69,$35,$22,$9A,$FE ; 3656 06013A5CFE07D23133E5216935229AFE
    DEFB $CD,$87,$35,$D1,$D8,$DD,$CB,$00,$76,$3E,$3F,$37,$C0,$EB,$01,$00 ; 3666 CD8735D1D8DDCB00763E3F37C0EB0100
    DEFB $01,$ED,$B0                         ; 3676 01EDB0
    XOR A                                    ; 3679 AF
    BIT 7,(IX+$00)                           ; 367A DDCB007E
    RET NZ                                   ; 367E C0
    SET 7,(IX+$00)                           ; 367F DDCB00FE
    CALL $37F0                               ; 3683 CDF037
    INC (HL)                                 ; 3686 34
    LD A,($FE5C)                             ; 3687 3A5CFE
    BIT 4,A                                  ; 368A CB67
    JR NZ,$36A4                              ; 368C 2016
    LD A,($FE73)                             ; 368E 3A73FE
    CALL $FEAB                               ; 3691 CDABFE
    LD C,A                                   ; 3694 4F
    LD B,$08                                 ; 3695 0608
    XOR A                                    ; 3697 AF
    LD HL,$FE84                              ; 3698 2184FE
    ADD A,(HL)                               ; 369B 86
    INC HL                                   ; 369C 23
    DJNZ $369B                               ; 369D 10FC
    LD L,A                                   ; 369F 6F
    LD A,C                                   ; 36A0 79
    CP L                                     ; 36A1 BD
    LD A,B                                   ; 36A2 78
    RET NC                                   ; 36A3 D0
    DEFB $CD,$B0,$36,$D8,$21,$5D,$FE,$CB,$CE,$C3,$55,$34,$CD,$CA,$35,$D8 ; 36A4 CDB036D8215DFECBCEC35534CDCA35D8
    DEFB $3A,$73,$FE,$90,$4F,$80,$3D,$CD,$43,$37,$06,$01,$CD,$91,$35,$3A ; 36B4 3A73FE904F803DCD43370601CD91353A
    DEFB $73,$FE,$47,$3A,$52,$FE,$F6,$A0,$4F,$DD,$2A,$71,$FE,$1E,$00,$DD ; 36C4 73FE473A52FEF6A04FDD2A71FE1E00DD
    DEFB $7E,$00,$E6,$A7,$B9,$CC,$7F,$37,$CD,$CD,$37,$10,$F2,$E5,$CD,$F0 ; 36D4 7E00E6A7B9CC7F37CDCD3710F2E5CDF0
    DEFB $37,$E1,$BB,$3E,$3E,$37,$C0,$7B,$A7,$C8,$43,$0E,$00,$C5,$CD,$42 ; 36E4 37E1BB3E3E37C07BA7C8430E00C5CD42
    DEFB $37,$0C,$23,$10,$F9,$C1,$48,$DD,$2A,$71,$FE,$18,$1B,$E5,$C5,$DD ; 36F4 370C2310F9C148DD2A71FE181BE5C5DD
    DEFB $66,$03,$DD,$6E,$02,$06,$00,$08,$4F,$08,$B7,$ED,$42,$B7,$ED,$52 ; 3704 6603DD6E020600084F08B7ED42B7ED52
    DEFB $C1,$E1,$28,$12,$CD,$36,$37,$D8,$C5,$79,$90,$CD,$95,$35,$C1,$08 ; 3714 C1E12812CD3637D8C57990CD9535C108
    DEFB $DD,$56,$03,$DD,$5E,$02,$DD,$CB,$00,$BE,$CD,$CD,$37,$08,$3C,$08 ; 3724 DD5603DD5E02DDCB00BECDCD37083C08
    DEFB $10,$CB,$DD,$E5,$C5,$08,$47,$CD,$31,$33,$C1,$DD,$E1,$C9,$7E,$B9 ; 3734 10CBDDE5C50847CD3133C1DDE1C97EB9
    DEFB $C8,$E5,$C5,$6F,$08,$CD,$B9,$37,$E5,$69,$CD,$B9,$37,$D1,$CB,$7E ; 3744 C8E5C56F08CDB937E569CDB937D1CB7E
    DEFB $F5,$06,$04,$CD,$C3,$37,$F1,$28,$0F,$C1,$E1,$E5,$C5,$56,$79,$23 ; 3754 F50604CDC337F1280FC1E1E5C5567923
    DEFB $BE,$28,$04,$10,$FA,$18,$01,$72,$08,$CD,$95,$35,$54,$5D,$C1,$C5 ; 3764 BE280410FA18017208CD9535545DC1C5
    DEFB $79,$CD,$95,$35,$47,$CD,$C3,$37,$C1,$E1,$C9,$C5,$D5,$E5,$3A,$73 ; 3774 79CD953547CDC337C1E1C9C5D5E53A73
    DEFB $FE,$90,$DD,$46,$03,$DD,$4E,$02,$1C,$1D,$28,$23,$E5,$D5,$6E,$CD ; 3784 FE90DD4603DD4E021C1D2823E5D56ECD
    DEFB $B9,$37,$23,$23,$5E,$23,$66,$6B,$B7,$ED,$42,$D1,$E1,$30,$06,$23 ; 3794 B93723235E23666BB7ED42D1E1300623
    DEFB $1D,$20,$E9,$18,$0A,$06,$00,$4B,$09,$54,$5D,$2B,$ED,$B8,$23,$77 ; 37A4 1D20E9180A06004B09545D2BEDB82377
    DEFB $E1,$D1,$C1,$1C,$C9,$26,$00,$29,$29,$EB,$2A,$71,$FE,$19,$C9,$1A ; 37B4 E1D1C11CC926002929EB2A71FE19C91A
    DEFB $4F,$7E,$12,$71,$23,$13,$10,$F7,$C9 ; 37C4 4F7E1271231310F7C9
    PUSH BC                                  ; 37CD C5
    LD BC,$0004                              ; 37CE 010400
    ADD IX,BC                                ; 37D1 DD09
    POP BC                                   ; 37D3 C1
    RET                                      ; 37D4 C9
    CALL $37EB                               ; 37D5 CDEB37
    LD IX,($FE71)                            ; 37D8 DD2A71FE
    LD A,($FE52)                             ; 37DC 3A52FE
    AND $07                                  ; 37DF E607
    SET 5,A                                  ; 37E1 CBEF
    RET                                      ; 37E3 C9
    LD HL,($FE71)                            ; 37E4 2A71FE
    LD IX,$FE99                              ; 37E7 DD2199FE
    LD A,($FE73)                             ; 37EB 3A73FE
    LD B,A                                   ; 37EE 47
    RET                                      ; 37EF C9
    PUSH BC                                  ; 37F0 C5
    LD A,($FE52)                             ; 37F1 3A52FE
    AND $07                                  ; 37F4 E607
    LD B,$00                                 ; 37F6 0600
    LD C,A                                   ; 37F8 4F
    LD HL,$FE84                              ; 37F9 2184FE
    ADD HL,BC                                ; 37FC 09
    POP BC                                   ; 37FD C1
    LD A,(HL)                                ; 37FE 7E
    RET                                      ; 37FF C9
    DEFB $AD,$00,$00,$F8,$00,$00,$00,$00,$FF,$FF,$FF,$FF,$FF,$FF,$FF,$FF ; 3800 AD0000F800000000FFFFFFFFFFFFFFFF
    DEFB $FF,$FF,$FF,$FF,$FF,$FF,$FF,$FF,$FF,$FF,$FF,$FF,$FF,$FF,$FF,$FF ; 3810 FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF
    DEFB $FF,$FE,$FD,$FC,$EF,$EE,$ED,$EC,$FF,$DE,$BD,$9C,$6F,$4E,$2D,$0C ; 3820 FFFEFDFCEFEEEDECFFDEBD9C6F4E2D0C
    DEFB $CD,$17,$3A,$D5,$5F,$3E,$0B,$50,$C5,$01,$FD,$7F,$F3,$ED,$79,$42 ; 3830 CD173AD55F3E0B50C501FD7FF3ED7942
    DEFB $73,$3E,$20,$CB,$6C,$28,$01,$23,$AC,$67,$10,$F4,$06,$7F,$3E,$08 ; 3840 733E20CB6C280123AC6710F4067F3E08
    DEFB $ED,$79,$FB,$C1,$7B,$D1,$C9,$CD,$FE,$39,$D5,$5F,$3E,$0F,$18,$D7 ; 3850 ED79FBC17BD1C9CDFE39D55F3E0F18D7
    DEFB $B7,$20,$1B,$3A,$D5,$F7,$CB,$5F,$28,$06,$E6,$07,$D3,$F6,$18,$04 ; 3860 B7201B3AD5F7CB5F2806E607D3F61804
    DEFB $E6,$07,$D3,$FE,$AF,$08,$3E,$0F,$CD,$85,$38,$3A,$D4,$F7,$08,$3E ; 3870 E607D3FEAF083E0FCD85383AD4F7083E
    DEFB $0B,$CD,$85,$38,$C9,$F3,$01,$FD,$7F,$ED,$79,$D9,$08,$21,$C0,$C1 ; 3880 0BCD8538C9F301FD7FED79D90821C0C1
    DEFB $77,$54,$5D,$1C,$01,$C0,$06,$ED,$B0,$21,$C0,$E1,$77,$54,$5D,$1C ; 3890 77545D1C01C006EDB021C0E177545D1C
    DEFB $01,$C0,$06,$ED,$B0,$D9,$3E,$08,$ED,$79,$FB,$C9,$E5,$C5,$D5,$CD ; 38A0 01C006EDB0D93E08ED79FBC9E5C5D5CD
    DEFB $63,$3A,$F5,$CD,$6D,$39,$F1,$CB,$7F,$F5,$3E,$00,$CC,$CC,$39,$F1 ; 38B0 633AF5CD6D39F1CB7FF53E00CCCC39F1
    DEFB $CB,$BF,$B7,$20,$04,$3E,$AA,$18,$0A,$3D,$CA,$6B,$39,$3D,$C2,$6B ; 38C0 CBBFB720043EAA180A3DCA6B393DC26B
    DEFB $39,$3E,$99,$CD,$FE,$39,$D5,$E5,$C5,$11,$40,$00,$CD,$4A,$3A,$FE ; 38D0 393E99CDFE39D5E5C5114000CD4A3AFE
    DEFB $AA,$3E,$83,$28,$02,$3E,$8A,$05,$28,$06,$19,$CD,$4A,$3A,$18,$F7 ; 38E0 AA3E8328023E8A05280619CD4A3A18F7
    DEFB $FE,$83,$3E,$90,$28,$02,$3E,$98,$C1,$C5,$05,$C1,$C4,$4A,$3A,$E1 ; 38F0 FE833E9028023E98C1C505C1C44A3AE1
    DEFB $C5,$FE,$90,$3E,$94,$28,$02,$3E,$9D,$0D,$28,$10,$08,$3E,$20,$CB ; 3900 C5FE903E9428023E9D0D2810083E20CB
    DEFB $6C,$28,$01,$23,$AC,$67,$08,$CD,$4A,$3A,$18,$ED,$FE,$94,$3E,$8F ; 3910 6C280123AC6708CD4A3A18EDFE943E8F
    DEFB $28,$02,$3E,$8B,$CD,$4A,$3A,$C1,$C5,$05,$28,$3D,$C1,$C5,$FE,$8F ; 3920 28023E8BCD4A3AC1C505283DC1C5FE8F
    DEFB $3E,$83,$28,$02,$3E,$8A,$05,$28,$06,$19,$CD,$4A,$3A,$18,$F7,$FE ; 3930 3E8328023E8A05280619CD4A3A18F7FE
    DEFB $83,$3E,$A9,$28,$02,$3E,$8C,$CD,$4A,$3A,$FE,$A9,$3E,$94,$28,$02 ; 3940 833EA928023E8CCD4A3AFEA93E942802
    DEFB $3E,$9D,$0D,$28,$14,$0D,$28,$11,$0C,$08,$3E,$20,$CB,$6C,$20,$01 ; 3950 3E9D0D28140D28110C083E20CB6C2001
    DEFB $2B,$AC,$67,$08,$CD,$4A,$3A,$18,$E9,$C1,$D1,$18,$5A,$E5,$C5,$D5 ; 3960 2BAC6708CD4A3A18E9C1D1185AE5C5D5
    DEFB $CD,$17,$3A,$C5,$11,$40,$00,$DD,$7E,$04,$D9,$01,$FD,$7F,$11,$08 ; 3970 CD173AC5114000DD7E04D901FD7F1108
    DEFB $0B,$D9,$E5,$C5,$D9,$F3,$ED,$51,$D9,$77,$19,$10,$FC,$D9,$ED,$59 ; 3980 0BD9E5C5D9F3ED51D9771910FCD9ED59
    DEFB $D9,$C1,$E1,$08,$3E,$20,$CB,$6C,$28,$01,$23,$AC,$67,$08,$0D,$20 ; 3990 D9C1E1083E20CB6C280123AC67080D20
    DEFB $E1,$C1,$DD,$7E,$05,$CB,$7F,$20,$1D,$D9,$ED,$51,$D9,$19,$77,$10 ; 39A0 E1C1DD7E05CB7F201DD9ED51D9197710
    DEFB $FC,$0D,$28,$0E,$08,$3E,$20,$CB,$6C,$20,$01,$2B,$AC,$67,$08,$77 ; 39B0 FC0D280E083E20CB6C20012BAC670877
    DEFB $18,$EF,$D9,$ED,$59,$D9,$FB,$D1,$C1,$E1,$AF,$C9,$E5,$C5,$D5,$CD ; 39C0 18EFD9ED59D9FBD1C1E1AFC9E5C5D5CD
    DEFB $FE,$39,$11,$40,$00,$D9,$01,$FD,$7F,$11,$08,$0F,$D9,$E5,$C5,$D9 ; 39D0 FE39114000D901FD7F11080FD9E5C5D9
    DEFB $F3,$ED,$51,$D9,$77,$19,$10,$FC,$D9,$ED,$59,$D9,$C1,$E1,$08,$3E ; 39E0 F3ED51D9771910FCD9ED59D9C1E1083E
    DEFB $20,$CB,$6C,$28,$01,$23,$AC,$67,$08,$0D,$20,$E1,$18,$C8,$D5,$08 ; 39F0 20CB6C280123AC67080D20E118C8D508
    DEFB $2E,$00,$3E,$07,$82,$55,$1F,$CB,$1D,$1F,$CB,$1D,$F6,$C0,$67,$CB ; 3A00 2E003E0782551FCB1D1FCB1DF6C067CB
    DEFB $1B,$30,$1C,$CB,$EC,$18,$18,$D5,$08,$2E,$00,$3E,$07,$82,$55,$1F ; 3A10 1B301CCBEC1818D5082E003E0782551F
    DEFB $CB,$1D,$1F,$CB,$1D,$F6,$E0,$67,$CB,$1B,$30,$03,$CB,$AC,$1C,$CB ; 3A20 CB1D1FCB1DF6E067CB1B3003CBAC1CCB
    DEFB $BB,$19,$08,$D1,$C9,$08,$3E,$0B,$F3,$C5,$01,$FD,$7F,$ED,$79,$08 ; 3A30 BB1908D1C9083E0BF3C501FD7FED7908
    DEFB $77,$08,$3E,$08,$ED,$79,$FB,$C1,$08,$C9,$08,$3E,$0F,$18,$E9,$CD ; 3A40 77083E08ED79FBC108C9083E0F18E9CD
    DEFB $66,$3A,$18,$08,$CD,$66,$3A,$0D,$C8,$0D,$C8,$1C,$82,$57,$78,$41 ; 3A50 663A1808CD663A0DC80DC81C82577841
    DEFB $C3,$30,$38,$DD,$46,$02,$DD,$5E,$00,$DD,$56,$01,$DD,$4E,$03,$C9 ; 3A60 C33038DD4602DD5E00DD5601DD4E03C9
    DEFB $00,$00,$2A,$24,$FE,$7E,$47,$E6,$07,$C0,$CB,$58,$28,$02,$AF,$C9 ; 3A70 00002A24FE7E47E607C0CB582802AFC9
    DEFB $D9,$D5,$F5,$CD,$DB,$3A,$F1,$CD,$FE,$39,$E5,$EB,$2A,$01,$3B,$E5 ; 3A80 D9D5F5CDDB3AF1CDFE39E5EB2A013BE5
    DEFB $ED,$52,$D1,$E1,$28,$08,$EB,$3A,$03,$3B,$CD,$1B,$3B,$EB,$3A,$03 ; 3A90 ED52D1E12808EB3A033BCD1B3BEB3A03
    DEFB $3B,$CD,$1B,$3B,$FE,$11,$28,$0F,$3E,$11,$22,$01,$3B,$CD,$1B,$3B ; 3AA0 3BCD1B3BFE11280F3E1122013BCD1B3B
    DEFB $FE,$11,$28,$03,$32,$03,$3B,$D1,$AF,$D9,$C9,$D9,$D5,$3A,$03,$3B ; 3AB0 FE11280332033BD1AFD9C9D9D53A033B
    DEFB $2A,$01,$3B,$18,$E5,$D9,$D5,$CD,$DB,$3A,$CD,$FE,$39,$CD,$1B,$3B ; 3AC0 2A013B18E5D9D5CDDB3ACDFE39CD1B3B
    DEFB $32,$03,$3B,$22,$01,$3B,$CD,$1B,$3B,$18,$DC,$F5,$E5,$CD,$E4,$3A ; 3AD0 32033B22013BCD1B3B18DCF5E5CDE43A
    DEFB $EB,$E1,$F1,$C9,$DD,$7E,$F3,$DD,$96,$F7,$26,$00,$DD,$6E,$EE,$BD ; 3AE0 EBE1F1C9DD7EF3DD96F72600DD6EEEBD
    DEFB $38,$04,$95,$24,$18,$F9,$DD,$6E,$EC,$85,$6F,$DD,$7E,$ED,$84,$67 ; 3AF0 3804952418F9DD6EEC856FDD7EED8467
    DEFB $C9,$00,$00,$00,$CD,$17,$3A,$CD,$0C,$3B,$FB,$C9,$C5,$D5,$11,$08 ; 3B00 C9000000CD173ACD0C3BFBC9C5D51108
    DEFB $0B,$18,$0D,$CD,$FE,$39,$CD,$1B,$3B,$FB,$C9,$C5,$D5,$11,$08,$0F ; 3B10 0B180DCDFE39CD1B3BFBC9C5D511080F
    DEFB $01,$FD,$7F,$F3,$ED,$51,$56,$77,$ED,$59,$7A,$D1,$C1,$C9,$A7,$28 ; 3B20 01FD7FF3ED515677ED597AD1C1C9A728
    DEFB $23,$3D,$28,$43,$3D,$C0,$11,$00,$00,$01,$00,$00,$7A,$80,$57,$CD ; 3B30 233D28433DC01100000100007A8057CD
    DEFB $DB,$3B,$ED,$5B,$37,$3B,$3A,$3A,$3B,$47,$3E,$20,$CD,$57,$38,$3E ; 3B40 DB3BED5B373B3A3A3B473E20CD57383E
    DEFB $00,$C3,$30,$38,$F5,$DD,$7E,$04,$32,$50,$3B,$F1,$CD,$63,$3A,$14 ; 3B50 00C33038F5DD7E0432503BF1CD633A14
    DEFB $1C,$ED,$53,$78,$3B,$ED,$53,$37,$3B,$0D,$0D,$05,$05,$05,$ED,$43 ; 3B60 1CED53783BED53373B0D0D050505ED43
    DEFB $7B,$3B,$ED,$43,$3A,$3B,$C9,$11,$00,$00,$01,$00,$00,$CD,$8E,$3B ; 3B70 7B3BED433A3BC9110000010000CD8E3B
    DEFB $ED,$5B,$78,$3B,$ED,$4B,$7B,$3B,$7A,$80,$57,$41,$18,$BC,$CD,$FE ; 3B80 ED5B783BED4B7B3B7A80574118BCCDFE
    DEFB $39,$D9,$01,$FD,$7F,$11,$0B,$0F,$D9,$E5,$C5,$54,$5D,$C5,$AF,$01 ; 3B90 39D901FD7F110B0FD9E5C5545DC5AF01
    DEFB $40,$00,$09,$D9,$F3,$ED,$51,$D9,$7E,$12,$D9,$ED,$59,$D9,$44,$4D ; 3BA0 400009D9F3ED51D97E12D9ED59D9444D
    DEFB $CB,$6C,$3E,$20,$28,$02,$23,$13,$AC,$67,$3E,$20,$AA,$57,$7E,$12 ; 3BB0 CB6C3E2028022313AC673E20AA577E12
    DEFB $60,$69,$D9,$3E,$08,$ED,$79,$FB,$D9,$C1,$10,$CF,$C1,$E1,$0D,$C8 ; 3BC0 6069D93E08ED79FBD9C110CFC1E10DC8
    DEFB $3E,$20,$CB,$6C,$28,$01,$23,$AC,$67,$18,$BE,$CD,$FE,$39,$D9,$01 ; 3BD0 3E20CB6C280123AC6718BECDFE39D901
    DEFB $FD,$7F,$11,$0B,$0F,$D9,$E5,$C5,$5D,$54,$C5,$AF,$01,$40,$00,$ED ; 3BE0 FD7F110B0FD9E5C55D54C5AF014000ED
    DEFB $42,$D9,$F3,$ED,$51,$D9,$7E,$12,$D9,$ED,$59,$D9,$44,$4D,$CB,$6C ; 3BF0 42D9F3ED51D97E12D9ED59D9444DCB6C
    DEFB $3E,$20,$28,$02,$23,$13,$AC,$67,$3E,$20,$AA,$57,$7E,$12,$60,$69 ; 3C00 3E2028022313AC673E20AA577E126069
    DEFB $D9,$3E,$08,$ED,$79,$FB,$D9,$C1,$10,$CE,$C1,$E1,$0D,$C8,$3E,$20 ; 3C10 D93E08ED79FBD9C110CEC1E10DC83E20
    DEFB $CB,$6C,$28,$01,$23,$AC,$67,$18,$BD,$32,$96,$F3,$AF,$21,$2B,$F8 ; 3C20 CB6C280123AC6718BD3296F3AF212BF8
    DEFB $77,$3D,$21,$F4,$F7,$0E,$79,$D7,$AF,$C9,$0E,$09,$D7,$28,$0C,$21 ; 3C30 773D21F4F70E79D7AFC90E09D7280C21
    DEFB $26,$F8,$CD,$CF,$08,$D8,$0E,$07,$D7,$A7,$C9,$21,$24,$F8,$CD,$CF ; 3C40 26F8CDCF08D80E07D7A7C92124F8CDCF
    DEFB $08,$D8,$18,$E6,$3E,$20,$12,$13,$7E,$01,$08,$00,$09,$E6,$20,$20 ; 3C50 08D818E63E2012137E01080009E62020
    DEFB $04,$79,$BE,$28,$5A,$0E,$0B,$09,$EB,$0E,$04,$09,$06,$0C,$3E,$20 ; 3C60 0479BE285A0E0B09EB0E0409060C3E20
    DEFB $77,$23,$10,$FC,$EB,$7E,$D5,$5E,$23,$B6,$56,$E1,$28,$22,$7B,$E6 ; 3C70 772310FCEB7ED55E23B656E128227BE6
    DEFB $1F,$CD,$A6,$3C,$36,$2E,$23,$CB,$3A,$7B,$1F,$1F,$1F,$1F,$1F,$E6 ; 3C80 1FCDA63C362E23CB3A7B1F1F1F1F1FE6
    DEFB $0F,$CD,$A6,$3C,$36,$2E,$23,$7A,$C6,$50,$CD,$A6,$3C,$EB,$AF,$C9 ; 3C90 0FCDA63C362E237AC650CDA63CEBAFC9
    DEFB $EB,$06,$08,$C3,$23,$3D,$D5,$E5,$06,$0A,$5F,$AF,$57,$3E,$02,$CD ; 3CA0 EB0608C3233DD5E5060A5FAF573E02CD
    DEFB $4F,$17,$E1,$3E,$20,$BE,$20,$03,$3E,$30,$77,$23,$23,$D1,$C9,$AF ; 3CB0 4F17E13E20BE20033E30772323D1C9AF
    DEFB $EB,$01,$0E,$00,$ED,$42,$EB,$D5,$06,$26,$CD,$23,$3D,$0E,$13,$ED ; 3CC0 EB010E00ED42EBD50626CD233D0E13ED
    DEFB $42,$0E,$25,$D7,$38,$43,$CB,$6F,$20,$3E,$D9,$01,$10,$00,$09,$3E ; 3CD0 420E25D73843CB6F203ED9011000093E
    DEFB $26,$32,$00,$3D,$AF,$B6,$20,$13,$2B,$B6,$20,$0F,$2B,$7E,$FE,$29 ; 3CE0 2632003DAFB620132BB6200F2B7EFE29
    DEFB $30,$09,$D6,$03,$38,$22,$28,$20,$32,$00,$3D,$AF,$21,$03,$00,$11 ; 3CF0 3009D6033822282032003DAF21030011
    DEFB $00,$00,$DD,$E1,$01,$3A,$00,$D7,$D8,$DD,$E5,$D1,$06,$26,$1A,$FE ; 3D00 0000DDE1013A00D7D8DDE5D106261AFE
    DEFB $0D,$28,$10,$13,$10,$F8,$AF,$C9,$AF,$D1,$C9,$EB,$01,$05,$00,$09 ; 3D10 0D28101310F8AFC9AFD1C9EB01050009
    DEFB $EB,$06,$14,$3E,$20,$12,$13,$10,$FC,$C9,$DD,$22,$86,$FB,$22,$5E ; 3D20 EB06143E20121310FCC9DD2286FB225E
    DEFB $3D,$ED,$53,$88,$FB,$0E,$4A,$3E,$51,$D7,$32,$6B,$3D,$47,$0E,$36 ; 3D30 3DED5388FB0E4A3E51D7326B3D470E36
    DEFB $CD,$BE,$21,$D4,$DF,$24,$D8,$21,$7A,$FB,$0E,$24,$D7,$D8,$0D,$D7 ; 3D40 CDBE21D4DF24D8217AFB0E24D7D80DD7
    DEFB $D8,$AF,$ED,$62,$0E,$2A,$D7,$D8,$0E,$37,$CD,$BE,$21,$21,$00,$00 ; 3D50 D8AFED620E2AD7D80E37CDBE21210000
    DEFB $0E,$48,$D4,$BE,$21,$0E,$36,$D4,$BE,$21,$06,$00,$D4,$DF,$24,$D8 ; 3D60 0E48D4BE210E36D4BE210600D4DF24D8
    DEFB $21,$7A,$FB,$0E,$34,$D7,$D8,$D9,$01,$0C,$00,$09,$5E,$23,$56,$D5 ; 3D70 217AFB0E34D7D8D9010C00095E2356D5
    DEFB $DD,$E1,$23,$5E,$23,$56,$AF,$ED,$62,$0E,$29,$D7,$D8,$0E,$3C,$D7 ; 3D80 DDE1235E2356AFED620E29D7D80E3CD7
    DEFB $D8,$0E,$02,$D7,$D8,$0E,$37,$C3,$BE,$21 ; 3D90 D80E02D7D80E37C3BE21
    CALL $2EA8                               ; 3D9A CDA82E
    RET C                                    ; 3D9D D8
    EX AF,AF'                                ; 3D9E 08
    LD A,$EB                                 ; 3D9F 3EEB
    JR $3DA9                                 ; 3DA1 1806
    CALL $2E99                               ; 3DA3 CD992E
    RET C                                    ; 3DA6 D8
    EX AF,AF'                                ; 3DA7 08
    XOR A                                    ; 3DA8 AF
    LD ($3E06),A                             ; 3DA9 32063E
    LD ($3E09),A                             ; 3DAC 32093E
    LD ($3E5C),A                             ; 3DAF 325C3E
    EX AF,AF'                                ; 3DB2 08
    LD B,A                                   ; 3DB3 47
    LD A,E                                   ; 3DB4 7B
    OR D                                     ; 3DB5 B2
    LD A,$AA                                 ; 3DB6 3EAA
    SCF                                      ; 3DB8 37
    RET Z                                    ; 3DB9 C8
    PUSH BC                                  ; 3DBA C5
    PUSH HL                                  ; 3DBB E5
    PUSH DE                                  ; 3DBC D5
    CALL $08E5                               ; 3DBD CDE508
    POP DE                                   ; 3DC0 D1
    POP HL                                   ; 3DC1 E1
    POP BC                                   ; 3DC2 C1
    RET C                                    ; 3DC3 D8
    LD A,L                                   ; 3DC4 7D
    LD L,H                                   ; 3DC5 6C
    LD H,B                                   ; 3DC6 60
    OR A                                     ; 3DC7 B7
    JR Z,$3E31                               ; 3DC8 2867
    OR A                                     ; 3DCA B7
    JR NZ,$3DD1                              ; 3DCB 2004
    LD B,A                                   ; 3DCD 47
    DEC A                                    ; 3DCE 3D
    JR $3DD4                                 ; 3DCF 1803
    LD B,A                                   ; 3DD1 47
    CPL                                      ; 3DD2 2F
    INC A                                    ; 3DD3 3C
    LD C,A                                   ; 3DD4 4F
    EX DE,HL                                 ; 3DD5 EB
    PUSH HL                                  ; 3DD6 E5
    PUSH BC                                  ; 3DD7 C5
    PUSH DE                                  ; 3DD8 D5
    XOR A                                    ; 3DD9 AF
    LD ($3E5C),A                             ; 3DDA 325C3E
    LD HL,$FCD6                              ; 3DDD 21D6FC
    LD B,$01                                 ; 3DE0 0601
    CALL $3E60                               ; 3DE2 CD603E
    EXX                                      ; 3DE5 D9
    LD ($3E20),DE                            ; 3DE6 ED53203E
    EXX                                      ; 3DEA D9
    POP DE                                   ; 3DEB D1
    POP BC                                   ; 3DEC C1
    POP HL                                   ; 3DED E1
    EX DE,HL                                 ; 3DEE EB
    RET C                                    ; 3DEF D8
    LD A,E                                   ; 3DF0 7B
    CP C                                     ; 3DF1 B9
    JR Z,$3DF7                               ; 3DF2 2803
    JR C,$3DF7                               ; 3DF4 3801
    LD A,C                                   ; 3DF6 79
    EX AF,AF'                                ; 3DF7 08
    LD A,B                                   ; 3DF8 78
    EXX                                      ; 3DF9 D9
    LD HL,$FCD6                              ; 3DFA 21D6FC
    LD B,$00                                 ; 3DFD 0600
    LD C,A                                   ; 3DFF 4F
    ADD HL,BC                                ; 3E00 09
    EX AF,AF'                                ; 3E01 08
    LD C,A                                   ; 3E02 4F
    PUSH IX                                  ; 3E03 DDE5
    POP DE                                   ; 3E05 D1
    NOP                                      ; 3E06 00
    LDIR                                     ; 3E07 EDB0
    NOP                                      ; 3E09 00
    PUSH DE                                  ; 3E0A D5
    POP IX                                   ; 3E0B DDE1
    EXX                                      ; 3E0D D9
    EX DE,HL                                 ; 3E0E EB
    LD C,A                                   ; 3E0F 4F
    XOR A                                    ; 3E10 AF
    LD B,A                                   ; 3E11 47
    SBC HL,BC                                ; 3E12 ED42
    LD A,($3E06)                             ; 3E14 3A063E
    LD ($3E5C),A                             ; 3E17 325C3E
    OR A                                     ; 3E1A B7
    JR Z,$3E2C                               ; 3E1B 280F
    PUSH HL                                  ; 3E1D E5
    PUSH DE                                  ; 3E1E D5
    LD DE,$0000                              ; 3E1F 110000
    LD HL,$FCD6                              ; 3E22 21D6FC
    LD BC,$010E                              ; 3E25 010E01
    RST $10                                  ; 3E28 D7
    POP DE                                   ; 3E29 D1
    POP HL                                   ; 3E2A E1
    RET C                                    ; 3E2B D8
    INC DE                                   ; 3E2C 13
    EX DE,HL                                 ; 3E2D EB
    LD A,D                                   ; 3E2E 7A
    OR E                                     ; 3E2F B3
    RET Z                                    ; 3E30 C8
    XOR A                                    ; 3E31 AF
    OR D                                     ; 3E32 B2
    JR Z,$3DCA                               ; 3E33 2895
    LD B,A                                   ; 3E35 47
    EX DE,HL                                 ; 3E36 EB
    PUSH HL                                  ; 3E37 E5
    PUSH IX                                  ; 3E38 DDE5
    POP HL                                   ; 3E3A E1
    PUSH BC                                  ; 3E3B C5
    PUSH DE                                  ; 3E3C D5
    CALL $3E60                               ; 3E3D CD603E
    POP DE                                   ; 3E40 D1
    POP BC                                   ; 3E41 C1
    POP HL                                   ; 3E42 E1
    RET C                                    ; 3E43 D8
    LD A,B                                   ; 3E44 78
    EXX                                      ; 3E45 D9
    PUSH IX                                  ; 3E46 DDE5
    POP HL                                   ; 3E48 E1
    ADD A,H                                  ; 3E49 84
    LD H,A                                   ; 3E4A 67
    PUSH HL                                  ; 3E4B E5
    POP IX                                   ; 3E4C DDE1
    EXX                                      ; 3E4E D9
    LD H,$00                                 ; 3E4F 2600
    EX DE,HL                                 ; 3E51 EB
    LD C,B                                   ; 3E52 48
    LD B,D                                   ; 3E53 42
    ADD HL,BC                                ; 3E54 09
    XOR A                                    ; 3E55 AF
    OR E                                     ; 3E56 B3
    RET Z                                    ; 3E57 C8
    XOR A                                    ; 3E58 AF
    JP $3DCA                                 ; 3E59 C3CA3D
    DEFB $00,$00,$00,$00                     ; 3E5C 00000000
    LD A,($FC6C)                             ; 3E60 3A6CFC
    BIT 6,A                                  ; 3E63 CB77
    JR Z,$3E7E                               ; 3E65 2817
    PUSH HL                                  ; 3E67 E5
    LD HL,($FC72)                            ; 3E68 2A72FC
    ADD HL,DE                                ; 3E6B 19
    EX DE,HL                                 ; 3E6C EB
    POP HL                                   ; 3E6D E1
    LD C,$0D                                 ; 3E6E 0E0D
    LD A,($3E5C)                             ; 3E70 3A5C3E
    OR A                                     ; 3E73 B7
    JR Z,$3E77                               ; 3E74 2801
    INC C                                    ; 3E76 0C
    XOR A                                    ; 3E77 AF
    OR B                                     ; 3E78 B0
    JR Z,$3E7C                               ; 3E79 2801
    RST $10                                  ; 3E7B D7
    EXX                                      ; 3E7C D9
    RET                                      ; 3E7D C9
    LD ($3EDD),HL                            ; 3E7E 22DD3E
    LD ($3E5D),DE                            ; 3E81 ED535D3E
    LD A,B                                   ; 3E85 78
    LD ($3E5F),A                             ; 3E86 325F3E
    LD DE,($FC72)                            ; 3E89 ED5B72FC
    LD HL,$FCD6                              ; 3E8D 21D6FC
    LD BC,$010D                              ; 3E90 010D01
    RST $10                                  ; 3E93 D7
    RET C                                    ; 3E94 D8
    EXX                                      ; 3E95 D9
    LD BC,($3E5D)                            ; 3E96 ED4B5D3E
    LD D,$00                                 ; 3E9A 1600
    EXX                                      ; 3E9C D9
    LD HL,$FCD6                              ; 3E9D 21D6FC
    LD DE,$0000                              ; 3EA0 110000
    INC HL                                   ; 3EA3 23
    INC HL                                   ; 3EA4 23
    INC HL                                   ; 3EA5 23
    XOR A                                    ; 3EA6 AF
    LD A,(HL)                                ; 3EA7 7E
    PUSH DE                                  ; 3EA8 D5
    EXX                                      ; 3EA9 D9
    POP HL                                   ; 3EAA E1
    LD E,A                                   ; 3EAB 5F
    ADD HL,DE                                ; 3EAC 19
    PUSH HL                                  ; 3EAD E5
    SBC HL,BC                                ; 3EAE ED42
    LD A,L                                   ; 3EB0 7D
    EXX                                      ; 3EB1 D9
    POP DE                                   ; 3EB2 D1
    JR Z,$3EA3                               ; 3EB3 28EE
    JR C,$3EA3                               ; 3EB5 38EC
    LD C,A                                   ; 3EB7 4F
    LD A,(HL)                                ; 3EB8 7E
    LD B,A                                   ; 3EB9 47
    EX AF,AF'                                ; 3EBA 08
    LD A,B                                   ; 3EBB 78
    LD B,$00                                 ; 3EBC 0600
    SUB C                                    ; 3EBE 91
    LD C,A                                   ; 3EBF 4F
    DEC HL                                   ; 3EC0 2B
    LD D,(HL)                                ; 3EC1 56
    DEC HL                                   ; 3EC2 2B
    LD E,(HL)                                ; 3EC3 5E
    EX DE,HL                                 ; 3EC4 EB
    ADD HL,BC                                ; 3EC5 09
    EX DE,HL                                 ; 3EC6 EB
    LD B,A                                   ; 3EC7 47
    EX AF,AF'                                ; 3EC8 08
    SUB B                                    ; 3EC9 90
    LD B,A                                   ; 3ECA 47
    LD A,($3E5F)                             ; 3ECB 3A5F3E
    LD C,A                                   ; 3ECE 4F
    SUB B                                    ; 3ECF 90
    JR NC,$3ED3                              ; 3ED0 3001
    LD B,C                                   ; 3ED2 41
    LD A,($3E5C)                             ; 3ED3 3A5C3E
    OR A                                     ; 3ED6 B7
    LD C,$0D                                 ; 3ED7 0E0D
    JR Z,$3EDC                               ; 3ED9 2801
    INC C                                    ; 3EDB 0C
    LD HL,$0000                              ; 3EDC 210000
    XOR A                                    ; 3EDF AF
    OR B                                     ; 3EE0 B0
    JR Z,$3E7C                               ; 3EE1 2899
    RST $10                                  ; 3EE3 D7
    RET C                                    ; 3EE4 D8
    LD A,B                                   ; 3EE5 78
    ADD A,H                                  ; 3EE6 84
    LD ($3EDE),A                             ; 3EE7 32DE3E
    LD A,($3E5F)                             ; 3EEA 3A5F3E
    SUB B                                    ; 3EED 90
    JR Z,$3E7C                               ; 3EEE 288C
    LD ($3E5F),A                             ; 3EF0 325F3E
    LD HL,($3E5D)                            ; 3EF3 2A5D3E
    LD C,B                                   ; 3EF6 48
    LD B,$00                                 ; 3EF7 0600
    ADD HL,BC                                ; 3EF9 09
    LD ($3E5D),HL                            ; 3EFA 225D3E
    JR $3E95                                 ; 3EFD 1896
    DEFB $00,$24,$3F,$22,$3F,$06,$3F,$2E,$00,$3E,$07,$80,$45,$1F,$CB,$1D ; 3EFF 00243F223F063F2E003E0780451FCB1D
    DEFB $1F,$CB,$1D,$F6,$C0,$67,$CB,$39,$30,$02,$CB,$EC,$09,$EB,$D9,$C9 ; 3F0F 1FCB1DF6C067CB393002CBEC09EBD9C9
    DEFB $00,$00,$00,$AF,$C9,$D9,$FE,$80,$38,$04,$26,$3F,$6F,$7E,$21,$08 ; 3F1F 000000AFC9D9FE803804263F6F7E2108
    DEFB $0F,$01,$FD,$7F,$F3,$ED,$61,$12,$ED,$69,$FB,$CB,$6A,$3E,$20,$28 ; 3F2F 0F01FD7FF3ED6112ED69FBCB6A3E2028
    DEFB $01,$1C,$AA,$57,$D9,$C9,$00,$00,$00,$00,$00,$00,$D9,$FE,$80,$30 ; 3F3F 011CAA57D9C9000000000000D9FE8030
    DEFB $D9,$FE,$1B,$20,$D9,$21,$18,$0C,$22,$4E,$3F,$D9,$C9,$21,$30,$D9 ; 3F4F D9FE1B20D921180C224E3FD9C92130D9
    DEFB $22,$4E,$3F,$B7,$28,$18,$21,$08,$0B,$01,$FD,$7F,$F3,$ED,$61,$67 ; 3F5F 224E3FB7281821080B01FD7FF3ED6167
    DEFB $E6,$B8,$20,$05,$1A,$E6,$B8,$B4,$67,$7C,$12,$ED,$69,$FB,$D9,$C9 ; 3F6F E6B820051AE6B8B4677C12ED69FBD9C9
    DEFB $00,$C1,$C2,$D7,$C7,$C4,$C5,$D6,$DA,$C9,$CA,$CB,$CC,$CD,$CE,$CF ; 3F7F 00C1C2D7C7C4C5D6DAC9CACBCCCDCECF
    DEFB $D0,$D2,$D3,$D4,$D5,$C6,$C8,$C3,$DE,$DB,$DD,$DF,$D9,$D8,$DC,$C0 ; 3F8F D0D2D3D4D5C6C8C3DEDBDDDFD9D8DCC0
    DEFB $D1,$E1,$E2,$F7,$E7,$E4,$E5,$F6,$FA,$E9,$EA,$EB,$EC,$ED,$EE,$EF ; 3F9F D1E1E2F7E7E4E5F6FAE9EAEBECEDEEEF
    DEFB $F0,$80,$81,$82,$83,$84,$85,$86,$87,$88,$89,$8A,$8B,$8C,$8D,$8E ; 3FAF F0808182838485868788898A8B8C8D8E
    DEFB $8F,$90,$91,$92,$93,$94,$95,$96,$97,$98,$99,$9A,$9B,$9C,$9D,$9E ; 3FBF 8F909192939495969798999A9B9C9D9E
    DEFB $9F,$A0,$A1,$A2,$A3,$A4,$A5,$A6,$A7,$A8,$A9,$AA,$AB,$AC,$AD,$AE ; 3FCF 9FA0A1A2A3A4A5A6A7A8A9AAABACADAE
    DEFB $AF,$F2,$F3,$F4,$F5,$E6,$E8,$E3,$FE,$FB,$FD,$FF,$F9,$F8,$FC,$E0 ; 3FDF AFF2F3F4F5E6E8E3FEFBFDFFF9F8FCE0
    DEFB $F1,$C5,$B1,$B2,$B3,$B4,$B5,$B6,$B7,$B8,$B9,$BA,$BB,$BC,$BD,$BE ; 3FEF F1C5B1B2B3B4B5B6B7B8B9BABBBCBDBE
    DEFB $BF                                 ; 3FFF BF
