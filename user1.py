import random
import threading
from datetime import datetime
from faker import Faker

faker = Faker("en_US")
lock = threading.Lock()
seen_global = set()

OUTPUT_FILE = "useragents_USA3.txt"
open(OUTPUT_FILE, "w").close()

# Expanded Android pool: minimum 30–40 models
OS_ANDROID = [
    *["Linux; Android 14; Pixel 8 Pro", "Linux; Android 13; Pixel 7", "Linux; Android 12; Pixel 6"],
    *[f"Linux; Android {random.choice([11,12,13,14])}; Model_{i}" for i in range(1, 38)]
]

OS_WINDOWS = [
    'Windows NT 10.0; Win64; x64',
    'Windows NT 11.0; Win64; x64',
    'Windows NT 6.1; Win64; x64',
    'Windows NT 6.3; Win64; x64',
    'Windows NT 10.0; WOW64'
]

OS_IOS = [
    'iPhone; CPU iPhone OS 17_5 like Mac OS X',
    'iPhone; CPU iPhone OS 16_6 like Mac OS X',
    'iPad; CPU OS 16_4 like Mac OS X',
    # more iOS models...
]

OS_MAC = [
    'Macintosh; Intel Mac OS X 13_5',
    'Macintosh; Apple Silicon Mac OS X 14_0'
]

OS_OTHER = [
    'SmartTV; Tizen 6.0; Samsung SmartTV',
    'webOS.TV; LG SmartTV',
    'PlayStation 5',
    'Xbox; Xbox Series X',
    'Nintendo Switch'
]

BROWSER_POOLS = {
    'chrome': lambda os_choice: f"Mozilla/5.0 ({os_choice}) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/{random.randint(103,120)}.0.{random.randint(1000,4999)}.{random.randint(100,300)} Safari/537.36",
    'firefox': lambda os_choice: f"Mozilla/5.0 ({os_choice}; rv={random.randint(90,120)}.0) Gecko/{datetime.today().strftime('%Y%m%d')} Firefox/{random.randint(90,120)}.0",
    'safari': lambda os_choice: f"Mozilla/5.0 ({os_choice}) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/{random.choice(['14.0','15.0','16.0','17.0'])} Safari/{random.randint(605,607)}.{random.randint(1,50)}.{random.randint(1,50)}",
    'edge': lambda os_choice: f"Mozilla/5.0 ({os_choice}) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/{random.randint(90,120)}.0.{random.randint(1000,5000)}.{random.randint(100,300)} Safari/537.36 Edg/{random.randint(90,120)}.0.{random.randint(1000,5000)}.{random.randint(100,300)}"
}

DEVICE_WEIGHTS = {
    'android': 0.90,
    'windows': 0.05,
    'others': 0.05
}

def pick_os_group():
    r = random.random()
    if r < DEVICE_WEIGHTS['android']:
        return 'android'
    elif r < DEVICE_WEIGHTS['android'] + DEVICE_WEIGHTS['windows']:
        return 'windows'
    else:
        return 'others'

def generate_user_agent():
    group = pick_os_group()
    if group == 'android':
        os_choice = random.choice(OS_ANDROID)
    elif group == 'windows':
        os_choice = random.choice(OS_WINDOWS)
    else:
        os_choice = random.choice(OS_IOS + OS_MAC + OS_OTHER)
    browser = random.choice(list(BROWSER_POOLS.keys()))
    return BROWSER_POOLS[browser](os_choice)

def worker(gen_count, max_retries=1000):
    generated = 0
    retries = 0
    while generated < gen_count and retries < max_retries:
        ua = generate_user_agent()
        with lock:
            if ua not in seen_global:
                seen_global.add(ua)
                with open(OUTPUT_FILE, "a", encoding="utf-8") as f:
                    f.write(ua + "\n")
                generated += 1
            else:
                retries += 1
    if retries >= max_retries:
        print(f"⚠️ Worker reached retry limit; generated {generated}/{gen_count}")

def generate_bulk(total, threads=10):
    per = total // threads
    rem = total % threads
    threads_list = []
    for i in range(threads):
        count = per + (1 if i < rem else 0)
        t = threading.Thread(target=worker, args=(count,))
        threads_list.append(t)
        t.start()
    for t in threads_list:
        t.join()
    print(f"✅ Generated {len(seen_global)} unique user‑agents ({total} target).")

if __name__ == "__main__":
    generate_bulk(total=100000, threads=20)
