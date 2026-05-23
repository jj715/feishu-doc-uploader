"""
飞书文档上传脚本
用法: 修改下方 TITLE 和 CONTENT，直接运行
"""
import urllib.request, json, sys, time
sys.stdout.reconfigure(encoding="utf-8")

# 配置信息（请替换为你自己的凭证）
APP_ID = "your_app_id"
APP_SECRET = "your_app_secret"

# 文档标题
TITLE = "我的文档标题"

# 文档内容（块列表）
CONTENT = [
    {"block_type": 2, "text": {"elements": [{"text_run": {"content": "文档标题", "text_element_style": {"bold": True}}}], "style": {}}},
    {"block_type": 2, "text": {"elements": [{"text_run": {"content": "这是正文内容。"}}], "style": {}}},
    {"block_type": 12, "bullet": {"elements": [{"text_run": {"content": "列表项 1"}}]}},
    {"block_type": 12, "bullet": {"elements": [{"text_run": {"content": "列表项 2"}}]}},
]

def get_token():
    """获取飞书访问令牌"""
    req = urllib.request.Request(
        "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal",
        data=json.dumps({"app_id": APP_ID, "app_secret": APP_SECRET}).encode(),
        headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req) as r:
        return json.load(r)["tenant_access_token"]

def create_document(token, title):
    """创建飞书文档"""
    body = json.dumps({"title": title}).encode()
    req = urllib.request.Request(
        "https://open.feishu.cn/open-apis/docx/v1/documents",
        data=body, method="POST",
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json; charset=utf-8"}
    )
    with urllib.request.urlopen(req) as r:
        return json.load(r)["data"]["document"]["document_id"]

def upload_blocks(token, doc_id, blocks):
    """批量上传内容块"""
    for i in range(0, len(blocks), 50):
        batch = blocks[i:i+50]
        body = json.dumps({"children": batch, "index": -1}).encode()
        req = urllib.request.Request(
            f"https://open.feishu.cn/open-apis/docx/v1/documents/{doc_id}/blocks/{doc_id}/children",
            data=body, method="POST",
            headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json; charset=utf-8"}
        )
        with urllib.request.urlopen(req) as r:
            result = json.load(r)
        print(f"上传进度: {min(i+50, len(blocks))}/{len(blocks)}")
        time.sleep(0.5)

def main():
    print("正在获取访问令牌...")
    token = get_token()
    print("令牌获取成功")
    
    print("正在创建文档...")
    doc_id = create_document(token, TITLE)
    print(f"文档已创建: {doc_id}")
    
    print("正在上传内容...")
    upload_blocks(token, doc_id, CONTENT)
    
    print(f"\n完成! 文档链接: https://feishu.cn/docx/{doc_id}")

if __name__ == "__main__":
    main()
