
import os, zlib, json, struct, sys

SRC = r'D:\Download\LocalSend\现金贷.rp'
OUT = r'D:\Documents\Axure_2'
os.makedirs(os.path.join(OUT,'research'), exist_ok=True)

data = open(SRC,'rb').read()
print('magic', data[:4].hex())
n = struct.unpack_from('<I', data, 4)[0]
print('u32@4 =', n, ' filelen', len(data))

# scan gzip streams
streams = []
i = 0
while True:
    j = data.find(b'\x1f\x8b\x08', i)
    if j < 0: break
    try:
        d = zlib.decompressobj(16+zlib.MAX_WBITS)
        out = d.decompress(data[j:])
        out += d.flush()
        used = len(data) - j - len(d.unused_data)
        streams.append((j, used, len(out), out))
        i = j + max(used,1)
    except Exception as e:
        i = j + 3
print('streams:', [(o,c,l) for o,c,l,_ in streams])

# dump smallest lol-ish section (skip XML BreakingChanges)
cands = [s for s in streams if not s[3].lstrip().startswith(b'<')]
cands.sort(key=lambda s: s[2])
for idx,(o,c,l,out) in enumerate(cands):
    print('---', o, c, l, out[:40])

small = cands[0]
with open(os.path.join(OUT,'research','lol_small.hex'),'w',encoding='utf-8') as f:
    b = small[3]
    for i in range(0, len(b), 16):
        chunk = b[i:i+16]
        hexs = ' '.join(f'{x:02x}' for x in chunk)
        txt = ''.join(chr(x) if 32 <= x < 127 else '.' for x in chunk)
        f.write(f'{i:06x}  {hexs:<48}  {txt}\n')
print('wrote lol_small.hex')

# also dump container manifest region (bytes 8..375)
with open(os.path.join(OUT,'research','container_head.hex'),'w',encoding='utf-8') as f:
    b = data[:400]
    for i in range(0, len(b), 16):
        chunk = b[i:i+16]
        hexs = ' '.join(f'{x:02x}' for x in chunk)
        txt = ''.join(chr(x) if 32 <= x < 127 else '.' for x in chunk)
        f.write(f'{i:06x}  {hexs:<48}  {txt}\n')
print('wrote container_head.hex')
