from model_tools import h, value, init, save
# Dynamic batch, three features, elementwise broadcast.
save("tensor.onnx", [h.make_node("Add",["x","bias"],["y"])],
     [value("x",["batch",3])],[value("y",["batch",3])],[init("bias",[10,20,30])])
