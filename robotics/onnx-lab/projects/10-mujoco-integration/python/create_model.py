from model_tools import h, value, init, save
# Analytic proportional-derivative control, not a trained policy.
save("pd.onnx",[h.make_node("MatMul",["obs","W"],["action"])],
     [value("obs",[1,2])],[value("action",[1,1])],[init("W",[[-4],[-3]])])
