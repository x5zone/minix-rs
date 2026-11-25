# trigger: 出版标准（准备写 CONVERGED 时加载）
<!-- must: D-DP -->

> DP 编号与 `tools/doc-publication-check.py` 一致；不要另起一套。

## 文档（DP-1..DP-6）

- **DP-1 过程编号**：D-nnn / I-n / F-Rnn-nn / DESIGN-* / Rnn / Tn / Phase X 不进正文。
- **DP-2 提交指纹**：散文里不出现 7–40 位十六进制串（代码块内豁免；0x 字面量不匹配）。
- **DP-3 中间产物引用**：不引用 `.design/`、`meta/`、`runs/`、`DECISIONS.md`、`OPEN-DEBT`、
  `prompt/`、`tmp/`、`coordination/` 等中间物。
- **DP-4 编号图例**：不出现「编号图例」本身（它是 DP-1 的产物）。
- **DP-5 迭代叙事**：不写旧版/旧形态/原实现/最初/曾经/后来/删除前/已删除/不再使用/改成/
  替代/升级为/废弃/放弃/回退到/修复前/已修复的流水账。真实设计取舍在 Ch3 以
  「备选 + 否决理由 + 证据」呈现，不是流水账。
- **DP-6 待办与临时疑问**：不出现 TODO/FIXME/XXX/待办/待定/待确认/待核实/待补充/疑问/存疑。
  用户本人的临时笔记只允许放 `<!-- user-note: … -->`。

## 代码（CP-1..CP-6）

- CP-1 无占位实现、无 `todo!()`/`unimplemented!()` 冒充完成。
- CP-2 无静默抑制（`#[allow(...)]` 无理由、忽略错误、空 catch）。
- CP-3 无过程编号与迭代叙事注释。
- CP-4 错误映射到 Minix errno，不自造错误码。
- CP-5 `unsafe` 有 SAFETY 与具体前提；`no_std` 边界正确。
- CP-6 设计与代码一致；文档与代码同步（第 5–6 步按 `triggers/fix.md` 的阶段豁免）。

## 作者阅读（出版前置）

- 显式出版时运行 `tools/publish-gate.sh --note <读者记录> [--code <rs...>] <doc...>`；
  `--note` 是必填的非空读者记录文件（相对调用方 cwd），`--code` 后接要过 CP 门的
  Rust 文件（文档与 .rs 路径均相对仓库根）。脚本逐个
  调用 `doc-publication-check.py --gate` / `code-publication-check.py --gate`，默认要求
  同 `doc_sha` 的 author-read PASS，并写 `publication-gate` 事件（字段：`reviewer=author:<署名>`、
  `doc_sha`、`status=PASS|FAIL`、`report_path`/`report_sha` 指向读者记录）。

- 出版门用 `python3 tools/doc-publication-check.py --gate`；`--gate` 默认要求
  `review_event` 中 `review_type=author-read`、`status=PASS` 且 `doc_sha` 等于当前
  文档 sha 的事件。`--allow-no-author-read` 只供内部排查，不用于出版。
- `author-read --result veto` 追加 open P0；`not-read` 与 `pass` 都不是否决，
  但只有 `pass` 能通过出版门。

## 零欠账

- 不允许 defer/TODO。`deferred-unapproved` 不得使步骤 frozen。
- 唯一例外：作者亲笔 `defer-approved`，带 decision / until / consequence；
  到期未完成自动回到阻断项（`workflow-ledger.py check` 会报）。
- 单一账本：延期项在 `finding`，裁决在 `decision`；不另开 defer 文件。
- 顺序迭代：当前篇可改；已冻结的前序篇改动需作者批准；一篇未完成不开下一篇。
- 机械通过不等于读者验收；作者读不进去就是否决，且出版门会拒绝没有
  `author-read PASS` 的文档。
