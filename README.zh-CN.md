# FinReceipts

**2.0 批量核验平台：** Java 21 / Spring Boot 业务后端、Python Agent Worker、Vue 3 工作台，以及 MySQL / Redis / RabbitMQ。见[本机启动](docs/V2_START.md)与[实现和实测台账](docs/V2_IMPLEMENTATION.md)。下述旧 CLI / SQLite 模式继续保留。

当前是阶段交付：业务与真实模型验收已有证据，容量验收尚未完成。见[验收结果及未执行项](docs/V2_ACCEPTANCE.md)和[zcode 交接说明](docs/ZCODE_HANDOFF.md)。

研究员批量提交任务，系统异步准备并冻结证据，执行计算或模型核验；复核员接受或驳回后，交付包只导出已接受版本。执行状态、机器结论和人工审核分别记录，缺证据不会因为点击“接受”变成机器核验通过。

新版用 Java 管理身份、租户、事务、配额、Outbox、租约和复核；Python 负责 SEC 数据适配、受控工具调用与数字核验。两个 API 共享 Redis 会话，四个 Worker 从 RabbitMQ 领取任务。每次模型 HTTP 尝试预留并记账；超时或 Worker 崩溃后的未知调用保留预算，不静默免费重试。

| 交付内容 | 入口 |
|---|---|
| 运行与账号配置 | [启动说明](docs/V2_START.md) |
| 状态、事务与恢复边界 | [V2 架构](docs/V2_ARCHITECTURE.md) |
| 浏览器与批处理共用契约 | [API 文档](docs/V2_API.md) |
| 真实模型与费用 | [冻结评测](docs/V2_EVALUATION.md) |
| Java / AI 后端岗位表达 | [简历与面试材料](docs/V2_RESUME.md) |

以下为实际 Compose 页面截图，使用本地模型桩与公开 SEC 年度证据。

![年度财报证据与复核入口](docs/images/v2-evidence.png)

### 无需 API 密钥的 V2 数值核验演示

从源码检出后，安装 Python 3.11+ 和 [uv](https://docs.astral.sh/uv/)：

```sh
uv sync --locked --no-dev
uv run --no-sync python scripts/v2_rules_eval.py
```

脚本核对原始 SHA-256 清单，使用项目内 SEC 冻结证据执行九家公司的 12 条开发样本和
24 条冻结样本。历史规则评测结果为 **27 条有证据的计算、9 条证据不足的明确拒答、0 次模型调用**。
报告写入 `runs/v2-rules-evaluation.json`；再次运行时用 `--output <新路径>` 避免覆盖旧报告。

[已归档规则评测结果](docs/evidence/v2-20261024/checks/v2-rules-evaluation.json) ·
[样本与数据划分](evals/platform_v2_20261024/README.md) · [评测范围与局限](docs/V2_EVALUATION.md)

安装依赖可能需要联网；规则核验本身无需模型密钥、实时下载 SEC 数据或启动 Compose。
这属于确定性数字契约检查，不代表独立人工标注的金融准确率或系统吞吐能力。

### 原有 CLI 与 SQLite 模式

**让 AI 生成的财务内容有依据、可修订、可复查。**

[English](README.md) · [架构设计](docs/ARCHITECTURE.md) · [验证记录](docs/reproducibility.md) · [持续集成](https://github.com/Sinfony8838/FinReceipts/actions/workflows/ci.yml) · [Apache-2.0](LICENSE)

财务研究内容中的数字即使看起来合理，也可能对应错误的公司、指标或期间。
FinReceipts 将模型生成接入“事实核验 → 反馈修订 → 证据交付”流程，
帮助使用者检查回答依据、追踪修改过程，并比较不同反馈策略的结果和调用开销。

项目保留金融研究的明确场景：以 SEC XBRL 财务事实核验可提取的数值，
通过浏览器工作台、HTML 证据收据和 JSON 导出交付可复查的结果。

## 工作流与交付

面向 Agent 应用与 AI 后端的主线，见[源码实战手册](docs/AGENT_BACKEND_PRACTICE.md)：
请求进入 → 固定证据 → 工具调用 → 目标指标核验 → 有限修订 → 证据交付。
新增[用户作用域幂等与认证](docs/AUTH_AND_IDEMPOTENCY.md)，并将
[开发集/冻结集工程验收](docs/AGENT_BACKEND_EVALUATION.md)与历史真实模型成绩分开记录。

1. **生成初稿**：明确公司、财年和研究问题，由配置的模型作答。
2. **核验并修订**：检查数值依据；根据错误标记或检索事实反馈进行有限修订。
3. **复查并交付**：查看每轮回答、证据和执行记录，必要时继续人工核对。

[阅读工作流案例与方案取舍](docs/AI_WORKFLOW_CASE.md)

## 先看一次完整流程

无需密钥的 Apple 离线演示，从一条刻意写错的回答开始：

| 步骤 | 回答或证据 | 结果 |
|---|---|---|
| 首次回答 | 2023 财年营收 **3,900 亿美元**（$390.0 billion） | 未找到匹配事实 |
| 修订回答 | 2023 财年营收 **3,833 亿美元**（$383.3 billion） | 在配置容差内匹配 |
| 证据收据 | 原始值 **383,285,000,000 美元**，期间截至 **2023-09-30**，所选 SEC 营收指标 | 可继续核对事实与原始披露 |

两条回答均由 fake provider 预设，演示的是“作答 → 核验 → 修订”的完整流程，不是模型准确率。
数字匹配也不代表上下文中的公司、指标、期间和全部语句均已核实。
## 对照实验

比较直接生成、错误提示后修订、证据反馈后修订，记录数值答案匹配率、
无依据数字比例、调用次数、耗时和 token 用量。工程测试、固定回答演示与真实模型评测分别记录。

2026-10-16：MiniMax-M3 在 AAPL/NVDA 历史 SEC 快照生成的 30 题上，三种策略结果如下。

| 策略 | 最终数值匹配 | 模型调用 |
|---|---:|---:|
| 直接生成 | 21/30 | 30 |
| 错误提示修订 | 17/30 | 63 |
| 证据反馈修订 | 30/30 | 68 |

这是两家公司、单轮实验的数值答案结果；证据反馈提供了检索数值，不代表全文正确、模型微调或营销效果提升。

[查看本轮样本、结果与限制](docs/WORKFLOW_EVALUATION.md) · [历史实验来源](docs/EVALUATION_NOTES.md)

## 核心工程设计

[按故障场景阅读实现与验证](docs/ENGINEERING_CASES.md)：模型返回后写库失败、断连后的并发占用、
备份遗漏 WAL、创建响应丢失后刷新导致重复任务。每个案例都给出复现命令和适用边界。

| 能力 | 实现方式 | 代码与说明 |
|---|---|---|
| 核验驱动的 Agent 编排 | LangGraph 状态路由、有限修订、可选模型升级 | [工作流](src/finreceipts/agent/graph.py) |
| 确定性财务核验 | 显式数字提取、单位归一、容差和 XBRL 指标计算 | [核验器](src/finreceipts/verify/) · [指标](src/finreceipts/xbrl/) |
| 可区分的反馈实验 | 错误标记与附带检索数值的证据反馈分别评估 | [评测控制](docs/eval-controls.md) |
| 可检查的执行结果 | 每轮审计、HTML 收据、步骤级 SSE 事件 | [接口](src/finreceipts/app/main.py) · [报告](src/finreceipts/report/) |
| 可控执行与故障排查 | 输入字节与上传限制、响应等待时限、单进程准入及线程名额保留 | [请求限制](docs/REQUEST_LIMITS.md) · [准入控制](docs/ADMISSION_CONTROL.md) · [请求诊断](docs/REQUEST_DIAGNOSTICS.md) · [可靠性](docs/RELIABILITY.md) |
| 已保存任务发现 | 只读分页、固定创建范围、逐条完整性检查；关闭页面后重新查找已有任务 | [任务列表](docs/RUN_HISTORY.md) |
| 备份与恢复 | 在线 SQLite 快照、事件链与预算校验、新目录恢复和离线故障演练 | [恢复操作与验证](docs/BACKUP_RESTORE.md) |
| 容器数据保留 | 独立运行库卷与重建验收门禁；旧容器可写层数据库需先迁移 | [存储与验证状态](docs/CONTAINER_STORAGE.md) |
| 可重复的本地开发 | SEC 录制/回放缓存、离线 fixtures、固定模型响应 | [数据客户端](src/finreceipts/tools/) · [测试](tests/) |
| 明确的证据使用条件 | 时间戳与 catalog 控制、合成注入边界检查 | [时点与边界约定](docs/pit-redteam.md) |

Python · LangGraph · FastAPI · Pydantic · SSE · SEC XBRL · pytest
## 可恢复的证据工作台

0.1.0 版本在单次问答之外增加了**固定证据的持久化任务**。
本次为预览发布，用于本地研究与可复现演示。

![研究工作台](docs/assets/ui-20261014/workbench-light.png)

- **节点边界恢复**：JSON 检查点与 SQLite 事务一起提交状态和事件。
- **调用前预留额度**：模型与工具调用先占用预算，中断及恢复后不重置。
- **拒绝并发旧结果**：状态版本与租约令牌约束推进，拒绝迟到结果。
- **断线后补读**：事件序号与游标支持重连，刷新不重跑；导出保留证据和完整性校验。
- **同证据对照复核**：比较数字匹配与受支持年度语句核验，不增加模型调用。
- **结果可复查**：中文工作台、浅色/深色/跟随系统主题、响应式布局与可展开原始记录。

恢复不承诺外部调用恰好一次；调度预算不是精确账单上限，证据摘要也不是独立的历史公开时间证明。

[运行契约](docs/RUNTIME.md) · [故障测试与验收](docs/VALIDATION.md) ·
[界面与截图](docs/UI_REDESIGN.md) · [工程记录](docs/ENGINEERING_LOG.md)
## 执行流程

```mermaid
flowchart LR
    Q[问题与财务范围] --> A[模型作答]
    A --> V[提取并核验数字]
    F[SEC 事实与回放缓存] --> V
    V --> R[回答与证据收据]
    V -->|未解决且修订次数剩余| C[核验反馈]
    C --> A
    V -->|满足级联条件| E[已配置的升级模型]
    E --> A
```

核验器同时提供人工可复查的证据和控制修订的信号，模型不负责给自己的回答判分。
核验范围由提取规则与可用证据共同决定。[查看架构与设计取舍 →](docs/ARCHITECTURE.md)
## 本地启动

需要 Python 3.11+ 和源码检出目录。随附离线财务事实覆盖 AAPL、NVDA。

```sh
git clone https://github.com/Sinfony8838/FinReceipts.git
cd FinReceipts
python -m venv .venv
```

<details>
<summary>Windows PowerShell</summary>

```powershell
.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev,web]"
$env:FINRECEIPTS_HOST = "127.0.0.1"
$env:FINRECEIPTS_LLM_PROVIDER = "fake"
$env:FINRECEIPTS_OFFLINE = "1"
$env:FINRECEIPTS_CACHE_DIR = "tests/fixtures/sec"
finreceipts-api
```

</details>

<details>
<summary>Linux / macOS</summary>

```sh
. .venv/bin/activate
python -m pip install -e ".[dev,web]"
FINRECEIPTS_HOST=127.0.0.1 FINRECEIPTS_LLM_PROVIDER=fake \
  FINRECEIPTS_OFFLINE=1 FINRECEIPTS_CACHE_DIR=tests/fixtures/sec finreceipts-api
```

</details>

打开 **http://127.0.0.1:8000/workbench**。依次点击“创建任务”“推进一步”，
刷新后已提交回答保留，下一步仍是核验。再点击“继续执行”“复核当前回答”，
对照数字匹配与年度语句核验。“快速问答”页保留单次请求与流式操作。

安装依赖可能联网。离线 fixtures 和示例报告来自源码目录，单独安装的 wheel 不包含这些资源。
真实模型接入见[配置说明](docs/llm_access.md)。
## 验证行为

```sh
python -m pytest -m "not live" -q
python -m ruff check .
```

测试覆盖数字提取、财务指标、修订与路由、API/SSE、证据序列化及评测控制。
功能测试、固定回答演示与真实模型质量评测分别记录。
环境和已执行检查见[验证说明](docs/reproducibility.md)。
缓存写入中断、四进程竞争、事务回滚及数据库争用的复现与恢复步骤见[故障与并发验证](docs/RELIABILITY.md)。
## 接口

| 入口 | 用途 |
|---|---|
| `POST /api/runs` | 幂等创建持久化任务 |
| `/api/runs/{id}/advance, resume, events, export` | 步骤推进、恢复与证据检查 |
| `POST /api/ask` | 一次返回回答、核验与报告 |
| `POST /api/ask/stream` | 逐步输出执行事件与最终报告 |
| `POST /api/audit` | 对给定文本进行财务事实核验 |
| `GET /health` | 查看模型服务与离线配置 |
| `finreceipts audit / eval / record` | 本地核验、评测与证据采集 |
## 适用范围与评测

当前是本地研究软件，尚未提供生产认证，不核验所有财务文字，也不以申报日期代替历史公开时间证明。
演示服务请绑定本机回环地址；合成安全测试不等于真实模型抗注入验证。
已补精确 Host 和浏览器来源检查，拒绝明确跨源的 API 请求；这不等于身份认证。
验证范围和配置限制见[浏览器访问边界](docs/BROWSER_BOUNDARY.md)。

### 历史实验来源与限制

早期实验保存在[历史评测说明](docs/EVALUATION_NOTES.md)，不作为当前版本的性能宣传。
检索数值辅助修正、仅错误标记反馈、统计分母与成本假设分别说明；
未随附的历史结果文件不能视为当前实现的验证证据。
## 数据、许可与相关工作

仓库保留三个有来源说明的 SEC JSON fixtures。A股适配器使用合成离线输入，
不分发原东方财富/巨潮快照及其生成题集。
详见[数据来源](docs/data_sources.md)、[第三方说明](THIRD_PARTY_NOTICES.md)和[免责声明](DISCLAIMER.md)。

代码采用 [Apache-2.0](LICENSE)，依赖和上游数据保留各自条款。
数值 grounding 与引用核验已有 FinDVer、ALCE、Self-RAG、FActScore 等工作；
本项目聚焦将确定性财务核验接入 Agent 控制流程与证据复查界面。
