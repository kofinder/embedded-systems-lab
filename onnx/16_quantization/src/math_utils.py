"""Independent numerical exercises; no ONNX dependency."""
import numpy as np

def quantize(x, scale, zero=0, bits=8):
    if bits not in (4,8) or not np.isfinite(scale) or scale <= 0:
        raise ValueError('invalid bits or scale')
    lo, hi = -(2**(bits-1)), 2**(bits-1)-1
    x = np.asarray(x, dtype=np.float64)
    if not np.isfinite(x).all() or not isinstance(zero, int) or not lo <= zero <= hi:
        raise ValueError('invalid data or zero point')
    return np.clip(np.rint(x/scale)+zero, lo, hi).astype(np.int8)

def dequantize(q, scale, zero=0):
    return (np.asarray(q, dtype=np.float64)-zero)*scale

def pack4(q):
    q = np.asarray(q)
    if q.ndim != 1 or not np.issubdtype(q.dtype,np.integer) or np.any((q < -8)|(q > 7)):
        raise ValueError('expected signed INT4 vector')
    v = (q.astype(np.int16)&15).astype(np.uint8)
    if len(v)%2: v = np.append(v,np.uint8(0))
    return v[::2] | (v[1::2]<<4)

def unpack4(p, count):
    p = np.asarray(p,dtype=np.uint8)
    if not 0 <= count <= 2*len(p): raise ValueError('invalid count')
    v = np.empty(2*len(p),dtype=np.int8)
    v[::2] = p&15; v[1::2] = p>>4
    v[v>=8] -= 16
    return v[:count]

if __name__ == '__main__':
    x=np.array([-1.,-.3,0.,.3,1.])
    for bits in (8,4):
        s=1/(2**(bits-1)-1); q=quantize(x,s,bits=bits)
        print(bits, 'scale',s,'q',q,'restored',dequantize(q,s))
    print('FP16 round trip:',x.astype(np.float16).astype(np.float32))
    print('INT4 packed:',pack4(quantize(x,1/7,bits=4)))
