import math

def emit(x): print(' '.join(format(v,'.12g') for v in x))

def dot(a,b): return sum(x*y for x,y in zip(a,b))

def cos(a,b): return dot(a,b)/math.sqrt(dot(a,a)*dot(b,b))

def flat(a): return [v for row in a for v in row]

def mm(a,b): return [[dot(row,col) for col in zip(*b)] for row in a]

def sm(x):
    z = [math.exp(v-max(x)) for v in x]; return [v/sum(z) for v in z]

def att(q,k,v,causal=False):
    y=[]
    for i, row in enumerate(q):
        n= i+1 if causal else len(k)
        w= sm([dot(row,key)/math.sqrt(len(row)) for key in k[:n]])
        y.append([dot(w,col) for col in zip(*v[:n])])
    return y

def norm(x):
    m= sum(x)/len(x); d=math.sqrt(sum((v-m)**2 for v in x)/len(x)+1e-5)
    return [(v-m)/d for v in x]

def block(x,causal=False):
    h= [norm([a+b for a,b in zip(row,z)]) for row,z in zip(x,att(x,x,x,causal))]
    return [norm([v+max(0,.5*v) for v in row]) for row in h]
