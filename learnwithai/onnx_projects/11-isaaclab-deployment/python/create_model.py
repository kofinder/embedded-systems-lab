from model_tools import h, value, init, save, np, ROOT
# Synthetic deployment contract. Not a real Isaac Lab export.
W=np.array([[.5,-.5],[1,0],[0,1],[-.2,.2]],np.float32)
b=np.array([.1,-.1],np.float32)
save("demo_policy.onnx",[h.make_node("MatMul",["obs","W"],["z"]),h.make_node("Add",["z","b"],["a"]),h.make_node("Tanh",["a"],["actions"])],
     [value("obs",[1,4])],[value("actions",[1,2])],[init("W",W),init("b",b)])
obs=np.array([.2,-.1,.3,.4],np.float32)
np.savetxt(ROOT/"models/demo_obs.txt",obs,fmt="%.9g")
np.savetxt(ROOT/"models/demo_expected.txt",np.tanh(obs@W+b),fmt="%.9g")
