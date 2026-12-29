import os
import time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from math import isqrt

def count_primes(start, end):
    count = 0
    for number in range(max(start, 2), end):
        if number == 2:
            count += 1
            continue
        if number % 2 == 0:
            continue
        for divisor in range(3, isqrt(number) + 1, 2):
            if number % divisor == 0:
                break
        else:
            count += 1

    return count


def count_parallel(n, workers, chunks, executor_class):
    bounds = [i * n // chunks for i in range(chunks + 1)]
    with executor_class(max_workers=workers) as pool:
        results = pool.map(count_primes, bounds[:-1], bounds[1:])
        return sum(results)



if __name__ == "__main__":
    n = 5_000_000
    cpu_count = os.cpu_count() or 1
    print(f"CPU count: {cpu_count}")

    start = time.perf_counter()
    result = count_primes(0, n)
    elapsed = time.perf_counter() - start
    print(f"Sequential: {result}, {elapsed:.3f} s")

    for executor in (ThreadPoolExecutor, ProcessPoolExecutor):
        print(f"\n{executor.__name__}")

        for workers in (2, 4, cpu_count):
            start = time.perf_counter()
            result = count_parallel(n, workers, 100, executor)
            elapsed = time.perf_counter() - start
            print(f"Workers: {workers}, result: {result}, time: {elapsed:.3f} s")

    print("\nChunk comparison")

    for chunks in (4, 100, 10_000):
        start = time.perf_counter()
        result = count_parallel(n, cpu_count, chunks, ProcessPoolExecutor)
        elapsed = time.perf_counter() - start

        print(f"Chunks: {chunks}, result: {result}, time: {elapsed:.3f} s")