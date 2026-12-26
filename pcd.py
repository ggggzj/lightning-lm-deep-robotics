from pathlib import Path
import struct,numpy as np,lzf,sys
def load(file):
    with open(file,'rb') as f:
        header={}
        for line in f:
            fields=line.decode().strip().split()
            if not fields or fields[0].startswith('#'):continue
            k,*v=fields
            header[k]=v
            if k=='DATA':break
        n=int(header['POINTS'][0])
        assert n==int(header['WIDTH'][0])*int(header['HEIGHT'][0]) and n>0
        sizes=list(map(int,header['SIZE']))
        lengths=[int(c)*s for c,s in zip(header['COUNT'],sizes)]
        assert header['FIELDS'][:3]==['x','y','z'] and sizes[:3]==[4,4,4]
        kind=header['DATA'][0]
        if kind=='binary_compressed':
            m,b=struct.unpack('<II',f.read(8))
            assert b==sum(lengths)*n
            data=lzf.decompress(f.read(m),b)
            a=np.frombuffer(data,dtype='<f4',count=3*n).reshape(3,n).T
        elif kind=='binary':
            a=np.ndarray((n,3),dtype='<f4',buffer=f.read(),strides=(sum(lengths),4))
        else:
            a=np.loadtxt(f,usecols=(0,1,2),ndmin=2)
        assert np.isfinite(a).all() and len(a)==n
    return a
if __name__=='__main__':
    for d in sys.argv[1:]:
        files=list(Path(d).rglob('*.pcd'))
        assert files
        counts=[len(load(f)) for f in files]
        print(d,len(files),min(counts),max(counts),sum(counts))
