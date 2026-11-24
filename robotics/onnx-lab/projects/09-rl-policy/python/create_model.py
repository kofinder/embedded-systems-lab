from model_tools import h, value, init, save, np, ROOT
# Train a tabular agent in a seven-position line, actions left/right.
rng=np.random.default_rng(42); n=7; q=np.zeros((n,2),np.float32)
for episode in range(3000):
    state=0; eps=max(.05,1-episode/2000)
    for step in range(40):
        action=int(rng.integers(2)) if rng.random()<eps else int(np.argmax(q[state]))
        nxt=int(np.clip(state+(-1 if action==0 else 1),0,n-1));done=nxt==n-1
        reward=1.0 if done else -.05
        target=reward if done else reward+.95*float(q[nxt].max())
        q[state,action]+=.2*(target-q[state,action]);state=nxt
        if done:break
assert np.all(np.argmax(q[:-1],axis=1)==1),q
np.save(ROOT/"models/q_table.npy",q)
save("policy.onnx",[h.make_node("MatMul",["observation","Q"],["q_values"])],
     [value("observation",[1,n])],[value("q_values",[1,2])],[init("Q",q)])
print(q)
