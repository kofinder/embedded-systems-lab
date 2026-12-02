# 03 — Practice exercises

| Stage | Task | Expected learning |
|---|---|---|
| 1 | Run `python src/observation_example.py`; change red and blue coordinates in `scene` calls | HWC, dtype, indexing and normalization |
| 2 | Run `python src/action_example.py`; change the instruction but keep the image | Language-conditioned target selection |
| 3 | Change current state; predict the sign of each displacement | Action semantics |
| 4 | Run `make dataset`, `make generate`, `make train`; inspect the CSV | Weights, bias, loss and behavior cloning |
| 5 | Run `make run MODE=python`; vary the initial state | Feedback and termination |
| 6 | Run `make run MODE=cpp` and `make test` | C++ inference and parity |
| 7 | Try invalid instructions and nonfinite actions in tests | Rejection and bounds |
| 8 | Install ONNX dependencies and run `make export` | Graph export and runtime parity |
| 9 | Extend the observation to a third color in both languages | Shared tensor contract changes |
| 10 | Design a multi-step action tensor [1,H,2] on paper | Action chunking and timing |

## Questions

- Why does the observation have eight values while the fused tensor has four?
- What happens when the instruction changes without changing the image?
- Why keep action bounds outside the learned model?
- What is the difference between CSV weights and an ONNX graph?
- Why would a real model require a calibrated camera and a specific robot action convention?

## Next milestones

1. ONNX Runtime inference in C++ with the same named tensors and parity tests.
2. Real image processing and a compatible VLM processor/encoder; measure shape, dtype and latency.
3. Study a pretrained VLA such as OpenVLA in its documented runtime, then examine action normalization and embodiment compatibility.
4. Simulator integration with action validation; ROS 2 integration later, never direct model-to-hardware control without independent safeguards.
