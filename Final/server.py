"""H4 收件端。运行 python server.py，按 Ctrl+C 停止。"""

import hashlib
import json
from pathlib import Path
import re
import socket
import struct


ADDRESS = ("10.26.48.98", 5000)
INBOX = Path(__file__).resolve().parent / "received"
MAX_FILE = 10 * 1024 * 1024


def recv_exact(conn, size):
    """TCP 没有报文边界，每次最多读取本字段还缺的字节数。"""
    data = bytearray()
    while len(data) < size:
        chunk = conn.recv(min(65536, size - len(data)))
        if not chunk:
            raise ValueError(f"连接提前关闭，本段仅收到 {len(data)}/{size} 字节")
        data.extend(chunk)
    return data


def save_pdf(group, name, data):
    """仅保存校验通过的文件，重复上传时保留旧文件。"""
    stem = f"{group}_{Path(name).stem}"
    index = 0
    while True:
        suffix = f"_{index}" if index else ""
        target = INBOX / f"{stem}{suffix}.pdf"
        try:
            output = target.open("xb")
        except FileExistsError:
            index += 1
            continue
        try:
            with output:
                output.write(data)
        except OSError:
            target.unlink(missing_ok=True)
            raise
        return target.name


def receive(conn):
    group = None
    try:
        # 开头 4 字节按网络字节序表示 JSON 长度，随后是 JSON 和 PDF 原始字节。
        length, = struct.unpack("!I", recv_exact(conn, 4))
        if not 1 <= length <= 4096:
            raise ValueError("报文头长度应为 1 到 4096 字节")
        header = json.loads(recv_exact(conn, length).decode("utf-8"))
        if not isinstance(header, dict):
            raise ValueError("报文头应为 JSON 对象")
        if type(header.get("group")) is not int or not 1 <= header["group"] <= 27:
            raise ValueError("组号应为 1 到 27 的整数")
        group = header["group"]
        name, size = header.get("filename"), header.get("size")
        # 只接受单个文件名，排除路径分隔符、盘符和控制字符。
        if not isinstance(name, str) or not re.fullmatch(r"[\w .()（）-]{1,96}\.pdf", name, re.I):
            raise ValueError("文件名不符合要求，请使用 H1.pdf 等简单名称")
        if type(size) is not int or not 0 < size <= MAX_FILE:
            raise ValueError("文件不能为空或超过 10 MiB")

        print(f"第 {group} 组，文件 {name}，声明长度 {size} 字节")
        data = recv_exact(conn, size)
        digest = hashlib.sha256(data).hexdigest()
        print(f"实收 {len(data)} 字节，计算出的 SHA-256 为 {digest}")
        if digest != header.get("sha256"):
            raise ValueError("SHA-256 校验失败")
        if not data.startswith(b"%PDF-"):
            raise ValueError("缺少 PDF 文件头")
        saved = save_pdf(group, name, data)
        return {"group": group, "result": "OK", "message": f"已保存 {saved}"}
    except (ValueError, OSError, RecursionError) as error:
        return {"group": group, "result": "FAIL", "message": f"未提交，{error}"}


def main():
    INBOX.mkdir(exist_ok=True)
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.bind(ADDRESS)
        server.listen()
        print(f"正在监听 {ADDRESS[0]}:{ADDRESS[1]}，按 Ctrl+C 停止")
        print(f"收件目录为 {INBOX}")
        while True:
            conn, peer = server.accept()
            with conn:
                conn.settimeout(30)
                print(f"\n客户端 {peer[0]}:{peer[1]} 已连接")
                reply = json.dumps(receive(conn), ensure_ascii=False)
                print(f"回执 {reply}")
                payload = reply.encode("utf-8")
                try:
                    conn.sendall(struct.pack("!I", len(payload)) + payload)
                except OSError as error:
                    print(f"回执发送失败，{error}")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n收件端已停止")
    except OSError as error:
        raise SystemExit(f"收件端出错，{error}。请检查 H4 网卡地址、端口和收件目录。")
