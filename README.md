# Doc-MCP Client：公司文档查询客户端

![cover](cover.svg)

连接公司中央 Doc-MCP 服务器的轻量客户端。每位同事只需要这个文件夹，
配上自己的 token 和服务器地址就能搜索、阅读、摘要公司文档。

> 配套服务器仓库（管理员部署用）：[MCP_Server_Docs](https://github.com/Zhangke9/MCP_Server_Docs)

## 安装

只需要 Python 3.10+，无任何第三方依赖：

```bash
git clone https://github.com/Zhangke9/MCP_Client_Docs.git
cd MCP_Client_Docs
```

## 配置

向管理员索取两个信息：服务器地址和你的个人 token。然后设置环境变量：

```powershell
# Windows PowerShell
$env:DOC_MCP_SERVER = "http://192.168.1.100:8814"   # 换成你公司的服务器 IP
$env:DOC_MCP_TOKEN = "tok_你的个人token"
python client.py
```

```bash
# Linux / macOS
export DOC_MCP_SERVER=http://192.168.1.100:8814
export DOC_MCP_TOKEN=tok_你的个人token
python client.py
```

或者直接在命令行传参（不需要环境变量）：

```bash
python client.py --server http://192.168.1.100:8814 --token tok_你的个人token
```

## 使用

连接成功后进入交互模式：

```
doc> ls                # 列出你有权访问的文档
doc> search 薪酬       # 搜索关键词
doc> read salary_policy.txt
doc> summary budget_2026.txt
doc> quit
```

你只能看到管理员分配给你的分类下的文档——其他分类的文档即使搜索也不会出现，
也无法通过猜测文件名来读取（服务器端会拒绝）。

## 作为 MCP 工具接入 AI 助手

如果你想让 WorkBuddy / Claude Desktop 等 AI 助手也能查文档，可以配置 MCP server
指向这台服务器。客户端内置的 `DocMcpClient` 类也可以直接 import 到你自己的
Python 脚本里，作为库使用：

```python
from client import DocMcpClient

c = DocMcpClient("http://192.168.1.100:8814", "tok_xxx")
c.initialize()
print(c.call_tool("search_documents", {"query": "预算"}))
```

## 安全说明

- 你的 token 是你的身份凭证，不要分享给别人
- 所有查询都在服务器端记录审计日志
- 客户端本身不存储任何文档，断开连接后本地不留痕
