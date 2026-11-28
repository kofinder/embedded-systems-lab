from model_tools import h, value, init, save, np
rng=np.random.default_rng(42)
# Matrix workload large enough to illustrate throughput, constant weights.
W=rng.normal(0,.02,(512,512)).astype(np.float32)
save("benchmark.onnx",[h.make_node("MatMul",["x","W"],["y"])],
     [value("x",[256,512])],[value("y",[256,512])],[init("W",W)])
