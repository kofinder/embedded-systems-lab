# Project 09 — Reinforcement learning policy inference

## Run
```bash
./run.sh
```
Python trains a real tabular Q-learning agent (no PyTorch or simulator dependency); exports Q values using one-hot observations and MatMul. C++ greedily selects the larger action value. Expected state sequence 0 -> 1 -> 2 -> 3 -> 4 -> 5 -> 6 in six steps. This is a toy discrete environment, not a learned humanoid policy.

Learn state, observation, action, reward, terminal state, exploration, discount and policy. Change step cost or discount and inspect Q values. The training and inference environments must use identical state/action conventions.
