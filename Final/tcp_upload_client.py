#!/usr/bin/env python3
"""期末考查 TCP 上传客户端，可在 H1 和 H5 上使用同一程序。

用法：
    python tcp_upload_client.py 10.26.48.98 --group 12 --file report.pdf

模拟错误摘要：
    python tcp_upload_client.py 10.26.48.98 --group 12 --file report_bad.pdf \
        --corrupt-digest
"""

from __future__ import annotations

import argparse
import hashlib
import json
import socket
import struct
from pathlib import Path


UPLOAD_MAGIC = b"UPL1"
RECEIPT_MAGIC = b"RCPT"
VERSION = 1

UPLOAD_HEADER = struct.Struct("!4sBHHQ32s")
RECEIPT_HEADER = struct.Struct("!4sI")
MAX_FILE_BYTES = 20 * 1024 * 1024


def recv_exact(connection: socket.socket, size: int) -> bytes:
    chunks: list[bytes] = []
    remaining = size
    while remaining > 0:
        chunk = connection.recv(min(remaining, 65536))
        if not chunk:
            raise ConnectionError("服务器在回执发送完成前关闭了连接")
        chunks.append(chunk)
        remaining -= len(chunk)
    return b"".join(chunks)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="TCP 文件上传客户端")
    parser.add_argument("host", help="收件程序所在主机 IP，例如 10.26.48.98")
    parser.add_argument("--port", type=int, default=50000, help="服务器 TCP 端口")
    parser.add_argument("--group", required=True, help="组号")
    parser.add_argument("--file", required=True, help="待上传 PDF 文件")
    parser.add_argument(
        "--corrupt-digest",
        action="store_true",
        help="发送故意损坏的 SHA-256，用于测试拒绝路径",
    )
    parser.add_argument("--timeout", type=float, default=30.0, help="超时秒数")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    file_path = Path(args.file)

    if not file_path.is_file():
        print(f"文件不存在：{file_path}")
        return 2
    if not file_path.name.lower().endswith(".pdf"):
        print("本实验只上传 PDF 文件")
        return 2

    file_size = file_path.stat().st_size
    if file_size > MAX_FILE_BYTES:
        print("文件超过 20 MiB 限制")
        return 2

    group_bytes = args.group.encode("utf-8")
    filename_bytes = file_path.name.encode("utf-8")
    if len(group_bytes) > 32 or len(filename_bytes) > 128:
        print("组号或文件名过长")
        return 2

    digest = hashlib.sha256()
    with file_path.open("rb") as source:
        for chunk in iter(lambda: source.read(65536), b""):
            digest.update(chunk)
    actual_digest = digest.digest()
    sent_digest = bytearray(actual_digest)
    if args.corrupt_digest:
        sent_digest[0] ^= 0x01
    sent_digest_bytes = bytes(sent_digest)

    print(f"文件：{file_path.name}")
    print(f"大小：{file_size} 字节")
    print(f"正确 SHA-256：{actual_digest.hex()}")
    print(f"发送 SHA-256：{sent_digest_bytes.hex()}")
    if args.corrupt_digest:
        print("模式：故意发送错误摘要")

    header = UPLOAD_HEADER.pack(
        UPLOAD_MAGIC,
        VERSION,
        len(group_bytes),
        len(filename_bytes),
        file_size,
        sent_digest_bytes,
    )

    with socket.create_connection((args.host, args.port), timeout=args.timeout) as client:
        client.settimeout(args.timeout)
        client.sendall(header)
        client.sendall(group_bytes)
        client.sendall(filename_bytes)
        with file_path.open("rb") as source:
            for chunk in iter(lambda: source.read(65536), b""):
                client.sendall(chunk)

        receipt_header = recv_exact(client, RECEIPT_HEADER.size)
        magic, payload_len = RECEIPT_HEADER.unpack(receipt_header)
        if magic != RECEIPT_MAGIC:
            raise ConnectionError("回执标识错误")
        payload = recv_exact(client, payload_len)
        receipt = json.loads(payload.decode("utf-8"))

    print("服务器回执：")
    print(json.dumps(receipt, ensure_ascii=False, indent=2))
    return 0 if receipt.get("status") == "accepted" else 1


if __name__ == "__main__":
    raise SystemExit(main())
