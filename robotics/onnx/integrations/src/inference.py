"""Reuse one session; replay simulated sensor frames; measure valid-frame latency."""
import argparse
import csv
from pathlib import Path
from time import perf_counter_ns
import numpy as np
from pipeline import load_frames, preprocess, reference, postprocess

ROOT = Path(__file__).resolve().parents[1]

def make_runner(reference_only):
    if reference_only:
        return reference
    import onnxruntime as ort
    options = ort.SessionOptions()
    options.intra_op_num_threads = 1
    options.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
    session = ort.InferenceSession(str(ROOT/'model'/'integrations.onnx'), sess_options=options, providers=['CPUExecutionProvider'])
    inp, out = session.get_inputs(), session.get_outputs()
    if len(inp) != 1 or inp[0].name != 'X' or inp[0].type != 'tensor(float)' or list(inp[0].shape) != ['N', 3]:
        raise RuntimeError('Unexpected input interface')
    if [(v.name, v.type, list(v.shape)) for v in out] != [('score','tensor(float)',['N',1]), ('peak','tensor(float)',['N',1])]:
        raise RuntimeError('Unexpected output interface')
    if session.get_modelmeta().custom_metadata_map.get('lab.contract') != 'joint-error-v1':
        raise RuntimeError('Unexpected model contract')
    print('Providers:', session.get_providers())
    return lambda x: session.run(['score', 'peak'], {'X': x})

def process(frame, run):
    start = perf_counter_ns()
    try:
        x = preprocess(frame)
    except ValueError:
        return (frame.id, 'REJECTED', None, None, None, None)
    t = perf_counter_ns()
    outputs = run(x)
    end = perf_counter_ns()
    score, peak, status = postprocess(outputs)
    done = perf_counter_ns()
    for actual, expected in zip(outputs, reference(x)):
        np.testing.assert_allclose(actual, expected, rtol=1e-6, atol=1e-6)
    return (frame.id, status, score, peak, (end-t)/1e6, (done-start)/1e6)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--reference-only', action='store_true')
    parser.add_argument('--rounds', type=int, default=50)
    args = parser.parse_args()
    if args.rounds < 1:
        parser.error('rounds must be positive')
    frames = load_frames(ROOT/'data'/'sensor_frames.csv')
    run = make_runner(args.reference_only)
    # Warm up outside measurements; invalid frames still never reach inference.
    for _ in range(10):
        for frame in frames:
            process(frame, run)
    rows = [process(frame, run) for frame in frames]
    for frame, status, score, peak, *_ in rows:
        print(f'{frame},{status},' + ('' if score is None else f'{score:.6f},{peak:.6f}'))
    valid = [r for r in rows if r[4] is not None]
    if not valid:
        raise RuntimeError('No valid frames to benchmark')
    print(f'Valid={len(valid)} Rejected={len(rows)-len(valid)} Warnings={sum(r[1]=="WARNING" for r in rows)}')
    if args.reference_only:
        print('Reference-only replay: no ONNX execution or runtime benchmark')
        return
    measured = [process(frame, run) for _ in range(args.rounds) for frame in frames]
    measured = [r for r in measured if r[4] is not None]
    for i, label in [(4,'Inference'), (5,'Pipeline')]:
        times = np.array([r[i] for r in measured])
        p50, p95 = np.percentile(times, [50,95])
        print(f'{label} ms: n={len(times)} mean={times.mean():.6f} p50={p50:.6f} p95={p95:.6f}')
    dest = ROOT/'build'/'integration_artifacts'/'python_trace.csv'
    dest.parent.mkdir(parents=True, exist_ok=True)
    with dest.open('w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['frame','status','score','peak','inference_ms','pipeline_ms'])
        writer.writerows(rows)
    print(f'Trace: {dest}\nONNX integration verification: PASSED')

if __name__ == '__main__':
    main()
