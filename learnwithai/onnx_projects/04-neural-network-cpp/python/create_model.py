from model_tools import ROOT, h, value, init, save, np
import onnxruntime as ort
w=np.loadtxt(ROOT/"weights.txt").reshape(-1)
assert w.size==17
nodes=[h.make_node("MatMul",["x","W1"],["z1"]),h.make_node("Add",["z1","b1"],["a1"]),
       h.make_node("Tanh",["a1"],["h"]),h.make_node("MatMul",["h","W2"],["z2"]),
       h.make_node("Add",["z2","b2"],["a2"]),h.make_node("Sigmoid",["a2"],["y"])]
p=save("xor.onnx",nodes,[value("x",["batch",2])],[value("y",["batch",1])],
       [init("W1",w[:8].reshape(4,2).T),init("b1",w[8:12]),init("W2",w[12:16].reshape(4,1)),init("b2",w[16:])])
x=np.array([[0,0],[0,1],[1,0],[1,1]],np.float32)
y=ort.InferenceSession(str(p),providers=["CPUExecutionProvider"]).run(None,{"x":x})[0].ravel()
np.testing.assert_array_equal(y>=.5,[False,True,True,False]); print("ONNX XOR:",y,"PASS")
