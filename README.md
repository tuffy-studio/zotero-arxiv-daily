# Customize-arXiv-Daily

一个本地运行的 Python 工具，每天自动抓取你关注的 arXiv 分类新论文，通过 [SiliconFlow](https://siliconflow.cn/) 调用大模型评估论文与你研究兴趣的相关性，并将结果保存为本地 Markdown 和 HTML 报告。

> 本项目最初受 [zotero-arxiv-daily](https://github.com/TideDra/zotero-arxiv-daily) 启发，但无需 Zotero，只依赖一段自定义的研究兴趣描述即可在本地生成推荐。

---

## 功能特点

- 抓取指定 arXiv 分类的当日新论文
- 使用 SiliconFlow 上的大模型（如 DeepSeek-V3）对每篇论文打分并生成中文摘要
- 按相关性排序，生成 Markdown 报告和 HTML 页面
- 自动缓存结果，避免重复调用模型
- 支持多线程并发评分，加速处理
- 配置简单，所有密钥和模型参数通过 `.env` 文件管理

---

## 项目结构

```text
.
├── main.py                 # 命令行入口
├── arxiv_daily.py          # 核心逻辑：抓取、评分、排序、渲染
├── description.txt         # 你的研究兴趣描述
├── main_silicon_flow.sh    # 示例运行脚本
├── pyproject.toml          # uv 项目配置和依赖
├── uv.lock                 # uv 锁定文件
├── requirements.txt        # pip 兼容依赖列表
├── llm/
│   ├── __init__.py
│   └── GPT.py              # SiliconFlow（OpenAI 兼容接口）封装
└── util/
    ├── __init__.py
    ├── request.py          # 抓取 arXiv 列表页
    └── construct_email.py  # HTML 报告模板
```

---

## 安装方法

### 1. 克隆仓库

```bash
git clone https://github.com/JoeLeelyf/customize-arxiv-daily.git
cd customize-arxiv-daily
```

### 2. 安装依赖

本项目使用 [uv](https://github.com/astral-sh/uv) 管理依赖。

```bash
uv sync
```

如果你没有 uv，也可以用 pip：

```bash
pip install -r requirements.txt
```

---

## 配置

### 1. 配置 SiliconFlow API Key

在项目根目录创建 `.env` 文件，写入你的 API Key 和模型信息：

```env
SILICONFLOW_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxx
SILICONFLOW_BASE_URL=https://api.siliconflow.cn/v1
SILICONFLOW_MODEL=deepseek-ai/DeepSeek-V3
```

- `SILICONFLOW_API_KEY`：从 [SiliconFlow 控制台](https://cloud.siliconflow.cn/) 获取。
- `SILICONFLOW_BASE_URL`：一般保持默认即可。
- `SILICONFLOW_MODEL`：常用选项包括 `deepseek-ai/DeepSeek-V3`、`deepseek-ai/DeepSeek-V3.2`、`Qwen/Qwen2.5-72B-Instruct` 等。

`.env` 文件已被加入 `.gitignore`，不会误提交到 Git。

### 2. 编辑研究兴趣描述

修改 `description.txt`，描述你感兴趣的研究方向。例如：

```txt
I am working on the research area of computer vision and natural language processing.
Specifically, I am interested in the following fields:
1. Object detection
2. AIGC (AI Generated Content)
3. Multimodal Large Language Models

I'm not interested in the following fields:
1. 3D Vision
2. Robotics
3. Low-level Vision
```

---

## 使用方法

### 方式一：直接运行命令

```bash
uv run python main.py \
    --categories cs.CV cs.AI \
    --save \
    --max_entries 25 \
    --max_paper_num 10 \
    --num_workers 2
```

### 方式二：运行示例脚本

```bash
bash main_silicon_flow.sh
```

### 运行结果

运行成功后，会在 `./arxiv_history/YYYY-MM-DD/` 目录下生成：

```text
arxiv_history/
└── 2026-07-25/
    ├── 2026-07-25.md              # Markdown 论文报告
    ├── arxiv_daily_email.html     # HTML 格式报告
    └── json/
        ├── xxx.json               # 每篇论文的评分缓存
        └── ...
```

---

## 参数说明

| 参数 | 必填 | 默认值 | 说明 |
|---|---|---|---|
| `--categories` | 是 | - | arXiv 分类，例如 `cs.CV`、`cs.AI`，可填多个 |
| `--max_entries` | 否 | `100` | 每个分类抓取的论文数。arXiv 仅支持 `25, 50, 100, 250, 500, 1000, 2000` |
| `--max_paper_num` | 否 | `60` | 最终保留的高相关性论文数量 |
| `--num_workers` | 否 | `4` | 并发调用 LLM 评分的线程数 |
| `--model` | 否 | `.env` 中配置的模型 | 临时覆盖 SiliconFlow 模型 |
| `--save` | 否 | `False` | 是否保存 Markdown 和 HTML 报告到本地 |
| `--save_dir` | 否 | `./arxiv_history` | 本地保存目录 |
| `--description` | 否 | `description.txt` | 研究兴趣描述文件路径 |
| `--temperature` | 否 | `0.7` | LLM 采样温度 |
| `--title` | 否 | `Daily arXiv` | 报告标题 |

---

## 定时运行（可选）

你可以用 `crontab` 在 Linux/macOS 上每天自动运行：

```bash
crontab -e
```

添加一行，每天早上 8 点执行：

```text
0 8 * * * cd /path/to/customize-arxiv-daily && bash main_silicon_flow.sh
```

---

## 注意事项

- 当前版本**只支持 SiliconFlow**，不再支持 OpenAI、Ollama 或邮件发送功能。
- arXiv `/new` 页面只在有论文更新时才有内容，周末或某些分类可能返回 0 篇论文。
- LLM 评分结果会有波动，建议结合自身判断阅读。
- API Key 通过 `.env` 管理，请勿将 `.env` 提交到 Git。

---

## 致谢

- [zotero-arxiv-daily](https://github.com/TideDra/zotero-arxiv-daily)
