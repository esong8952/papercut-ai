import urllib.request
import json
import ssl
import sys
import time
from pathlib import Path

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

api_key = (Path(__file__).parent / "新建 文本文档 (4).txt").read_text(encoding="utf-8").strip()

proxy_support = urllib.request.ProxyHandler({
    "http": "http://127.0.0.1:7897",
    "https": "http://127.0.0.1:7897"
})
opener = urllib.request.build_opener(proxy_support)
urllib.request.install_opener(opener)

payload = json.dumps({
    "model": "gpt-image-2",
    "prompt": "cat",
    "n": 1,
    "size": "1024x1024",
    "quality": "low",
    "format": "jpeg"
}).encode("utf-8")

headers = {
    "Content-Type": "application/json",
    "Accept": "application/json",
    "Authorization": f"Bearer {api_key}"
}

url = "https://yunwu.ai/v1/images/generations"
print(f"测试2: urlopen timeout=30 (代理 7897)")
sys.stdout.flush()
t = time.time()
req = urllib.request.Request(url, data=payload, headers=headers)
try:
    resp = urllib.request.urlopen(req, context=ctx, timeout=30)
    print(f"  状态: {resp.status}, 耗时{time.time()-t:.1f}s")
    print(f"  响应: {resp.read().decode('utf-8')[:300]}")
except Exception as e:
    print(f"  失败 ({time.time()-t:.1f}s): {type(e).__name__}: {e}")
