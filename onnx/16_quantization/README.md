<!-- Phase 16 | Folder: 16_quantization | Model: quantization.onnx -->

# Phase 16 — ONNX Quantization

## WHAT / WHY / WHEN / WHERE / HOW
Quantization maps real numbers to a smaller integer grid. It can reduce parameter storage and memory traffic, but may introduce rounding and clipping error. Use post-training quantization (PTQ) after model training, or quantization-aware training (QAT) when training must account for quantization error. Deploy only after checking accuracy and latency on the target execution provider. FP16 is reduced floating-point precision, not affine integer quantization.

## Architecture

```
X [N,256] -> MatMul W1 [256,256] -> Relu -> MatMul W2 [256,64] -> Y [N,64]
```

The baseline has 81,920 manually generated FP32 weights (327,680 raw bytes), IR 8 and opset 13. No training or pretrained download is required. This isolates quantization, not task accuracy. The four models have identical public FLOAT32 IO. The quantizer may introduce other operator domains and versions; inspect the actual output rather than assuming IR/opset remain unchanged.

| Model | Method | Weights / activations |
|---|---|---|
| quantization.onnx | FP32 baseline | FP32 / FP32 |
| dynamic_int8.onnx | Dynamic, per-channel | signed INT8 / runtime UINT8 |
| static_qdq.onnx | Static QDQ, per-tensor | signed INT8 / UINT8 |
| static_qoperator.onnx | Static QOperator, per-tensor | UINT8 / UINT8 |

QDQ inserts QuantizeLinear and DequantizeLinear boundaries; compatible runtime kernels may fuse them. QOperator uses operators such as QLinearMatMul. Dynamic uses DynamicQuantizeLinear and integer MatMul machinery. Actual graph structure is printed by inspection. QDQ and QOperator configurations intentionally differ in weight signedness for CPU compatibility, so this is not a controlled comparison of format alone. Only MatMul is selected for quantization.

## Mathematics

q = clip(round(x / s) + z, qmin, qmax), x_hat = s * (q - z).
Positive scale s determines resolution; integer zero point z maps real zero exactly. Round to nearest ties to even. Signed INT8 range [-128,127], signed INT4 [-8,7]. Symmetric example uses z=0 and s=max(abs(x))/127 (or /7 for INT4); all-zero tensors need a positive fallback scale. Asymmetric min-max mapping generally includes zero in the real range and uses s=(max-min)/(qmax-qmin), z=clip(round(qmin-min/s)). Clipping can exceed half a scale of error. Without clipping the rounding error is bounded by approximately s/2. Per-channel uses independent scales for channels, per-tensor uses a shared scale. Integer matrix products typically accumulate into wider integer types.

`math_utils.py` demonstrates affine INT8, INT4 packing (low nibble first, two's complement, pad odd length with zero), and FP16 rounding. These are standalone representation exercises, NOT actual FP16 or INT4 ONNX model exports. Modern ORT supports selected blockwise INT4 weight-only operators subject to runtime and opset compatibility; see official docs. Do not assume CPU FP16 or INT4 is faster.

## Setup and execution

Extract the ZIP under robotics/onnx, alongside common/. Back up any local quantization directory. No common changes or extra Python requirements beyond ONNX, ONNX Runtime, NumPy. Use a recent mutually compatible ONNX/ORT installation and matching native SDK.

```bash
cd ~/workspaces/embedded-systems-lab/robotics/onnx
unzip ~/Downloads/onnx_quantization_project.zip
cd 16_quantization
make setup
make generate
make inspect
make run MODE=python
make build
make run MODE=cpp
make test
../../.venvs/onnx/bin/python src/compare_results.py
```

Generator creates four models plus prepared.onnx, calibration.npy and text evaluation fixtures in model/. It uses seed 16 for weights, seed 160 for 64 calibration batches of 8 samples, and seed 161 for 32 held-out evaluation samples. Calibration uses bounded uniform synthetic inputs [-1,1], MinMax, and no labels. Shape inference preprocessing skips optional graph optimization to retain MatMul nodes. Real calibration should represent deployment data. No inference results are pre-generated.

Independent tests:

```bash
../../.venvs/onnx/bin/python src/math_utils.py
../../.venvs/onnx/bin/python src/test_math.py
g++ -std=c++17 -Wall -Wextra -pedantic src/test_quant.cpp -o /tmp/quant_math_test
/tmp/quant_math_test
```

## Verify and benchmark

NumPy produces an independent FP32 reference. Python compares all variants on the held-out batch of 32. C++ also checks batch 1. FP32 absolute and relative tolerance 1e-5; quantized normalized RMSE <= 0.10 (chosen educational budget, not a universal requirement). NRMSE here is RMSE divided by RMS of reference. Cross-language outputs for batch 32 compared with atol=rtol=1e-4. Different ORT versions/hardware can affect parity; investigate failures rather than silently relaxing limits. Real model validation needs task metrics (top-k accuracy, mAP, mask IoU, depth error, action error) on representative data.

Each session uses one CPU intra-op thread and all graph optimizations; 20 warmups and 200 timed calls for batch sizes 1 and 32. Python reports session creation, mean, p50, p95 and model size in build/quantization_benchmark.json. C++ reports size, p50, p95 and errors. Python uses interpolated percentiles; C++ uses nearest-rank p95, midpoint median. API overhead and output allocations included; excludes acquisition and preprocessing. No claim of speedup until measured. NRMSE in Python rows describes batch 32, not batch 1. Run repeated trials on idle target hardware. File size is not peak RAM. To investigate peak RSS on Linux, run `/usr/bin/time -v` on individual isolated programs; current programs load variants sequentially, so aggregate peak RSS cannot distinguish variants. Generated files live in model/ and build/; common clean behavior may leave auxiliary model files; remove generated files explicitly if needed, preserving .gitkeep.

## Experiments
1. Execute arithmetic tests; explain ties-to-even.
2. Quantize [-1,-0.3,0,0.3,1] with scale 1/127 and reconstruct.
3. Repeat with scale 1/7; compare errors.
4. Pack odd and even numbers of INT4 values; inspect byte count.
5. Compare FP16 round-trip errors with integer quantization.
6. Generate all four models; compare actual serialized sizes.
7. Inspect initializer types and operator counts.
8. Open QDQ and QOperator models in Netron; trace scales and zero points.
9. Compare dynamic and static quantization for the same evaluation inputs.
10. Change per_channel in dynamic quantization; regenerate and measure.
11. Reduce calibration batches; observe held-out error.
12. Narrow calibration to [-0.1,0.1] but retain evaluation range; observe clipping/error; failure is expected if budget exceeded.
13. Compare batch 1 and 32 latency; compute samples/sec = batch*1000/mean_ms.
14. Compare C++ and Python output files; investigate numerical differences.
15. Plan quantization of MobileNet or Depth Anything from earlier lessons using representative images and original task metrics, not random tensors.

## Knowledge questions
1. What is the difference between FP16 and INT8?
2. Why must scale be positive?
3. What does zero point represent?
4. Why does clipping occur?
5. Why are per-channel scales useful?
6. What does calibration measure?
7. How does dynamic quantization differ from static?
8. What is QDQ versus QOperator?
9. Why does model size reduction not guarantee speedup?
10. Why is numerical parity insufficient to establish real-world model accuracy?

## Robotics application
Measure numerical/task errors and end-to-end timing before replacing a model. Keep independently enforced actuator bounds and safety checks; do not infer safety from a quantization benchmark.

## References
- https://onnxruntime.ai/docs/performance/model-optimizations/quantization.html
- https://onnxruntime.ai/docs/performance/model-optimizations/float16.html
- https://onnx.ai/onnx/operators/onnx__QuantizeLinear.html
- https://netron.app/

## Verification status
Python syntax, seven NumPy tests and standalone C++ arithmetic tests passed in packaging environment. ONNX and ORT Python libraries and native SDK are absent here: model generation, calibration, runtime checks and native SDK compilation must be verified locally. No latency or actual model-size measurements claimed.
