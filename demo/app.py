import asyncio
import time

def slow_math():
    return sum(i * i for i in range(3_000_000))

async def waiter():
    await asyncio.sleep(0.5)

async def blocker():
    time.sleep(0.3)  # deliberately freezes the event loop

async def main():
    for _ in range(5):
        slow_math()
        await asyncio.gather(waiter(), blocker())

if __name__ == "__main__":
    asyncio.run(main())
