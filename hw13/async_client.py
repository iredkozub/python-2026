import asyncio
import random
import time
from contextlib import nullcontext

async def fake_api(request_id):
    delay = random.uniform(0.1, 2.0)
    await asyncio.sleep(delay)
    if random.random() < 0.1:
        raise ConnectionError(f"запрос {request_id}: сервер вернул 500")

    return {"id": request_id, "delay": round(delay, 2)}


async def fetch_with_retry(request_id, semaphore=None):
    delays = (0, 0.1, 0.2, 0.4)
    if semaphore is None:
        semaphore = nullcontext()
    for retries, delay in enumerate(delays):
        if delay:
            await asyncio.sleep(delay)
        try:
            async with semaphore:
                result = await asyncio.wait_for(fake_api(request_id), timeout=1)

            return result, retries
        except (ConnectionError, TimeoutError):
            continue

    return None, len(delays) - 1


async def main():
    start = time.perf_counter()
    semaphore = asyncio.Semaphore(5)
    tasks = [fetch_with_retry(i, semaphore) for i in range(1, 51)]
    results = await asyncio.gather(*tasks)
    elapsed = time.perf_counter() - start
    successful = sum(result is not None for result, _ in results)
    failed = len(results) - successful
    retries = sum(count for _, count in results)

    print(f"Successful: {successful}")
    print(f"Failed: {failed}")
    print(f"Retries: {retries}")
    print(f"Time: {elapsed:.3f} s")

if __name__ == "__main__":
    asyncio.run(main())