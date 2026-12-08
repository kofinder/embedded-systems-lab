from pathlib import Path
import numpy as np
from vla_core import scene, observe, fuse, advance, COMMANDS, teacher
ROOT = Path(__file__).resolve().parents[1]

def predict(observation, params):
    return params[:, :4] @ fuse(observation) + params[:, 4]

def main():
    params = np.loadtxt(ROOT / 'model/tiny_vla.csv', delimiter=',', dtype=np.float32)
    for command in COMMANDS:
        state = np.zeros(2, dtype=np.float32)
        for step in range(20):
            obs = observe(scene(), command, state)
            raw = predict(obs, params)
            if np.max(np.abs(teacher(obs))) < 0.01:
                print(f'{command}: reached target at step {step}, state={state}')
                break
            state = advance(state, raw)
            print(f'{command}: step={step + 1} state={state}')
        else:
            raise RuntimeError('simulation did not converge; stopped')

if __name__ == '__main__':
    main()
