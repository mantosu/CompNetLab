#!/usr/bin/env python3
"""期末考查 TCP 收件程序，在 H4 上运行。

应用层报文格式：
    固定报头（网络字节序，49 字节）
        4s  magic          b"UPL1"
        B   version        1
        H   group_len      组号 UTF-8 字节数
        H   filename_len   文件名 UTF-8 字节数
        Q   file_size      文件内容字节数
        32s sha256         文件 SHA-256 原始摘要
    变长字段
        group              group_len 字节
        filename           filename_len 字节
        file_content       file_size 字节

回执报文格式：
    固定报头（网络字节序，8 字节）
        4s  magic          b"RCPT"
        I   payload_len    JSON 字节数
    变长字段
        JSON                UTF-8 编码的回执内容
"""

from __future__ import annotations

import argparse
import hashlib
import hmac
import json
import re
import socket
import struct
import uuid
from pathlib import Path


UPLOAD_MAGIC = b"UPL1"
RECEIPT_MAGIC = b"RCPT"
VERSION = 1

UPLOAD_HEADER = struct.Struct("!4sBHHQ32s")
RECEIPT_HEADER = struct.Struct("!4sI")

MAX_GROUP_BYTES = 32
MAX_FILENAME_BYTES = 128
MAX_FILE_BYTES = 20 * 1024 * 1024


class ProtocolError(Exception):
    """报文格式或边界不符合约定。"""


def recv_exact(connection: socket.socket, size: int) -> bytes:
    """从 TCP 字节流中精确读取 size 字节。"""
    chunks: list[bytes] = []
    remaining = size
    while remaining > 0:
        try:
            chunk = connection.recv(min(remaining, 65536))
        except socket.timeout as exc:
            raise ProtocolError("读取超时") from exc
        if not chunk:
            raise ProtocolError("连接在完整收到报文前关闭")
        chunks.append(chunk)
        remaining -= len(chunk)
    return b"".join(chunks)


def send_receipt(connection: socket.socket, receipt: dict) -> None:
    """发送长度明确的 JSON 回执。"""
    payload = json.dumps(
        receipt, ensure_ascii=False, separators=(",", ":")
    ).encode("utf-8")
    connection.sendall(RECEIPT_HEADER.pack(RECEIPT_MAGIC, len(payload)))
    connection.sendall(payload)


def unique_output_path(directory: Path, filename: str) -> Path:
    """避免同名报告互相覆盖。"""
    candidate = directory / filename
    if not candidate.exists():
        return candidate
    stem, suffix = Path(filename).stem, Path(filename).suffix
    index = 1
    while True:
        candidate = directory / f"{stem}_{index}{suffix}"
        if not candidate.exists():
            return candidate
        index += 1


def validate_group(group: str) -> None:
    if not re.fullmatch(r"[0-9A-Za-z_-]{1,32}", group):
        raise ProtocolError("组号只能包含英文字母、数字、下划线和连字符")


def validate_filename(filename: str) -> None:
    if not filename or len(filename.encode("utf-8")) > MAX_FILENAME_BYTES:
        raise ProtocolError("文件名为空或过长")
    if Path(filename).name != filename or "/" in filename or "\\" in filename:
        raise ProtocolError("文件名不能包含路径")
    if not filename.lower().endswith(".pdf"):
        raise ProtocolError("本实验只接收 PDF 文件")


def receive_upload(connection: socket.socket, root: Path) -> dict:
    """接收并校验一次上传，返回待发送的回执。"""
    header = recv_exact(connection, UPLOAD_HEADER.size)
    magic, version, group_len, filename_len, file_size, expected_digest = (
        UPLOAD_HEADER.unpack(header)
    )

    if magic != UPLOAD_MAGIC or version != VERSION:
        raise ProtocolError("上传报头标识或版本错误")
    if not (1 <= group_len <= MAX_GROUP_BYTES):
        raise ProtocolError("组号长度非法")
    if not (1 <= filename_len <= MAX_FILENAME_BYTES):
        raise ProtocolError("文件名长度非法")
    if file_size > MAX_FILE_BYTES:
        raise ProtocolError("文件超过 20 MiB 限制")

    metadata = recv_exact(connection, group_len + filename_len)
    try:
        group = metadata[:group_len].decode("utf-8")
        filename = metadata[group_len:].decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ProtocolError("组号或文件名不是合法 UTF-8") from exc

    validate_group(group)
    validate_filename(filename)

    group_dir = root / group
    group_dir.mkdir(parents=True, exist_ok=True)
    temp_path = group_dir / f".{uuid.uuid4().hex}.uploading"
    received_digest = hashlib.sha256()
    remaining = file_size

    try:
        with temp_path.open("wb") as output:
            while remaining > 0:
                try:
                    chunk = connection.recv(min(remaining, 65536))
                except socket.timeout as exc:
                    raise ProtocolError("接收文件内容超时") from exc
                if not chunk:
                    raise ProtocolError("文件内容尚未接收完，连接已关闭")
                output.write(chunk)
                received_digest.update(chunk)
                remaining -= len(chunk)

        actual_digest = received_digest.digest()
        if not hmac.compare_digest(actual_digest, expected_digest):
            temp_path.unlink(missing_ok=True)
            return {
                "status": "rejected",
                "result": "未提交",
                "group": group,
                "filename": filename,
                "reason": "sha256_mismatch",
                "sent_sha256": expected_digest.hex(),
                "actual_sha256": actual_digest.hex(),
            }

        final_path = unique_output_path(group_dir, filename)
        temp_path.replace(final_path)
        return {
            "status": "accepted",
            "result": "提交成功",
            "group": group,
            "filename": filename,
            "bytes": file_size,
            "sha256": actual_digest.hex(),
            "saved_as": str(final_path),
        }
    finally:
        temp_path.unlink(missing_ok=True)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="TCP 文件收件程序")
    parser.add_argument("--host", default="0.0.0.0", help="监听地址")
    parser.add_argument("--port", type=int, default=50000, help="监听端口")
    parser.add_argument(
        "--output", default="received_files", help="保存通过校验文件的目录"
    )
    parser.add_argument(
        "--timeout", type=float, default=30.0, help="单个连接的读写超时（秒）"
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    output_root = Path(args.output)
    output_root.mkdir(parents=True, exist_ok=True)

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((args.host, args.port))
        server.listen(5)
        print(
            f"TCP receiver listening on {args.host}:{args.port}; "
            f"saving files under {output_root.resolve()}"
        )

        while True:
            try:
                connection, peer = server.accept()
            except KeyboardInterrupt:
                print("\nReceiver stopped by user.")
                break
            with connection:
                connection.settimeout(args.timeout)
                print(f"Connection from {peer[0]}:{peer[1]}")
                try:
                    receipt = receive_upload(connection, output_root)
                except (ProtocolError, OSError) as exc:
                    receipt = {
                        "status": "rejected",
                        "result": "未提交",
                        "reason": "protocol_error",
                        "message": str(exc),
                    }
                try:
                    send_receipt(connection, receipt)
                except OSError:
                    pass
                print(json.dumps(receipt, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
