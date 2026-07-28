import subprocess
import json
import sys
import base64
from datetime import datetime

base_dir = r"D:\des\PR\ljy\ai"

prompt_file = sys.argv[1] if len(sys.argv) > 1 else rf"{base_dir}\新建 文本文档 (3).txt"
with open(prompt_file, "r", encoding="utf-8") as f:
    prompt = f.read().strip()

with open(rf"{base_dir}\新建 文本文档 (4).txt", "r", encoding="utf-8") as f:
    api_key = f.read().strip()

payload = json.dumps({
    "model": "gpt-image-2",
    "prompt": prompt,
    "n": 1,
    "size": "2048x2048",
    "quality": "high",
    "format": "png"
}, ensure_ascii=False)

proxy = ["-x", "http://127.0.0.1:7897"]
use_proxy = False

def do_request(proxy_args):
    return subprocess.run([
        "curl.exe", "-k", "-s",
        "--connect-timeout", "30", "--max-time", "300",
        "-H", "Content-Type: application/json",
        "-H", f"Authorization: Bearer {api_key}",
        "-d", payload,
        "https://yunwu.ai/v1/images/generations"
    ] + (proxy_args if use_proxy else []), capture_output=True, text=True, encoding="utf-8")

print(f"2K (2048x2048) high quality, 直连, 等待最多300s...")
sys.stdout.flush()

result = do_request([])

if result.returncode != 0 or not result.stdout.strip():
    print(f"直连失败, 尝试代理...")
    sys.stdout.flush()
    result = do_request(proxy)
    if result.returncode != 0 or not result.stdout.strip():
        print(f"curl失败: {result.stderr[:500]}")
        sys.exit(1)

data = json.loads(result.stdout)

if "data" in data and len(data["data"]) > 0:
    item = data["data"][0]
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")

    if "url" in item:
        print(f"图片URL: {item['url']}")
        out_dir = base_dir
        path = rf"{out_dir}\generated_image_{ts}.png"
        dl = subprocess.run([
            "curl.exe", "-k", "-s", "-L",
            "--connect-timeout", "30", "--max-time", "120",
            "-o", path, item["url"]
        ], capture_output=True, text=True)
        if dl.returncode != 0:
            dl = subprocess.run([
                "curl.exe", "-x", "http://127.0.0.1:7897", "-k", "-s", "-L",
                "--connect-timeout", "30", "--max-time", "120",
                "-o", path, item["url"]
            ], capture_output=True, text=True)
        if dl.returncode == 0:
            print(f"已保存: {path}")
        else:
            print(f"下载失败: {dl.stderr[:500]}")
    elif "b64_json" in item:
        img = base64.b64decode(item["b64_json"])
        out_dir = base_dir
        path = rf"{out_dir}\generated_image_{ts}.png"
        with open(path, "wb") as f:
            f.write(img)
        print(f"已保存: {path}")
    else:
        print(json.dumps(data, indent=2, ensure_ascii=False)[:800])
else:
    print(json.dumps(data, indent=2, ensure_ascii=False)[:800])
