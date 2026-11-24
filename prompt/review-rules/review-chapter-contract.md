# 章契约与章级 review（V3.13）

> 本文件是章级边界与章级六视角的唯一规范源。`tools/chapter-contract-check.py` 只实现这里的
> 机械可判部分；教学合理性、节序与文风仍由章级六视角与 meta-review 判定。

## 一、章契约

每篇正式文档按 `## N.` 分六章正文；可选 `## 7. 参见` 是索引，不参与章契约。每章只允许写下列内容，禁止跨界：

| 章 | 只允许 | 禁止 |
|---|---|---|
| Ch1 概述 | OS 理论、问题模型、通用不变量、最多一两句“本项目支持三架构”的背景 | 项目类型名、协议名、字段表、wire/ABI、Rust 标识符、代码块 |
| Ch2 C 源码 | Minix3 C 行为、源码锚点、C 侧判据 | Rust 设计、项目类型、代码走读 |
| Ch3 Rust 设计 | 设计契约、类型/协议/取舍、与 C 的差异 | 逐行代码走读、重讲 Ch1/Ch2；围栏代码总行数 >25 只 WARN |
| Ch4 实现 | 代码路径、失败落点、实现细节 | 重新论证设计方向、重讲 Ch3 |
| Ch5 证据 | 测试/真机门/“不证明什么” | 新设计、新机制 |
| Ch6 诊断 | 现象、路标、命令 | 新机制、设计论证 |

### 1.1 Ch1 的抽象级不变量

Ch1 的 `I1–I4` 只保留概念级表述：例如“跨边界传递的值不能依赖发送侧地址”“接收方必须有
可追溯的来源”“载荷有唯一所有者”“校验先于消费”。不得出现 `BootReport`、`.bss`、
`store_kernel_info`、`KernelInfo` 字段表等实现判据；最多一句“具体载荷类型与协议见 Ch3”。

### 1.2 机械判定

`tools/chapter-contract-check.py` 按 `## N.` 分章（围栏外识别，要求至少一章、章号不重复、围栏按 CommonMark 语义配对；首章前言并入 Ch1 扫描）：

- Ch1：扫禁用标识符（至少 `KernelInfo`、`BootReport`、`BootStorage`、`wire`、`RamAuthority`、
  `SourceRecord`、`KernelInfoView`、`BOOT_HANDOFF`、`KERNEL_INFO`、`v1`、`v9`、`v10`）与
  围栏代码块；任一命中即 FAIL。
- Ch2：扫项目 Rust 类型/函数名（C 对照行白名单只允许出现 `Rust` 这个词本身）；命中即 FAIL。
- Ch3：章内围栏代码总行数 >25 只报 WARN，由编辑/冷读判断是否可缩；不因行数直接 FAIL。
- Ch4：项目类型名/设计论证词先只报 WARN，避免误伤。

## 二、Outline 合同

每篇一份 `rewrite-notes/meta/design/{stage}/{NN}-outline.v{N}.md`，必须含：

1. 核心命题；
2. 每章知识点与节序；
3. **不写什么**（边界）；
4. 下游导出接口（下一章可以引用什么）；
5. 一页“上一章回顾”。

Outline review 只批准边界与节序，不评审正文。`tools/outline-contract-check.py` 要求 `## 核心命题`、`## 知识点/节序`、`## 不写什么`、`## 下游导出接口`、`## 上一章回顾` 五个标题；缺项 FAIL。outline 位于 `rewrite-notes/meta/design/`（gitignore 的中间产物），因此 CI 只跑该工具的 `--self-test`，活 outline 由本地/章级 review 检查。

## 三、章切片与冻结

- 章级 review 前必须用 `tools/extract-chapter-slice.py` 从主文档切出
  `tmp/review-loop/01-stage/chapters/<doc>/chN.md`；不得手写切片，也不得把整篇传给章级 reviewer。
- 六视角（beginner-me、G18、编辑、导航者、效率读者（`reference.md`）、教学设计师）只拿
  `本章切片 + 本章契约 + 上一章摘要 + scope 本章条目`；Reader-B 另拿 outline 做节序对账。
  正确性 review（Ch2 fact、Ch3 设计一致性、Ch4 代码事实）可定向读源码，但同样不读整篇；
  最终整篇六视角是唯一的全文读。章切片必须由 `tools/extract-chapter-slice.py` 从**当前正文**
  重新切出；切片 sha 与正文不符时，章级报告作废，不得用历史快照冻结。
- 章级六视角：G18 章级变体只覆盖本章单元，固定输出头
  `DOC`、`CHAPTER`、`INPUT-SHA256`、`HARD-REJECTIONS`、`VERDICT`，不冒充全篇 G18。
  `INPUT-SHA256` 必须等于本章切片 sha；缺这一行或与当前切片不符，报告作废。
  manifest 登记的所有附加报告（reader-b、过渡/事实复核等）也必须写同一 `INPUT-SHA256`。
- **六视角通过的单一定义（V3.13）**：每份报告 `VERDICT` ∈ {PASS, READABLE, READY}、
  `HARD-REJECTIONS: 0`、`INPUT-SHA256` 等于当前切片 sha；`MAJOR` 只是问题分级，
  任何未解决 MAJOR 必须计入 HARD-REJECTIONS，或明确降级为 MINOR 并写理由。
  六份报告同时满足才叫 6/6；章级与整篇不再各用一套“全过”。
- **判决窗口**：六视角/冻结门开跑前记录当前切片 sha；从开跑到六份报告与 manifest
  落盘之前，正文与切片不得修改。任何修改都使已产出的六份报告作废，必须重切、重跑，
  不能只改 manifest 或 freeze 状态字。
- **冻结条件**：本章六视角 6/6；Ch1 另加理论事实核对，Ch2 另加 fact 门。
  任何一票不过 → 修根因，不冻结、不进入下一章。
- 冻结后写 `CHAPTER-FREEZE.md`（章 sha、`章切片：` 路径、`摘要：` 路径、六报告路径、允许下游引用/禁止修改范围）；
  同时写 `runs/<stage>/<doc>/v312/summaries/chN-summary.md`（50–80 行，每条带原文锚点；
  内容按本章类型给下游：Ch1 问题模型/I1–I4/三类数据，Ch2 C 行为表与锚点，Ch3 设计契约与差异，
  Ch4 代码路径/落地区/门链，Ch5 证据矩阵，Ch6 现象→路标→命令）。
- **冻结证书格式（V3.13 修补）**：
  - 顶部必须有 `DOC-SHA256: <64hex>` 与 `STATUS: FROZEN`；正文一变，`DOC-SHA256` 即失配。
  - 每章 `sha256` 必须是**从当前正文重新切出**的切片 sha；`chapter-freeze-check.py`
    每次重切并比对，历史快照不能代替当前正文。
  - `chapters/chN-manifest.md` 的 `VERDICT: PASS` 不是手写结论：六份报告的 `VERDICT`
    必须为 PASS/READABLE/READY，`HARD-REJECTIONS: 0`，且 `INPUT-SHA256` 等于当前切片 sha；
    任何一份不过即与 PASS 冲突。
  - `chapter-freeze` 事件只写**一条 doc-level 事件**：`unit_ids=1,2,...` 覆盖全部章，
    `report_path=CHAPTER-FREEZE.md`。按章拆六条会使同一 `report_sha` 被 events.csv 判重。
  - 任何 `REPAIR-STALE` 或 `STATUS: STALE` 只作历史证据；要恢复冻结必须重跑六视角、
    摘要门、重新切章、重新写证书，不能只改状态字。
- 下游只拿上游摘要 + 本章，不读上游全文；摘要不够时定向读源码，不重读上游整章。
  下游发现矛盾只定向重开相关单元并重跑对应视角，不整章重读。

## 四、摘要验证门

- 每个冻结章的摘要是派生工件，必须在下游使用前过门；输入为本章切片 + 本章摘要。
- 机械锚点：`tools/summary-anchor-check.py` 校验摘要的行号锚点在切片内、节号标题存在、行号锚点 ≥3。
- 完整性与忠实性：1 个 agent 按 `prompt/review-panel-chapters/summary-verifier.md` 判“下游 scope 要的事实是否齐全”和“摘要有没有说正文没说的话”，输出 `VERDICT: FAITHFUL|DEFICIENT`。
- `DEFICIENT` 只修摘要、不改正文，重修后重新过门。
- 冻结章定向重开后，摘要必须重新生成并重新过门；新旧摘要差异要通知下游，下游对照新摘要重开相关切片。
- 摘要未过门不得被 Ch3–Ch6 或最终整篇 reviewer 使用。

## 五、整篇六视角

冻结章视为只读；整篇报告只聚焦跨章重复定义、术语漂移、章间过渡、指针落空、
摘要↔原文不一致，不逐行重审冻结章。整篇 6/6 才算读者验收收敛。
整篇六视角固定头 `DOC`、`DOC-SHA256`、`HARD-REJECTIONS`、`VERDICT`；
`DOC-SHA256` 必须等于当前正文 sha。整篇 6/6 与章级 6/6 使用同一单一定义：
六份报告 `VERDICT` ∈ {PASS, READABLE, READY}、`HARD-REJECTIONS: 0`、
`DOC-SHA256` 相同且等于当前正文，且没有未解决 MAJOR/P0/P1（MAJOR 必须计入
HARD-REJECTIONS 或明确降级并写理由）。整篇六视角默认读全文；唯一例外是六章报告
全部绑定当前 `DOC-SHA256` 的 `SEAM-ONLY (chapter-bound)`。没有 chapter-bound
证据的 seam-only 报告作废，不能替代全文读。判决窗口同样适用：从第一份整篇报告
开跑到六份报告落盘前，正文不得修改；任何修改使六份报告全部作废。
`tools/final-view-check.py <doc> --reports <dir>` 机械校验六份报告的 `DOC-SHA256`、
`VERDICT` 与 `HARD-REJECTIONS`；它不替代人工阅读。


### 五·一 合并切片过渡六视角（可选，推荐）

- 相邻两章各自章级六视角通过后，可生成两章合并切片，补一次“过渡六视角”；它是额外检查，不替代每章六视角。
- 输入硬约束：只读合并切片 + 两章契约 + 两章摘要；禁止读全文、源码、单章内部历史报告。
- 职责硬约束：**只查接缝**——跨章重复定义、术语漂移、章间过渡、指针落空、摘要↔原文不一致。**禁止重审各章正文、禁止提各章内部问题**；发现内部问题只记一行“超出本报告范围”，不展开。
- 报告头固定 `SCOPE: SEAM-ONLY`；出现逐节重审或内部问题清单即作废，重跑。
- 合并切片只用于这次过渡检查，不写回正式文档，不作为新的章切片。

## 六、代码引用规范（全项目）

- 源码引用用 `[file:symbol](path)` 锚点，渲染为 `file:symbol`；不使用 `(path:symbol)`。
- 代码节选只给 **2–5 行示意代码**，够读者理解概念即可；不贴完整函数体。
- 读者想看完整源码，沿锚点打开仓库文件；文档负责讲“为什么/保证了什么”，不替代 IDE。
- 同一规则适用于 Ch2（C）与 Ch4（Rust）；同一函数不在多章重复贴。
- 机械门 `chapter-contract-check.py` 对章内围栏代码总行数 >25 只报 WARN，由编辑/冷读判断是否可缩；不因行数直接 FAIL。
- Ch2/Ch4 的目标长度是 400–500 行；压缩时优先删完整函数体、逐字节推演与长调用树，保留行为、边界、结论与锚点。
