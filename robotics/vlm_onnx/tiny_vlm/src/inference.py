import numpy as np
import onnxruntime as ort
from shared import MODEL, VOCAB, BOS, inputs, read_rows, sample

def open_session():
    opts=ort.SessionOptions(); opts.intra_op_num_threads=1; opts.inter_op_num_threads=1
    return ort.InferenceSession(str(MODEL),sess_options=opts,providers=['CPUExecutionProvider'])

def predict(session,row):
    image,question=inputs(row)
    def step(prefix):
        return session.run(['logits'],{'image':image,'question':question,'prefix':np.array([prefix],dtype=np.int64)})[0]
    first=step([BOS,BOS])[0,0]
    a=int(first.argmax())
    second=step([BOS,a])[0,1]
    return (a,int(second.argmax())),first,second

if __name__=='__main__':
    row=sample(read_rows(MODEL.parent/'test.txt'))
    ids,a,b=predict(open_session(),row)
    print('Python ORT:',VOCAB[row[0]],'->',*(VOCAB[i] for i in ids))
    print('logits1:',*a); print('logits2:',*b)
