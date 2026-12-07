import json
import statistics
import sys
import time
import tracemalloc

from app.orders import parse_orders

SAMPLE = [f"{i},item{i},{i % 5 + 1},{i * 0.5 + 1}" for i in range(5000)]
RUNS = 200

parse_orders(SAMPLE)  # warm-up

# 1: time parse_orders 200 times (ms)
times = []
for _ in range(RUNS):
    start = time.perf_counter()
    parse_orders(SAMPLE)
    times.append((time.perf_counter() - start) * 1000)

# 2: percentiles (sorted; p95 of 200 values is index int(0.95*200)-1)
times.sort()
p95 = times[int(0.95 * RUNS) - 1]
p99 = times[int(0.99 * RUNS) - 1]

# peak memory measured in its own run so tracemalloc overhead does not skew timings
tracemalloc.start()
parse_orders(SAMPLE)
peak_kb = tracemalloc.get_traced_memory()[1] / 1024
tracemalloc.stop()

# 3: write JSON
result = {"p95_ms": p95, "p99_ms": p99, "mean_ms": statistics.mean(times), "peak_kb": peak_kb}
with open(sys.argv[1], "w") as f:
    json.dump(result, f)
print(json.dumps({k: round(v, 3) for k, v in result.items()}))
