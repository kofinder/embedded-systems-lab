"""Integration computation; see README for the fixture contract."""
from numeric_lab import read, validate, clip, output

def compute(a):
    validate(a,9)
    rx,ry,bx,by,cmd,x,y,b,n=a
    if not (all(z==int(z) and 0<=z<=7 for z in a[:4]) and cmd in (1,2) and 0<=x<=1 and 0<=y<=1 and 0<b<=1/7+1e-9 and n==int(n) and 0<=n<=100): raise ValueError('invalid scene or task')
    from lab import scene,observe
    steps=0
    while True:
        o=observe(scene((int(rx),int(ry)),(int(bx),int(by))), 'pick red' if cmd==1 else 'pick blue',[x,y])
        tx,ty=[o[j]*o[4]+o[j+2]*o[5] for j in range(2)]
        if max(abs(tx-x),abs(ty-y))<=1e-6: return [x,y,steps,1]
        if steps>=n: return [x,y,steps,0]
        x+=clip(tx-x,b); y+=clip(ty-y,b); steps+=1

if __name__=="__main__": output(compute(read(__file__)))
