import requests
from user_agents import parse as ua_parse
import threading
from queue import Queue

INPUT_FILE = "useragents_USA_android_ios.txt"
PREMIUM_FILE = "premium_useragents.txt"
NON_PREMIUM_FILE = "non_premium_useragents.txt"
THREAD_COUNT = 80  # Adjust based on CPU/UA count

q = Queue()
lock = threading.Lock()

# Keywords for basic USA check
def is_usa_ua(ua_string):
    keywords = ['en-US', 'Windows NT', 'Macintosh', 'iPhone', 'iPad', 'Android']
    return any(k in ua_string for k in keywords)

def classify_useragent(ua_string):
    try:
        parsed_ua = ua_parse(ua_string)

        if not parsed_ua.is_pc and not parsed_ua.is_mobile:
            return "❌ Dead/Spoofed"

        if not is_usa_ua(ua_string):
            return "⚠️ Non-USA or Suspicious"

        headers = {'User-Agent': ua_string}
        response = requests.get("https://httpbin.org/user-agent", headers=headers, timeout=5)

        if response.status_code == 200 and ua_string in response.text:
            if parsed_ua.browser.family in ["Chrome", "Firefox", "Edge", "Safari"] and parsed_ua.os.family in ["Windows", "Mac OS X", "iOS", "Android"]:
                return "✅ Premium / Realistic"
            else:
                return "⚠️ Real but Non-Premium"
        else:
            return "❌ Dead/Blocked"
    except Exception:
        return "❌ Dead/Error"

def worker():
    while not q.empty():
        idx, ua = q.get()
        result = classify_useragent(ua)

        with lock:
            print(f"[{idx}] {result} → {ua}")
            if result.startswith("✅"):
                with open(PREMIUM_FILE, "a", encoding="utf-8") as f:
                    f.write(ua + "\n")  # Only pure UA
            else:
                with open(NON_PREMIUM_FILE, "a", encoding="utf-8") as f:
                    f.write(f"[{idx}] {result} → {ua}\n")

        q.task_done()

def check_bulk_useragents_multithreaded(input_file=INPUT_FILE, threads=THREAD_COUNT):
    # Clear both output files
    open(PREMIUM_FILE, "w").close()
    open(NON_PREMIUM_FILE, "w").close()

    with open(input_file, "r", encoding="utf-8") as infile:
        lines = [line.strip() for line in infile if line.strip()]
        for idx, ua in enumerate(lines, 1):
            q.put((idx, ua))

    for _ in range(min(threads, q.qsize())):
        t = threading.Thread(target=worker)
        t.daemon = True
        t.start()

    q.join()
    print(f"\n✅ Done. {len(lines)} UAs processed.")
    print(f"✅ Premium → {PREMIUM_FILE}")
    print(f"⚠️ Others → {NON_PREMIUM_FILE}")

if __name__ == "__main__":
    check_bulk_useragents_multithreaded()
