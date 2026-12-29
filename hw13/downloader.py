import random
import time
from concurrent.futures import ThreadPoolExecutor

def fetch(url):
    time.sleep(random.uniform(0.1, 0.5))
    if random.random() < 0.1:
        raise ConnectionError(f"не удалось загрузить {url}")
    return len(url) * 100


def _download(url):
    try:
        return url, fetch(url)
    except Exception as error:
        return url, f"error: {error}"

def download_all(urls, max_workers):
    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        return dict(pool.map(_download, urls))

if __name__ == "__main__":
    urls = [f"https://example.com/page/{i}" for i in range(1, 51)]

    for workers in (1, 5, 20, 50):
        start = time.perf_counter()
        results = download_all(urls, workers)
        elapsed = time.perf_counter() - start

        print(f"max_workers={workers}: {elapsed:.3f} s")