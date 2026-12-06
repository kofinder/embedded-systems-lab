"""Measure session creation, first inference, warmed latency and I/O binding."""
from pathlib import Path
import json
import os
from time import perf_counter_ns
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
MODEL = ROOT / 'model/runtime.onnx'
ARTIFACTS = ROOT / 'build/runtime_artifacts'
W = np.array([[1, -1], [2, 0], [-1, 2]], dtype=np.float32)
B = np.array([0.5, -0.5], dtype=np.float32)

def sample(n):
    return np.ascontiguousarray(((np.arange(n*3, dtype=np.float32) + 6) % 11 - 5).reshape(n, 3))

def reference(x):
    return np.maximum(x @ W + B, 0)

def verify(y, expected):
    if y.shape != expected.shape or y.dtype != np.float32:
        raise RuntimeError(f'Wrong output: {y.shape}, {y.dtype}')
    np.testing.assert_allclose(y, expected, rtol=1e-5, atol=1e-6)

def timed(fn):
    start = perf_counter_ns()
    result = fn()
    return result, (perf_counter_ns()-start)/1e6

def benchmark(fn, n, expected, warmup=20, runs=200):
    for _ in range(warmup):
        fn()
    times = []
    for _ in range(runs):
        y, ms = timed(fn)
        times.append(ms)
    verify(y, expected)  # verification deliberately outside timed region
    mean = float(np.mean(times))
    return dict(mean_ms=mean, p50_ms=float(np.percentile(times, 50)),
                p95_ms=float(np.percentile(times, 95)), samples_per_s=n*1000/mean)

def main():
    import onnxruntime as ort
    ARTIFACTS.mkdir(parents=True, exist_ok=True)
    print('ORT:', ort.__version__, 'available providers:', ort.get_available_providers())
    if 'CPUExecutionProvider' not in ort.get_available_providers():
        raise RuntimeError('CPUExecutionProvider required for baseline')
    levels = ort.GraphOptimizationLevel
    configs = [('disabled_t1', levels.ORT_DISABLE_ALL, 1),
               ('basic_t1', levels.ORT_ENABLE_BASIC, 1),
               ('all_t1', levels.ORT_ENABLE_ALL, 1),
               ('all_t2', levels.ORT_ENABLE_ALL, 2)]
    results = []
    for name, level, threads in configs:
        opts = ort.SessionOptions()
        opts.graph_optimization_level = level
        opts.intra_op_num_threads = threads
        opts.execution_mode = ort.ExecutionMode.ORT_SEQUENTIAL
        opts.enable_mem_pattern = True
        opts.enable_cpu_mem_arena = True
        opts.optimized_model_filepath = str(ARTIFACTS / f'optimized_{name}.onnx')
        session, load_ms = timed(lambda: ort.InferenceSession(str(MODEL), sess_options=opts,
                                                             providers=['CPUExecutionProvider']))
        print(f'\n{name}: session creation + optimization + save = {load_ms:.3f} ms; {session.get_providers()}')
        for n in (1, 256):
            x = sample(n); expected = reference(x); feed = {'X': x}
            run = lambda: session.run(['Y'], feed)[0]
            y, first = timed(run); verify(y, expected)
            stats = benchmark(run, n, expected)
            row = dict(config=name, batch=n, mode='run', session_ms=load_ms, first_shape_ms=first, **stats)
            results.append(row); print(row)
            # CPU preallocated output, keep both NumPy buffers alive during binding.
            output = np.empty((n, 2), dtype=np.float32)
            binding = session.io_binding()
            binding.bind_cpu_input('X', x)
            binding.bind_output('Y', 'cpu', 0, np.float32, output.shape, output.ctypes.data)
            def bound_run():
                session.run_with_iobinding(binding)
                return output
            verify(bound_run(), expected)
            stats = benchmark(bound_run, n, expected)
            row = dict(config=name, batch=n, mode='io_binding', **stats)
            results.append(row); print(row)
            del binding
        del session
    # Separate profiling session: do not mix instrumentation with benchmark results.
    opts = ort.SessionOptions()
    opts.intra_op_num_threads = 1
    opts.graph_optimization_level = levels.ORT_ENABLE_ALL
    opts.enable_profiling = True
    opts.profile_file_prefix = str(ARTIFACTS / 'python_profile')
    session = ort.InferenceSession(str(MODEL), sess_options=opts, providers=['CPUExecutionProvider'])
    x = sample(256)
    try:
        for _ in range(5): verify(session.run(['Y'], {'X': x})[0], reference(x))
    finally:
        profile = Path(session.end_profiling())
    events = json.loads(profile.read_text())
    print('Profile:', profile, 'events:', len(events))
    for event in [e for e in events if e.get('cat') == 'Node'][:8]:
        print('  ', event.get('name'), 'duration_us=', event.get('dur'), 'provider=', event.get('args', {}).get('provider'))
    report = dict(ort_version=ort.__version__, cpu_count=os.cpu_count(), warmup=20, runs=200, results=results)
    (ARTIFACTS / 'benchmark_python.json').write_text(json.dumps(report, indent=2))
    print('Runtime verification: PASSED')

if __name__ == '__main__':
    main()
