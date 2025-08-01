import random
from concurrent.futures import ThreadPoolExecutor
from faker import Faker

faker = Faker()
OUTPUT_FILE = "useragents_USA_android_ios.txt"
TOTAL = 20000
THREADS = 20

# Large pools for variation
ANDROID_DEVICES = [
    "Pixel 6", "Pixel 7", "Pixel 8 Pro", "Samsung Galaxy S22", "Samsung Galaxy S23 Ultra", "Samsung Galaxy Note 20",
    "OnePlus 11", "OnePlus 10 Pro", "Redmi Note 12", "Motorola Edge 30", "Nothing Phone 1", "Vivo X90 Pro", "Realme GT 3"
]
IOS_DEVICES = [
    "iPhone13,4", "iPhone14,2", "iPhone14,3", "iPhone14,5", "iPhone15,2", "iPhone15,3"
]

CHROME_VERSIONS = [f"{major}.0.{random.randint(5000, 7000)}.{random.randint(100, 300)}" for major in range(100, 130)]
SAFARI_VERSIONS = [f"{random.randint(600, 700)}.{random.randint(1, 9)}" for _ in range(100)]

seen_global = set()

def generate_android_useragent():
    android_version = f"{random.randint(9, 14)}"
    device = random.choice(ANDROID_DEVICES)
    chrome_version = random.choice(CHROME_VERSIONS)
    locale = random.choice(["en-US", "en-IN", "en-GB", "en-CA"])
    build = faker.bothify(text="??###")
    return f"Mozilla/5.0 (Linux; Android {android_version}; {device} Build/{build}) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/{chrome_version} Mobile Safari/537.36"

def generate_ios_useragent():
    ios_version = f"{random.randint(14, 17)}_{random.randint(0, 6)}"
    device = random.choice(IOS_DEVICES)
    safari_version = random.choice(SAFARI_VERSIONS)
    webkit_version = f"{random.randint(600, 700)}.{random.randint(1, 99)}"
    return f"Mozilla/5.0 (iPhone; CPU iPhone OS {ios_version} like Mac OS X) AppleWebKit/{webkit_version} (KHTML, like Gecko) Version/15.0 Mobile/15E148 Safari/{safari_version}"

def worker_generate(count_per_thread):
    local_seen = set()
    retries = 0
    max_retries = 10000

    while len(local_seen) < count_per_thread and retries < max_retries:
        ua = generate_android_useragent() if random.random() < 0.9 else generate_ios_useragent()
        if ua not in seen_global:
            seen_global.add(ua)
            local_seen.add(ua)
        else:
            retries += 1

    return list(local_seen)

def generate_bulk(total=20000, threads=20):
    batch_size = total // threads
    all_agents = []

    with ThreadPoolExecutor(max_workers=threads) as executor:
        futures = [executor.submit(worker_generate, batch_size) for _ in range(threads)]
        for future in futures:
            result = future.result()
            all_agents.extend(result)
            print(f"✅ Thread generated: {len(result)}")

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(all_agents))

    print(f"\n✅ Generated {len(all_agents)} unique user-agents and saved to {OUTPUT_FILE}")

if __name__ == "__main__":
    generate_bulk(total=TOTAL, threads=THREADS)
