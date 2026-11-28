from model_tools import h, value, init, save, np, ROOT
# Fixture: output two overlapping boxes, scores derived from global red channel mean.
# This is NOT a trained detector. It exercises preprocessing, decoding and NMS.
# input 1,3,640,640 -> 1,5,2; boxes in center-x,center-y,width,height pixels.
W=np.zeros((3,10),np.float32); W[0,8:10]=1
bias=[320,324,320,324,200,200,200,200,0,0]
nodes=[h.make_node("ReduceMean",["images"],["means"],axes=[2,3],keepdims=0),
       h.make_node("MatMul",["means","W"],["z"]),h.make_node("Add",["z","b"],["v"]),
       h.make_node("Reshape",["v","shape"],["detections"])]
save("fixture.onnx",nodes,[value("images",[1,3,640,640])],[value("detections",[1,5,2])],
     [init("W",W),init("b",bias),init("shape",[1,5,2],np.int64)])
