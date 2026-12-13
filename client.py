"""
Doc-MCP Client
===============
连接公司中央 Doc-MCP 服务器的客户端。
每位同事只需要这个文件夹，配上自己的 token 和服务器地址即可使用。

使用方式：
    cd MCP_Client_Docs
    python client.py                    # 交互模式
    python client.py --server http://IP:8814 --token 你的token

环境变量（二选一，命令行参数优先）：
    DOC_MCP_SERVER   服务器地址，如 http://192.168.1.100:8814
    DOC_MCP_TOKEN    你的个人访问 token（向管理员索取）

只使用 Python 标准库，无第三方依赖。
"""

import argparse
import json
import os
import sys
import urllib.request
import urllib.error

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stdin.reconfigure(encoding="utf-8", errors="replace")


class DocMcpClient:
    def __init__(self, server_url: str, token: str):
        self.server_url = server_url.rstrip("/")
        self.token = token
        self.request_id = 0

    def _post(self, payload: dict) -> dict:
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        req = urllib.request.Request(
            f"{self.server_url}/mcp",
            data=data,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.token}"
            },
            method="POST"
        )
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            body = json.loads(e.read().decode("utf-8"))
            raise ConnectionError(body.get("error", {}).get("message", f"HTTP {e.code}"))
        except urllib.error.URLError as e:
            raise ConnectionError(f"无法连接服务器 {self.server_url}: {e.reason}")

    def initialize(self) -> dict:
        self.request_id += 1
        resp = self._post({
            "jsonrpc": "2.0", "id": self.request_id,
            "method": "initialize",
            "params": {}
        })
        if "error" in resp:
            raise ConnectionError(resp["error"]["message"])
        return resp["result"]

    def list_tools(self) -> list:
        self.request_id += 1
        resp = self._post({"jsonrpc": "2.0", "id": self.request_id, "method": "tools/list"})
        return resp.get("result", {}).get("tools", [])

    def call_tool(self, name: str, arguments: dict) -> str:
        self.request_id += 1
        resp = self._post({
            "jsonrpc": "2.0", "id": self.request_id,
            "method": "tools/call",
            "params": {"name": name, "arguments": arguments}
        })
        if "error" in resp:
            return f"❌ {resp['error']['message']}"
        return resp["result"]["content"][0]["text"]


HELP_TEXT = """
可用命令：
  ls                    列出你有权访问的文档
  search <关键词>       搜索文档
  read <文件名>         读取文档全文
  summary <文件名>      生成文档摘要
  tools                 查看服务器提供的工具列表
  audit                 管理员查看审计日志
  help                  显示本帮助
  quit                  退出
"""


def interactive(client: DocMcpClient):
    try:
        info = client.initialize()
        print(f"✅ 已连接服务器: {info['serverInfo']['name']} v{info['serverInfo']['version']}\n")
    except ConnectionError as e:
        print(f"❌ 连接失败: {e}")
        return

    print(HELP_TEXT)
    while True:
        try:
            line = input("doc> ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not line:
            continue
        parts = line.split(maxsplit=1)
        cmd = parts[0].lower()
        arg = parts[1] if len(parts) > 1 else ""

        if cmd in ("quit", "exit", "q"):
            break
        elif cmd == "help":
            print(HELP_TEXT)
        elif cmd == "ls":
            print(client.call_tool("list_documents", {}))
        elif cmd == "search":
            if not arg:
                print("用法: search <关键词>")
            else:
                print(client.call_tool("search_documents", {"query": arg}))
        elif cmd == "read":
            if not arg:
                print("用法: read <文件名>")
            else:
                print(client.call_tool("read_document", {"filename": arg}))
        elif cmd == "summary":
            if not arg:
                print("用法: summary <文件名>")
            else:
                print(client.call_tool("summarize_document", {"filename": arg}))
        elif cmd == "tools":
            for t in client.list_tools():
                print(f"  - {t['name']}: {t['description']}")
        elif cmd == "audit":
            print(client.call_tool("get_audit_log", {}))
        else:
            print(f"未知命令 '{cmd}'，输入 help 查看帮助。")
    print("👋 已断开连接")


def main():
    parser = argparse.ArgumentParser(description="Doc-MCP 客户端")
    parser.add_argument("--server", default=os.environ.get("DOC_MCP_SERVER", ""),
                        help="服务器地址，如 http://192.168.1.100:8814")
    parser.add_argument("--token", default=os.environ.get("DOC_MCP_TOKEN", ""),
                        help="个人访问 token")
    args = parser.parse_args()

    if not args.server or not args.token:
        print("❌ 缺少配置。请设置环境变量或使用命令行参数：")
        print("   DOC_MCP_SERVER  → 服务器地址")
        print("   DOC_MCP_TOKEN   → 个人 token")
        print("或：python client.py --server http://IP:8814 --token xxx")
        sys.exit(1)

    client = DocMcpClient(args.server, args.token)
    interactive(client)


if __name__ == "__main__":
    main()
