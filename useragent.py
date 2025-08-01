import random
import threading
from faker import Faker
from datetime import datetime
import os

faker = Faker("en_US")
lock = threading.Lock()

# Devices
OS_WINDOWS = [
    'Windows NT 10.0; Win64; x64',
    'Windows NT 10.0; WOW64',
    'Windows NT 11.0; Win64; x64',
    'Windows NT 6.3; Win64; x64',
    'Windows NT 6.1; Win64; x64'
]

OS_MAC = [
    'Macintosh; Intel Mac OS X 10_15_7',
    'Macintosh; Intel Mac OS X 12_4',
    'Macintosh; Intel Mac OS X 13_2',
    'Macintosh; Apple Silicon Mac OS X 14_0'
]

OS_ANDROID = [
    'Linux; Android 14; Pixel 8 Pro',
    'Linux; Android 13; Pixel 7',
    'Linux; Android 12; Pixel 5',
    'Linux; Android 13; SM-G991U',          # Galaxy S21
    'Linux; Android 14; SM-S918U',          # Galaxy S23 Ultra
    'Linux; Android 13; SM-A716U',          # Galaxy A71
    'Linux; Android 13; OnePlus 10 Pro',
    'Linux; Android 12; Moto G Power',
    'Linux; Android 13; Nokia XR21',
    'Linux; Android 12; Pixel 6 Pro',
    'Linux; Android 11; SM-N986U'           # Galaxy Note20 Ultra
]

OS_IOS = [
    'iPhone; CPU iPhone OS 16_0 like Mac OS X',
    'iPhone; CPU iPhone OS 17_3 like Mac OS X',
    'iPad; CPU OS 15_6 like Mac OS X',
    'iPad; CPU OS 16_5 like Mac OS X',
    'iPhone; CPU iPhone OS 14_4 like Mac OS X',
    'iPod touch; CPU iPhone OS 14_8 like Mac OS X'
]

OS_SMART_TV = [
    'SmartTV; Tizen 6.0; Samsung SmartTV',
    'Linux; Android 11; BRAVIA 4K GB',       # Sony Android TV
    'webOS.TV; LG SmartTV',
    'Tizen 5.5; SAMSUNG SmartTV',
    'Roku/DVP-10.0 (10.0.0.4209)',
    'CrKey armv7l (Linux; Android 12) Cast'  # Chromecast
]

OS_GAME_CONSOLES = [
    'Xbox; Xbox Series X',
    'Xbox; Xbox One',
    'PlayStation 5',
    'PlayStation 4',
    'Nintendo Switch'
]

OS_OTHERS = [
    'Linux; CrOS x86_64 14588.123.0',                  # Chrome OS
    'Windows Phone 10.0; Android 6.0.1; Lumia 950',
    'BlackBerry; BB10'
]

# Versions
CHROME_VERSIONS = [f"{major}.0.{random.randint(1000,4999)}.{random.randint(100,300)}" for major in range(103, 121)]
FIREFOX_VERSIONS = [f"{ver}.0" for ver in range(90, 121)]
SAFARI_VERSIONS = [f"{random.randint(605, 607)}.{random.randint(1,50)}.{random.randint(1,50)}"]
EDGE_VERSIONS = [f"{ver}.0.{random.randint(1000,5000)}.{random.randint(100,300)}" for ver in range(90, 121)]

# Browsers
BROWSERS = ['chrome', 'firefox', 'safari', 'edge']

# File name
OUTPUT_FILE = "useragents_USA.txt"

# Clear previous file
open(OUTPUT_FILE, "w").close()

def generate_user_agent():
    browser = random.choice(BROWSERS)

    if browser == 'chrome':
        os_choice = random.choice(OS_WINDOWS + OS_ANDROID + OS_MAC)
        version = random.choice(CHROME_VERSIONS)
        return f"Mozilla/5.0 ({os_choice}) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/{version} Safari/537.36"

    elif browser == 'firefox':
        os_choice = random.choice(OS_WINDOWS + OS_MAC)
        version = random.choice(FIREFOX_VERSIONS)
        gecko_date = datetime.today().strftime("%Y%m%d")
        return f"Mozilla/5.0 ({os_choice}; rv:{version}) Gecko/{gecko_date} Firefox/{version}"

    elif browser == 'safari':
        os_choice = random.choice(OS_IOS + OS_MAC)
        safari_version = random.choice(SAFARI_VERSIONS)
        version = random.choice(["14.0", "15.0", "16.0", "17.0"])
        return f"Mozilla/5.0 ({os_choice}) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/{version} Safari/{safari_version}"

    elif browser == 'edge':
        os_choice = random.choice(OS_WINDOWS)
        version = random.choice(EDGE_VERSIONS)
        return f"Mozilla/5.0 ({os_choice}) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/{version} Safari/537.36 Edg/{version}"

def worker(num_to_generate):
    seen = set()
    with lock:
        file = open(OUTPUT_FILE, "a", encoding="utf-8")
    for _ in range(num_to_generate):
        while True:
            ua = generate_user_agent()
            if ua not in seen:
                seen.add(ua)
                with lock:
                    file.write(ua + "\n")
                break
    file.close()

def generate_bulk_useragents(total, threads=10):
    per_thread = total // threads
    remaining = total % threads

    thread_list = []
    for i in range(threads):
        count = per_thread + (1 if i < remaining else 0)
        t = threading.Thread(target=worker, args=(count,))
        thread_list.append(t)
        t.start()

    for t in thread_list:
        t.join()

    print(f"\n✅ Finished generating {total} unique USA-based user-agents → Saved to '{OUTPUT_FILE}'")

if __name__ == "__main__":
    # 👉 Customize your count here
    TOTAL_TO_GENERATE = 100000  # e.g., 10000, 50000, 100000
    THREADS = 20  # More threads = faster. 10–50 is usually ideal.

    generate_bulk_useragents(TOTAL_TO_GENERATE, THREADS)
