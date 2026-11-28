from model_tools import h, value, init, save
save("operators.onnx", [h.make_node("MatMul",["x","W"],["z"]),
                         h.make_node("Add",["z","b"],["pre"]),
                         h.make_node("Relu",["pre"],["y"])],
     [value("x",[1,2])],[value("y",[1,2])], [init("W",[[1,-2],[3,1]]),init("b",[1,-1])])
