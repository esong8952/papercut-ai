import urllib.request
import json
from pathlib import Path

api_key = (Path(__file__).parent / "新建 文本文档 (4).txt").read_text(encoding="utf-8").strip()

url = "https://yunwu.ai/v1/images/generations"
payload = json.dumps({
    "model": "gpt-image-2",
    "prompt": "a cute cat",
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

req = urllib.request.Request(url, data=payload, headers=headers, method="POST")
try:
    with urllib.request.urlopen(req, timeout=30) as resp:
        print(f"状态码: {resp.status}")
        data = json.loads(resp.read().decode("utf-8"))
        print(json.dumps(data, indent=2, ensure_ascii=False)[:500])
except Exception as e:
    print(f"错误: {e}")
