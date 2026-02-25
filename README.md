# 🐦 X Security + AI Intelligence System

自动化构建你的安全+AI情报追踪体系，第一时间获取零日漏洞、模型发布、威胁情报。

## 🚀 快速开始

### 方式一：自动化（推荐）

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 配置凭证
cp .env.example .env
# 编辑 .env 填入你的 X 账号密码

# 3. 运行自动化
python main.py --setup
```

### 方式二：手动指南

```bash
# 生成完整账号清单（CSV）
python main.py --csv

# 查看详细手动操作指南
python main.py --guide
```

## 📁 项目结构

```
x-security-ai-tracker/
├── main.py              # 主程序入口
├── x_client.py          # Playwright自动化客户端
├── data/
│   └── accounts.py     # 账号数据库（Top 100+）
├── requirements.txt     # Python依赖
├── .env.example         # 环境变量模板
└── README.md            # 本文件
```

## ⚡ 功能

- [x] 自动登录 X
- [x] 自动创建4个分类List
- [x] 生成CSV导入文件
- [x] 详细手动操作指南
- [x] Cookie保存/加载（复用会话）

## ⚠️ 注意事项

1. **X的API限制**：自动化添加账号到List需要复杂的UI交互，建议手动添加
2. **登录验证**：X可能会要求邮箱验证或手机验证码，首次登录建议使用 headless=false 模式
3. **账号安全**：建议使用小号进行自动化操作

## 📊 账号统计

- 网络安全博主/研究员：~20人
- 网络安全公司/组织：~15个
- AI影响者：~20人
- AI公司/实验室：~15个
- **总计**：~70+ 账号

## 🔧 高级用法

### 使用Cookie跳过登录

```python
# 登录后保存Cookie
await client.save_cookies()

# 下次运行时加载Cookie
await client.load_cookies()
```

### 配合 TweetDeck 使用

自动化创建List后，使用 TweetDeck (web.tweetdeck.twitter.com) 可以更方便地管理多个List并列查看。

## 📝 命令行选项

| 命令 | 说明 |
|------|------|
| `--setup` | 运行自动化（创建List） |
| `--csv` | 生成CSV导入文件 |
| `--guide` | 显示详细手动指南 |
| `--verify` | 验证凭证配置 |

## 🤝 贡献

欢迎提交PR补充更多优质账号！

## 📜 License

MIT License
