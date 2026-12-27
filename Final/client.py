"""H1 和 H5 共用的客户端。示例命令为 python client.py H1.pdf。"""

import argparse
import hashlib
import json
from pathlib import Path
import re
import socket
import struct


ADDRESS = ("10.26.48.98", 5000)
GROUP = 6
MAX_FILE = 10 * 1024 * 1024


def recv_exact(conn, size):
    """分段接收回执，直到读满约定的字节数。"""
    data = bytearray()
    while len(data) < size:
        chunk = conn.recv(size - len(data))
        if not chunk:
            raise ValueError("连接提前关闭，回执不完整")
        data.extend(chunk)
    return data


def main():
    parser = argparse.ArgumentParser(description="通过 TCP 向 H4 上传 PDF 实验报告")
    parser.add_argument("file", type=Path, help="要上传的小型 PDF 文件")
    parser.add_argument("--bad-hash", action="store_true", help="故意发错误摘要，演示拒收")
    args = parser.parse_args()
    if not re.fullmatch(r"[\w .()（）-]{1,96}\.pdf", args.file.name, re.I):
        raise ValueError("请将文件命名为 H1.pdf 或 H5.pdf 等简单名称")
    with args.file.open("rb") as source:
        data = source.read(MAX_FILE + 1)
    if len(data) > MAX_FILE or not data.startswith(b"%PDF-"):
        raise ValueError("请选择不超过 10 MiB 且以 %PDF- 开头的 PDF 文件")

    digest = hashlib.sha256(data).hexdigest()
    print(f"文件 {args.file.name} 共 {len(data)} 字节，实际 SHA-256 为 {digest}")
    if args.bad_hash:
        # 只改摘要的首位，确保与真实值不同，保留原文件内容。
        digest = ("1" if digest[0] == "0" else "0") + digest[1:]
        print(f"故意发送错误摘要 {digest}")
    header = {"group": GROUP, "filename": args.file.name, "size": len(data), "sha256": digest}
    payload = json.dumps(header, ensure_ascii=False).encode("utf-8")
    with socket.create_connection(ADDRESS, timeout=30) as conn:
        print(f"已连接 {ADDRESS[0]}:{ADDRESS[1]}，本机源端口为 {conn.getsockname()[1]}")
        # !I 表示 4 字节大端无符号整数，长度按 UTF-8 编码后的字节数计算。
        conn.sendall(struct.pack("!I", len(payload)) + payload)
        conn.sendall(data)
        length, = struct.unpack("!I", recv_exact(conn, 4))
        if not 1 <= length <= 4096:
            raise ValueError("回执长度不合法")
        reply = json.loads(recv_exact(conn, length).decode("utf-8"))
    if not isinstance(reply, dict) or reply.get("group") != GROUP:
        raise ValueError("回执格式或组号不正确")
    print("服务器回执", json.dumps(reply, ensure_ascii=False))
    return 0 if reply.get("result") == "OK" else 1


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ValueError, OSError) as error:
        raise SystemExit(f"上传出错，{error}")
