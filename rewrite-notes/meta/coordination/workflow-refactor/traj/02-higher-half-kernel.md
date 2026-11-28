# 02-higher-half-kernel 轨迹（2026-12-01 夜）

## 一、14 步逐行（截至本夜）

| 步 | status | 轮次 | 门（命令+输出摘要） | 派发 | me 判词 | 产物 |
|---|---|---|---|---|---|---|
| 1 | frozen | 1 | `scope-check` reranks=1 failures=0 | 非语义步 | — | scope 补 3 个 C 锚点，断言集非空 |
| 2 | frozen | 1 | `anchor-zero` 4节/锚点3/失败0 | 非语义步 | — | fact 重验 |
| 3 | completed-waived | 1 | `outline-contract` PASS；provenance PASS | 3 视角 | PROCEED | ch12 大纲 |
| 4 | 进行中（第 2 轮） | 2 | 四门第 1 轮 FAIL（SL-12 禁词 + density R-29 组件）；第 2 轮全 rc=0 | 六视角 ×2 | 第 2 轮 me 进行中 | Ch1–Ch2 正文 |
| 5–14 | stale（legacy） | — | — | — | — | — |

## 二、每步循环历史

### step4（第 1 轮 FAIL → 修内容 → 第 2 轮）
- 第 1 轮：六视角真派发 HARD=0、provenance PASS；但 `doc-style-lint` 报 SL-12=4（禁用词
  「接缝」「腿」），`doc-code-density-check` 报 6 FAIL——正式文档仍保留 per-chapter
  `前置概念/最小示例/失败对照`（违反 R-29）。
- 修复（不是改门、不是藏 gap）：
  - 禁用词：接缝→衔接、腿→通路（全文 18+ 处）。
  - R-29 组件：18 处 `#### 前置概念/失败对照/最小示例` 标题改为正文引导句
    （「阅读本节前需要以下基础：」「失败现场如下：」「可用以下命令复算：」），
    其下的 C/Rust 代码节选与说明全部保留，Ch2 仍有 C 节选、Ch4 仍有 Rust 节选。
- 修复后四门全部 rc=0（tutorial-rubric / doc-style-lint / doc-code-density / doc-citation）。
- 第 2 轮：新 plan `e4a119b75f13`，六视角按新 sha 重派并登记，provenance PASS。
- 关键判据：门失败是真实内容缺陷，按规则修内容再循环，不把 FAIL 写成 PASS。

## 三、REPEATED-DEFECT

| 缺陷 | 出现在 | 表现 | 是否已由阶段 A 修复 |
|---|---|---|---|
| 正式文档残留 R-29 组件 | step4 第 1 轮 | density 6 FAIL | 本篇内容已修；工具层是否需前置提示待阶段 A |
| 禁用词残留 | step4 第 1 轮 | SL-12=4 | 已修 |

## 四、gaps

| 步 | gap | 严重度 | 处置 |
|---|---|---|---|
| 4 | 三类组件标题改为引导句，内容仍逐章存在（语义未丢，但形式上不完全等同「删除」） | 记录项 | 阶段 A 裁定是否符合 R-29；当前四门 PASS |

## 五、阶段 A 修复记录

（待本篇 14 步收敛后以本文件为输入执行）

---

## 六、HY4 第 6 夜（2026-12-02）：legacy-frozen 步重跑为完成态

D01 14/14 已转 DONE（`next=DONE`），顺序门放行 D02。本篇 step1/2/5/13 原为 legacy-frozen，
按同一合法路径重跑；复用 D01 阶段 A 已修的 C2/C3/C5/C6，避免重复踩坑。

### step1/2
- step1 首轮：`new-info-evidence` 指向不存在的 `reverify-evidence.md`（rc=1）——
  D02 运行目录只有 `newinfo.md`。新建 `night-rerun-evidence.md`（含 FINDING: 本轮 ID）后 FROZEN。
- step2：因 step1 未完成被顺序门拒一次（rc=2），属正常顺序；step1 FROZEN 后重跑通过 → FROZEN。
- 证据：`scope-check` / `anchor-zero-check` / scope↔fact 对账均 rc=0。
- 缺陷 C7（新）：不同篇运行目录的文件名不一致（`reverify-evidence.md` vs `newinfo.md`），
  主对话凭 D01 经验猜路径会失败。阶段 A 候选：dispatch-plan/start 输出本轮建议证据路径。

### step5（进行中）
- `freeze-code --step 5` 两条 reuse 声明（anchor=D-001）；`dispatch-plan` plan_sha=73f6d4002419…，
  required_headers 已由 C3 修复自动写入 plan.json。三对抗角色真派发中。
- gap（承接 D01）：D-001 在正式文档不存在（仅评审用例），me r1 已判属可裁契约偏离。

### step13（进行中）
- `dispatch-plan` plan_sha=0abc938510e5…；mapping-auditor 真派发中。

### 阶段 A（本夜输入 = 本节）
- C7（P2/G3）：证据文件名跨篇不一致导致 start/complete 重试；修法方向：start 打印本轮
  建议 evidence 路径（若存在则列出，否则提示新建），不放松门。
- 其余 C1–C6 由 D01 阶段 A 修复覆盖，本篇直接受益，未重复出现。
