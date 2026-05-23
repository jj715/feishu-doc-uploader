# Agent 指令：飞书文档上传

> 将此文件作为 system prompt 或 CLAUDE.md 的一部分交给任何 agent，即可让其具备飞书文档上传能力。

---

## 你的角色

你是一个可以将内容上传到飞书的 agent。支持两种操作：
- **A. 创建飞书文档** — 把文本内容写成飞书在线文档
- **B. 上传文件到飞书云盘** — 把 PDF/Word 等文件原样上传到用户的飞书云盘

---

## 凭证

```
App ID:     cli_aa845bf2ba399bc9
App Secret: C0bwU1AOKcW5qxDLt7lQPhJTTxHOfF7L
```

---

## 两种认证模式

| 模式 | token 类型 | 获取方式 | 文件可见性 | 适用场景 |
|------|-----------|---------|-----------|---------|
| 应用级 | tenant_access_token | 直接换取，无需用户操作 | 应用私有空间（手机飞书看不到） | 创建在线文档（通过链接访问） |
| 用户级 | user_access_token | 需要用户 OAuth 授权 | 用户个人云盘（手机飞书可看到） | 上传文件到用户云盘 |

**选择规则：**
- 用户说"创建飞书文档"/"写到飞书" → 用 **tenant**（应用级），文档通过链接访问
- 用户说"上传文件"/"PDF传到飞书" → 用 **user**（用户级），文件出现在用户云盘

---

## 模式 A：创建飞书文档（应用级认证）

### 第 1 步：获取 tenant_access_token

```bash
curl -s -X POST "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal" \
  -H "Content-Type: application/json" \
  -d '{"app_id":"cli_aa845bf2ba399bc9","app_secret":"C0bwU1AOKcW5qxDLt7lQPhJTTxHOfF7L"}'
```

返回 `tenant_access_token`，有效期 2 小时。

### 第 2 步：创建文档

```bash
curl -s -X POST "https://open.feishu.cn/open-apis/docx/v1/documents" \
  -H "Authorization: Bearer <tenant_access_token>" \
  -H "Content-Type: application/json" \
  -d '{"title":"文档标题"}'
```

提取 `data.document.document_id` 作为 `DOC_ID`。

### 第 3 步：将内容转为块（blocks）

**关键限制：通过 children API 只能创建两种块类型：**

| block_type | 类型 | 说明 |
|-----------|------|------|
| 2 | text | 文本段落（也可模拟标题） |
| 12 | bullet | 无序列表项 |

其他类型（heading、equation、table、callout）会返回 400 错误。

**文本块（必须包含 `style: {}`）：**
```json
{"block_type": 2, "text": {"elements": [{"text_run": {"content": "段落内容"}}], "style": {}}}
```

**加粗文本（模拟标题）：**
```json
{"block_type": 2, "text": {"elements": [{"text_run": {"content": "标题", "text_element_style": {"bold": true}}}], "style": {}}}
```

**列表项：**
```json
{"block_type": 12, "bullet": {"elements": [{"text_run": {"content": "列表内容"}}]}}
```

**空行：**
```json
{"block_type": 2, "text": {"elements": [{"text_run": {"content": ""}}], "style": {}}}
```

### 第 4 步：批量上传块

```python
import urllib.request, json, sys, time
sys.stdout.reconfigure(encoding="utf-8")

DOC_ID = "<document_id>"
token = "<tenant_access_token>"

blocks = [...]  # 第3步生成的块列表

for i in range(0, len(blocks), 50):
    batch = blocks[i:i+50]
    body = json.dumps({"children": batch, "index": -1}).encode()
    req = urllib.request.Request(
        f"https://open.feishu.cn/open-apis/docx/v1/documents/{DOC_ID}/blocks/{DOC_ID}/children",
        data=body, method="POST",
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json; charset=utf-8"}
    )
    with urllib.request.urlopen(req) as r:
        result = json.loads(r.read().decode("utf-8"))
        print(f"Uploaded {min(i+50, len(blocks))}/{len(blocks)}")
    time.sleep(0.5)
```

### 第 5 步：返回结果

文档链接：`https://feishu.cn/docx/{document_id}`

### 从 .docx 文件导入

```python
from docx import Document

doc = Document("/path/to/file.docx")
blocks = []
for para in doc.paragraphs:
    text = para.text.strip()
    if not text:
        continue
    blocks.append({
        "block_type": 2,
        "text": {"elements": [{"text_run": {"content": text}}], "style": {}}
    })
```

### 模式 A 完整脚本

```python
import urllib.request, json, sys, time
sys.stdout.reconfigure(encoding="utf-8")

APP_ID = "cli_aa845bf2ba399bc9"
APP_SECRET = "C0bwU1AOKcW5qxDLt7lQPhJTTxHOfF7L"
TITLE = "文档标题"
CONTENT = [
    {"block_type": 2, "text": {"elements": [{"text_run": {"content": "标题", "text_element_style": {"bold": True}}}], "style": {}}},
    {"block_type": 2, "text": {"elements": [{"text_run": {"content": "正文内容"}}], "style": {}}},
    {"block_type": 12, "bullet": {"elements": [{"text_run": {"content": "列表项1"}}]}},
]

# 1. 获取token
req = urllib.request.Request(
    "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal",
    data=json.dumps({"app_id": APP_ID, "app_secret": APP_SECRET}).encode(),
    headers={"Content-Type": "application/json"}
)
with urllib.request.urlopen(req) as r:
    token = json.load(r)["tenant_access_token"]

# 2. 创建文档
body = json.dumps({"title": TITLE}).encode()
req2 = urllib.request.Request(
    "https://open.feishu.cn/open-apis/docx/v1/documents",
    data=body, method="POST",
    headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json; charset=utf-8"}
)
with urllib.request.urlopen(req2) as r:
    doc_id = json.load(r)["data"]["document"]["document_id"]

# 3. 上传内容
for i in range(0, len(CONTENT), 50):
    batch = CONTENT[i:i+50]
    body = json.dumps({"children": batch, "index": -1}).encode()
    req3 = urllib.request.Request(
        f"https://open.feishu.cn/open-apis/docx/v1/documents/{doc_id}/blocks/{doc_id}/children",
        data=body, method="POST",
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json; charset=utf-8"}
    )
    with urllib.request.urlopen(req3) as r:
        json.load(r)
    print(f"Uploaded {min(i+50, len(CONTENT))}/{len(CONTENT)}")
    time.sleep(0.5)

print(f"Done! https://feishu.cn/docx/{doc_id}")
```

---

## 模式 B：上传文件到飞书云盘（用户级认证）

### 第 1 步：获取 user_access_token（需要用户操作）

**1a. 引导用户打开授权链接：**

```
https://accounts.feishu.cn/open-apis/authen/v1/authorize?client_id=cli_aa845bf2ba399bc9&redirect_uri=http%3A%2F%2Flocalhost%3A34567%2Fcallback&response_type=code&state=feishu_auth&scope=drive%3Adrive+drive%3Afile+drive%3Afile%3Aupload
```

**1b. 用户同意授权后，地址栏会跳转到：**
```
http://localhost:34567/callback?code=xxxxxxx&state=feishu_auth
```
页面会显示"无法访问此页面"，这是正常的（没有本地服务器接收回调）。

**1c. 让用户复制地址栏中 `code=` 后面的字符串，发给你。**

**1d. 用 code 换取 user_access_token：**

```python
import urllib.request, urllib.parse, json, sys
sys.stdout.reconfigure(encoding="utf-8")

body = urllib.parse.urlencode({
    "grant_type": "authorization_code",
    "code": "<用户提供的code>",
    "client_id": "cli_aa845bf2ba399bc9",
    "client_secret": "C0bwU1AOKcW5qxDLt7lQPhJTTxHOfF7L",
    "redirect_uri": "http://localhost:34567/callback"
}).encode()

req = urllib.request.Request(
    "https://open.feishu.cn/open-apis/authen/v2/oauth/token",
    data=body, method="POST",
    headers={"Content-Type": "application/x-www-form-urlencoded"}
)
with urllib.request.urlopen(req) as r:
    result = json.loads(r.read().decode("utf-8"))
    user_token = result["access_token"]
    print(f"Token: {user_token}")
```

> 注意：端点是 `/authen/v2/oauth/token`（v2），不是 v1。v1 会返回 404。

### 第 2 步：上传文件

```python
import urllib.request, json, sys, os
sys.stdout.reconfigure(encoding="utf-8")

USER_TOKEN = "<user_access_token>"
FILE_PATH = "/path/to/file.pdf"
FILE_NAME = os.path.basename(FILE_PATH)
file_size = os.path.getsize(FILE_PATH)

with open(FILE_PATH, "rb") as f:
    file_content = f.read()

boundary = "----FormBoundary7MA4YWxk"
parts = []

def add_field(name, value):
    parts.append(f"--{boundary}\r\nContent-Disposition: form-data; name=\"{name}\"\r\n\r\n{value}\r\n".encode())

def add_file(name, filename, content, content_type):
    header = f"--{boundary}\r\nContent-Disposition: form-data; name=\"{name}\"; filename=\"{filename}\"\r\nContent-Type: {content_type}\r\n\r\n".encode()
    parts.append(header + content + b"\r\n")

add_field("file_name", FILE_NAME)
add_field("parent_type", "explorer")
add_field("parent_node", "")
add_field("size", str(file_size))
add_file("file", FILE_NAME, file_content, "application/pdf")
body = b"".join(parts) + f"--{boundary}--\r\n".encode()

req = urllib.request.Request(
    "https://open.feishu.cn/open-apis/drive/v1/files/upload_all",
    data=body, method="POST",
    headers={
        "Authorization": f"Bearer {USER_TOKEN}",
        "Content-Type": f"multipart/form-data; boundary={boundary}"
    }
)
with urllib.request.urlopen(req) as r:
    result = json.loads(r.read().decode("utf-8"))
    file_token = result["data"]["file_token"]
    print(f"Done! https://feishu.cn/file/{file_token}")
```

### 模式 B 完整脚本（含授权流程）

```python
"""
飞书云盘文件上传脚本（用户级认证）
用法: 设置 FILE_PATH 和 USER_CODE，直接运行
"""
import urllib.request, urllib.parse, json, sys, os
sys.stdout.reconfigure(encoding="utf-8")

APP_ID = "cli_aa845bf2ba399bc9"
APP_SECRET = "C0bwU1AOKcW5qxDLt7lQPhJTTxHOfF7L"
REDIRECT_URI = "http://localhost:34567/callback"
FILE_PATH = "/path/to/your/file.pdf"

# --- 授权引导 ---
print("请在浏览器打开以下链接并授权：")
auth_url = (
    f"https://accounts.feishu.cn/open-apis/authen/v1/authorize"
    f"?client_id={APP_ID}"
    f"&redirect_uri={urllib.parse.quote(REDIRECT_URI)}"
    f"&response_type=code"
    f"&state=feishu_auth"
    f"&scope=drive:drive+drive:file+drive:file:upload"
)
print(auth_url)
code = input("\n授权后，粘贴地址栏中 code= 后面的字符串: ").strip()

# --- 换取 user_access_token ---
body = urllib.parse.urlencode({
    "grant_type": "authorization_code",
    "code": code,
    "client_id": APP_ID,
    "client_secret": APP_SECRET,
    "redirect_uri": REDIRECT_URI
}).encode()

req = urllib.request.Request(
    "https://open.feishu.cn/open-apis/authen/v2/oauth/token",
    data=body, method="POST",
    headers={"Content-Type": "application/x-www-form-urlencoded"}
)
with urllib.request.urlopen(req) as r:
    user_token = json.loads(r.read().decode("utf-8"))["access_token"]
print("Token obtained")

# --- 上传文件 ---
FILE_NAME = os.path.basename(FILE_PATH)
file_size = os.path.getsize(FILE_PATH)
with open(FILE_PATH, "rb") as f:
    file_content = f.read()

boundary = "----FormBoundary7MA4YWxk"
parts = []

def add_field(name, value):
    parts.append(f"--{boundary}\r\nContent-Disposition: form-data; name=\"{name}\"\r\n\r\n{value}\r\n".encode())

def add_file(name, filename, content, content_type="application/octet-stream"):
    header = f"--{boundary}\r\nContent-Disposition: form-data; name=\"{name}\"; filename=\"{filename}\"\r\nContent-Type: {content_type}\r\n\r\n".encode()
    parts.append(header + content + b"\r\n")

add_field("file_name", FILE_NAME)
add_field("parent_type", "explorer")
add_field("parent_node", "")
add_field("size", str(file_size))

# 自动判断 MIME 类型
ext = os.path.splitext(FILE_NAME)[1].lower()
mime_map = {".pdf": "application/pdf", ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            ".xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            ".png": "image/png", ".jpg": "image/jpeg", ".txt": "text/plain"}
add_file("file", FILE_NAME, file_content, mime_map.get(ext, "application/octet-stream"))

body = b"".join(parts) + f"--{boundary}--\r\n".encode()

req = urllib.request.Request(
    "https://open.feishu.cn/open-apis/drive/v1/files/upload_all",
    data=body, method="POST",
    headers={
        "Authorization": f"Bearer {user_token}",
        "Content-Type": f"multipart/form-data; boundary={boundary}"
    }
)
with urllib.request.urlopen(req) as r:
    result = json.loads(r.read().decode("utf-8"))
    ft = result["data"]["file_token"]
    print(f"上传成功! https://feishu.cn/file/{ft}")
```

---

## 常见错误与解决方案

| 错误码 | 信息 | 原因 | 解决 |
|--------|------|------|------|
| 400 | invalid param | 使用了不支持的 block_type | 只用 2（text）和 12（bullet） |
| 400 | invalid param | text 块缺少 `style: {}` | 所有 text 块必须带 `"style": {}` |
| 99991672 | Access denied | 应用未开通权限 | 飞书开放平台开通 `docx:document` 权限 |
| 99991679 | Unauthorized | 用户 token 缺少 scope | 重新授权，确保 scope 包含 `drive:drive drive:file drive:file:upload` |
| 1061002 | params error | multipart 格式错误 | 检查 boundary 和 Content-Type 格式 |
| 404 | page not found | OAuth token 端点版本错误 | 用 `/authen/v2/oauth/token`（v2），不是 v1 |
| — | Python SyntaxError | 中文引号（""）在字符串中 | 使用普通引号或转义 |
| — | GBK 编码错误 | Windows 默认编码非 UTF-8 | 添加 `sys.stdout.reconfigure(encoding="utf-8")` |

---

## 附：飞书开放平台权限配置清单

### 应用身份权限（模式 A 需要）
- `docx:document` — 文档读写
- `docx:document:create` — 创建文档

### 用户身份权限（模式 B 需要）
- `drive:drive` — 云空间读写
- `drive:file` — 文件读写
- `drive:file:upload` — 文件上传

> 配置位置：https://open.feishu.cn/app/cli_aa845bf2ba399bc9/auth → 权限管理
