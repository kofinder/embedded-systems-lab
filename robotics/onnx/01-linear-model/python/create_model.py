from model_tools import h, value, init, save

save("linear.onnx", [h.make_node("Mul", ["x","w"], ["tmp"], name="Multiply"),
                     h.make_node("Add", ["tmp","b"], ["y"], name="Addition")],
     [value("x",[1])], [value("y",[1])], [init("w",[2]),init("b",[3])])
