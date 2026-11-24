from model_tools import h, value, init, save
# A score model for a bench LED command; no motor output.
save("led_score.onnx",[h.make_node("Mul",["x","w"],["tmp"]),h.make_node("Add",["tmp","b"],["y"])],
     [value("x",[1])],[value("y",[1])],[init("w",[2]),init("b",[-1])])
