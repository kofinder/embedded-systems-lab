from model_tools import h, value, init, save
save("runtime.onnx",[h.make_node("Mul",["x","scale"],["y"])],
     [value("x",["batch",4])],[value("y",["batch",4])],[init("scale",[2,2,2,2])])
