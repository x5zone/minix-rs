# briefs/ — 章级与大纲级审查 brief

> 本目录是审查者的输入契约，不是正文。每份 brief 的输出头缺一即报告无效。
> 六视角章级 gate = 6/6（beginner-me / g18 / editor / navigator / reference / instructional）；
> 大纲 gate = 3/3（instructional-outline / editor-outline / reader-b）；
> step1/2 的审计 gate = 1/1（scope-auditor / fact-auditor，作者 2026-11-29 新增）；
> 第 14 步整篇 review 用同样六视角读全文，只查衔接、不重审冻结章。
> reader-b 是附加报告，不计入正文六视角 6/6。
> Ch5 的测试语义层用 `ch5-test-claims.md`；章摘要用 `summary-verifier.md`；
> 第 6 步设计审查用 `design-review.md`；第 14 步衔接 overlay 用 `seam-review.md`；
> 相邻两章的衔接用 `transition.md`（SCOPE: SEAM-ONLY）。
> `summary-verifier`/`transition` 是可选附加报告：step 14 只强制六份整篇视角；
> transition 按相邻章可选；summary-verifier 用于旧章摘要，v4 不强制。

## 报告头

- `HARD-REJECTIONS` 只计 MUST 条目失败 + P0；其余发现写 `## SHOULD` 并计 `SHOULD: <n>`，
  不影响 `HARD-REJECTIONS: 0`。
- 报告头建议写 `MUST-ITEMS: <判定数>/<总数>`；step 6 `design-review` 必须 `8/8`。
- 章级/大纲报告：`INPUT-SHA256` 等于 `complete --artifact` 的 sha（章切片或全文，
  由调用方传入）；不再只验字段存在。
- 第 14 步整篇报告：`DOC-SHA256` 等于当前正文 sha，且必须有 `SCOPE: SEAM-ONLY`；
  `tools/final-view-check.py` 只认这个头。
- 章首段按章角色写，**不要求每章都写「问题入口」**；问题入口只是 Ch1 等章的一种内容。

## 发现格式与分级（作者 2026-11-29 强制）

`## 发现` 下每条一行，固定形态：

```
N. [HARD] **标题** (§x.y 或 path:symbol)：现象/后果/最小修法
N. [SHOULD] **标题** (§x.y 或 path:symbol)：现象/后果/最小修法
```

- `[HARD]` → 落账 P1，**阻断当前步冻结**；`[SHOULD]` → 落账 P3，记欠账但**不阻断**
  （由 step14 收口）。
- **缺分级或缺锚点 → 报告无效**，`dispatch-result` 直接拒收。
  旧实现把每条发现一律落成 P1，角色写的「非阻断」被忽略，任何措辞级建议都能
  永久卡住冻结（D01 step3 实测 13 轮不收口）。
- 分级必须与 verdict 一致：报告头 `HARD-REJECTIONS: 0` 但正文有 `[HARD]`，
  视为自相矛盾。

## 共同纪律

1. **先读本篇主线声明，再判详略。** 凡「讲得太浅」类发现必须引用主线声明的具体条目；
   引用不到即降为普通问题，不计 `HARD-REJECTIONS`。
2. **每条发现带位置**：正文阶段给行号，大纲阶段给节号（`ChN.M` / `§N.M`）。
   没有位置的总体评价（「结构合理」「层次清晰」「建议优化」）视为空话，整份报告无效。
3. **只给本章/本大纲内的修复**；跨章冲突、定级与 DoD 由主对话裁决。
4. **事实与结构分开**：brief 不替 fact 门、`doc-citation-check` 或 anchor 工具做事实核对。
5. 报告必须写 `INPUT-SHA256`，等于当前切片/大纲的 sha；不符即作废。
6. **step1/2 有专属审计角色**：scope-auditor 判边界与主线可落地，fact-auditor 逐条
   核对事实真伪（方向、主体、范围、越界冒充）。scope/fact 的错会被 step3/4 原样继承。
