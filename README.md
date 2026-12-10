# 尼康 Z 系列智能问答系统

面向尼康 Z 系列机身、镜头与摄影实践问题的本地问答原型。系统把“可精确核验的规格参数”和“需要资料综合的专题经验”拆成两条通道，通过规则路由、引用校验和拒答机制控制事实性风险。

## 项目状态

- 5 台机身、5 支镜头、191 条参数值。
- 26 篇专题资料，切分为 55 个检索块。
- 四类意图：`spec`、`doc`、`mixed`、`out_of_scope`。
- 当前自动化测试：49 项全部通过。
- 最近一次 40 题基线评测记录见 [eval_report.md](eval_report.md)。

> `eval_report.md` 中的文档通道结果依赖当时的模型与网络配置；参数与路由测试可以不调用外部 API。重新评测前应先确认 `.env` 和上游服务状态。

## 架构材料

- [总体架构报告](docs/architecture.md)：需求、视图、质量属性、数据设计、部署方式、风险与演进路线。
- [系统上下文图](docs/diagrams/system-context.svg)
- [组件视图](docs/diagrams/component-view.svg)
- [请求时序图](docs/diagrams/request-sequence.svg)
- [部署视图](docs/diagrams/deployment-view.svg)
- [数据模型与数据流](docs/diagrams/data-model.svg)
- [架构决策记录](docs/adr/README.md)
- [多智能体审稿合并结论](docs/reviews/consolidated-review.md)

核心约束：

1. 参数数值只能来自 `data/specs/products.yaml` 导入后的 SQLite，参数通道不调用 LLM。
2. 文档答案必须引用实际检索片段编号；无命中或无合法引用时拒答。
3. 外部生成服务不可用时，文档通道退化为抽取式回答并显式记录 `gen_fallback`。
4. 其他品牌请求在路由层直接拒答，不进入检索或生成。

## 快速运行

Windows PowerShell：

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
# 在 .env 中填写 DeepSeek / 豆包配置
.\.venv\Scripts\python.exe scripts\seed.py
.\.venv\Scripts\python.exe scripts\build_index.py
.\.venv\Scripts\python.exe scripts\run_server.py
```

然后访问 `http://127.0.0.1:8000/`。仅验证参数、路由和网络隔离功能时，可以不配置外部生成密钥；文档问答将使用抽取式降级路径。

Linux/macOS：

```bash
python -m pip install -r requirements.txt
cp .env.example .env
python scripts/seed.py
python scripts/build_index.py
uvicorn app.main:app --reload
```

## 接口示例

```powershell
Invoke-RestMethod 'http://127.0.0.1:8000/health'
Invoke-RestMethod 'http://127.0.0.1:8000/catalog'
Invoke-RestMethod 'http://127.0.0.1:8000/spec?model=Z8&key=effective_pixels'
Invoke-RestMethod 'http://127.0.0.1:8000/chat' `
  -Method Post `
  -ContentType 'application/json' `
  -Body '{"query":"Z8 多少像素"}'
```

## 验证

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe scripts\eval.py
```

`scripts/eval.py` 会执行真实问答链路，并在配置外部服务时访问模型接口。离线环境下只能可靠验证参数、路由和检索类测试。

## 目录

```text
app/
  api/           HTTP 接口
  orchestrator/  固定主干与通道编排
  router/        四分类意图路由
  spec/          参数解析与精确查询
  retrieval/     文档加载、切块、存储与 BM25
  rag/           Prompt、生成、引用校验、拒答
  cache/         进程内精确问句缓存
  obs/           追踪标识与审计落库
  llm/           外部模型网关
data/
  specs/         官方规格事实源
  docs/          专题知识语料
  eval/          基准题集
  db/            SQLite 运行库
docs/            架构报告、ADR 与图
scripts/         数据导入、索引、探针与评测
tests/           路由、参数、检索、RAG 契约测试
```

## 已知边界

- 产品范围仅覆盖当前收录的 5 台机身和 5 支镜头。
- 规则式解析对未登记的同义表达泛化有限。
- 当前检索为 BM25，不使用向量检索或语义缓存。
- 引用校验只检查编号落在返回片段范围内，不判断句子是否被片段语义充分支持。
- 缓存和 BM25 索引位于单进程内存；多进程部署需要额外的跨进程失效机制。
- `/admin/ingest` 尚无鉴权，生产部署前必须保护。
