# briefs/ — 章级与大纲级审查 brief

> 本目录是审查者的输入契约，不是正文。报告格式以 tools/wf 派发提示末尾的模板为准；
> 不再有「固定输出头」；角色的信息范围见各 brief 开头，实际必读文件以派发提示的「必读」清单为准。
> 六视角章级 gate = 6/6（beginner-me / g18 / editor / navigator / reference / instructional）；
> 大纲 gate = 3/3（instructional-outline / editor-outline / reader-b）；
> step1/2 的审计 gate = 1/1（scope-auditor / fact-auditor，作者 2026-11-29 新增）；
> 第 14 步整篇 review 用同样六视角读全文，只查衔接、不重审冻结章。
> reader-b 是附加报告，不计入正文六视角 6/6；在 tools/wf 中它只参加大纲 gate，正文阶段不派发。
> Ch5 的测试语义层用 `ch5-test-claims.md`；章摘要用 `summary-verifier.md`；
> 第 6 步设计审查用 `design-review.md`；第 14 步衔接 overlay 用 `seam-review.md`；
> 相邻两章的衔接用 `transition.md`（SCOPE: SEAM-ONLY）。
> `summary-verifier`/`transition` 是可选附加报告：step 14 只强制六份整篇视角；
> transition 按相邻章可选；summary-verifier 用于旧章摘要，v4 不强制。

## 报告格式与输入

- 审查报告的唯一格式是 tools/wf 派发提示末尾的模板：`DISPATCH-ID` + `## Findings` + `## Verdicts`。
  brief 不再定义报告头；派发身份（nonce）、必读哈希与隔离由 tools/wf 的读回执与账本核对。
- 实际必读文件以派发提示的「必读」清单为准（`Engine._read_paths` 生成）；brief 开头列的是
  角色的信息范围，不是文件清单。
- 角色探针（`未读懂处:`、`会困惑:`、`可删句:` 等）写在 `## Findings` 下，是无级别列表项，
  进 note，不产生 finding、不作废报告；需要修改的问题必须另写成带 [P0]–[P3] 的 finding 行。

## 发现格式与分级（作者 2026-11-29 强制；2026-12-03 与 tools/wf 对齐）

`## Findings` 下每条一行，固定形态：

```
- [P0|P1|P2|P3] <位置> — <主张> — <最小修法> — 依据: <id, id>
```

- 级别判据只在 tools/wf 派发提示里定义（P0 事实/契约、P1 本步阻断、P2 应修、P3 记录级）；
  旧词 `[HARD]` = P1、`[SHOULD]` = P2。
- `[HARD]` 阻断当前步冻结；`[SHOULD]` 落 P2（同样当轮修，优先级低于 P1）。
- `P0/P1` 必须写「依据:」；位置必须是本单元的位置或条目 id。
- 缺位置或解析不了的发现行会让整份报告作废；没有位置的总体评价（「结构合理」「层次清晰」
  「建议优化」）视为空话。

## 共同纪律

1. **先读本篇主线声明，再判详略。** 凡「讲得太浅」类发现必须引用主线声明的具体条目；
   引用不到即降为普通问题，不判 P1。
2. **每条发现带位置**：位置照抄派发提示列出的位置 id（章/大纲是 `§N.M` 或节标题，
   审计是 `scope#…` / `fact#Fn`），不自造行号或别的坐标。
   没有位置的总体评价（「结构合理」「层次清晰」「建议优化」）视为空话，整份报告无效。
3. **只给本章/本大纲内的修复**；跨章冲突、定级与 DoD 由主对话裁决。
4. **事实与结构分开**：brief 不替 fact 门、`doc-citation-check` 或 anchor 工具做事实核对。
5. 报告不写 `INPUT-SHA256`；必读内容由 tools/wf 的读回执核对（读到的是本轮 plan 记下的那一份）。
6. **step1/2 有专属审计角色**：scope-auditor 判边界与主线可落地，fact-auditor 逐条
   核对事实真伪（方向、主体、范围、越界冒充）。scope/fact 的错会被 step3/4 原样继承。
