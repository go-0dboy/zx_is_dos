import struct
def mfs_crc(data):
    words=[]
    for n in range(256):
        w=n<<8
        for _ in range(8):
            w=((w<<1) ^ (0x1021 if w & 0x8000 else 0)) & 0xffff
        words.append(w)
    tab=struct.pack('<256H',*words)
    d=e=255
    for v in data:
        i=v^e
        e=d^tab[i]
        d=tab[i+1]
    return e|(d<<8)
