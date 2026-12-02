# 01 — VLA fundamentals

## Observation, instruction, state, action

The observation is the information available to a policy at a particular time. A policy predicts an action, not necessarily a final goal. The robot or simulator changes state, produces another observation and repeats. This is closed-loop inference.

A VLM typically maps image + language to text or multimodal features. A VLA is trained to produce robot actions or action representations. Language may be tokenized; images may be patch embeddings; some architectures add proprioceptive state. A learned policy can produce continuous vectors, discrete action tokens, distributions, or chunks of future actions.

Example of a real robot action convention: [dx,dy,dz,droll,dpitch,dyaw,gripper]. This is only illustrative. A real model's units, coordinate frame, orientation parameterization, normalization and gripper convention depend on its training data. Never assume a universal 7D format.

## The small project

1. Construct an RGB image with red and blue pixels.
2. Extract normalized x,y coordinates from each color channel (not a learned vision encoder).
3. Encode the exact supported text as a one-hot vector (not an LLM tokenizer).
4. Concatenate vision, instruction and robot state into an 8-element float32 observation.
5. Select the requested object with multiplication and addition; append the current robot state.
6. Predict displacement using a learned affine layer: a = Wz + b. W has shape [2,4]; b has shape [2].
7. Clip each predicted component to +/-1/7 and update the simulated position within [0,1].

## Behavior cloning

A synthetic teacher computes target - current_state. Sample observations and corresponding teacher actions, minimize mean squared error between predicted and teacher actions, then check unseen samples. This is supervised imitation learning, not reinforcement learning. The teacher uses known synthetic object positions; real demonstration data is much more complex.

## Operators to recognize from ONNX

Slice selects fields, Mul applies language gates, Add combines coordinates, Concat builds fused features, and an affine operation (e.g. Gemm or MatMul + Add) predicts actions. The actual exported graph may differ after optimization. Bounding and simulator stepping are outside the model.

## Action representation and time

The example output has shape [2]. A model predicting a sequence of H actions with D dimensions can have output [B,H,D]. A robot deployment needs to define when each action is executed, which frame it belongs to and when to stop. A new observation after every step can reduce accumulated error, but cannot guarantee safety.
