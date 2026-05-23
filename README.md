# 飞书文档自动化上传工具

一个基于飞书开放平台 API 的文档自动化上传工具，实现将结构化内容自动创建并上传至飞书云文档。

## 功能特性

- ✅ 自动获取飞书访问令牌
- ✅ 创建飞书云文档
- ✅ 支持文本段落和无序列表
- ✅ 批量上传内容（每批最多 50 个块）
- ✅ 可集成至 AI Agent 或自动化工作流

## 快速开始

### 前置条件

- 飞书开放平台应用（已开通 `docx:document` 权限）
- App ID 和 App Secret

### 使用方法

```python
# 运行上传脚本
python upload_to_feishu.py
```

或参考 `AGENT_INSTRUCTIONS_feishu_upload.md` 中的详细说明。

## API 调用流程

```
获取 Token → 创建文档 → 内容转 Block → 批量上传 → 返回文档链接
```

## 支持的内容类型

| Block Type | 类型 | 说明 |
|------------|------|------|
| 2 | text | 文本段落 |
| 12 | bullet | 无序列表项 |

## 项目结构

```
feishu-doc-uploader/
├── README.md                           # 项目说明
├── AGENT_INSTRUCTIONS_feishu_upload.md # 技能包详细文档
├── upload_to_feishu.py                 # 上传脚本
└── examples/                           # 示例代码
```

## 应用场景

1. **AI Agent 集成** - 作为 AI 助手的技能包
2. **自动化报告** - 定期生成报告并上传
3. **内容迁移** - 批量迁移本地文档
4. **知识库建设** - 自动化构建团队知识库

## 许可证

MIT License

## 贡献

欢迎提交 Issue 和 Pull Request！
