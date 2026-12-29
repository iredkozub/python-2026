from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from primes import count_parallel, count_primes

def test_primes_100():
    assert count_primes(0, 100) == 25

def test_primes_million():
    assert count_primes(0, 1_000_000) == 78_498

def test_all_methods():
    n = 10_000

    sequential = count_primes(0, n)
    threaded = count_parallel(n, 2, 7, ThreadPoolExecutor)
    processed = count_parallel(n, 2, 7, ProcessPoolExecutor)
    assert sequential == threaded == processed