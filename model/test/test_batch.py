"""
批量推理测试 — 直接 POST ZIP 到 Flask 接口
用法: python test_batch.py [模型名]
默认:  python test_batch.py BIT
"""

import sys
import os
import requests

# ZIP 文件路径（相对于当前文件上级目录）
ZIP_PATH = os.path.join(os.path.dirname(__file__), "..", "data (2).zip")
OUT_DIR = os.path.join(os.path.dirname(__file__), "output")

MODEL_NAME = sys.argv[1] if len(sys.argv) > 1 else "BIT"
BASE_URL = os.environ.get("FLASK_URL", "http://localhost:5000")


def main():
    url = f"{BASE_URL}/predict/{MODEL_NAME}/batch"

    print(f"[TEST] 模型: {MODEL_NAME}")
    print(f"[TEST] 端点: {url}")
    print(f"[TEST] 文件: {os.path.abspath(ZIP_PATH)}")

    if not os.path.isfile(ZIP_PATH):
        print(f"[FAIL] 找不到 ZIP: {ZIP_PATH}")
        sys.exit(1)

    with open(ZIP_PATH, "rb") as f:
        print("[TEST] 正在上传并推理...")
        resp = requests.post(url, files={"zip_file": f})

    if resp.status_code != 200:
        try:
            err = resp.json()
            print(f"[FAIL] HTTP {resp.status_code}: {err.get('message', resp.text)}")
        except Exception:
            print(f"[FAIL] HTTP {resp.status_code}: {resp.text}")
        sys.exit(1)

    # 保存返回的 ZIP
    os.makedirs(OUT_DIR, exist_ok=True)
    out_path = os.path.join(OUT_DIR, f"{MODEL_NAME}_result.zip")
    with open(out_path, "wb") as f:
        f.write(resp.content)

    print(f"[OK] 推理完成，结果保存在: {out_path}")

    # 列出 ZIP 内容
    try:
        import zipfile
        with zipfile.ZipFile(out_path, 'r') as zf:
            names = zf.namelist()
            masks = sum(1 for n in names if n.startswith("result/"))
            heatmaps = sum(1 for n in names if n.startswith("heatmap/"))
            print(f"[INFO] ZIP 内容: {len(names)} 个文件 (掩码 {masks}, 热力图 {heatmaps})")
            for n in sorted(names)[:10]:
                info = zf.getinfo(n)
                print(f"        {n}  ({info.file_size} bytes)")
            if len(names) > 10:
                print(f"        ... 共 {len(names)} 个")
    except Exception as e:
        print(f"[WARN] 读取 ZIP 失败: {e}")


if __name__ == "__main__":
    main()
