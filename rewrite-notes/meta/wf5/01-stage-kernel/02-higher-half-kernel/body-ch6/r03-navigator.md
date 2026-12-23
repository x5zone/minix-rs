<!-- wf5 {"body_sha": "174f57170b078b79aec4837488de07fdd066bc2e6d380f101859736432847c1f", "commit": "c01df3970d56cde9e358ab4253ef910d017ac8cb", "dispatch": "ses_wf502highebodych603navigab22bdf06906c", "reads": {"prompt/briefs/navigator.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch6.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch6/r03-962a7e9c/artifact/body-ch6-0931a2de.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch6/r03-962a7e9c/navigator.prompt.md": 1.0}, "role": "navigator", "round": "r03", "rules": "96a31eba71f10e3f", "unit": "body-ch6", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "outline-ch6": "1507ddc678490ced0bde12abd68d210ba3e9575e0e158caddea4940c3819040c"}} -->
## Findings
- [P3] §6.2 — 复核段围栏两条注释写「（§6.2）」自指，读者已在 §6.2 内，无法据此找到具体命令组。 — 改为「（§6.2 第一组/第三组）」或删去括注。 — 依据: outline-ch6:§6.2
- [P3] §小结 — 末行复述 §6.1 诊断注记的 `kernel: arch_boot entered` 入口标记说明，小结以重复收尾而不是路由表。 — 删去末行，或并入路由表一行并指回 §6.1 注记。 — 依据: outline-ch6:§构件声明
- 跳读点: §6.2 第四组（真机链异常追踪）— 不跑 QEMU 可整组跳过；需要异常日志时从这组读 `check_exception` 与故障地址。

## Verdicts
- §6 OK — §6. 诊断、outline-ch6:§本质 / 大纲原则
- §6.0 OK — §6.0、outline-ch6:§构件声明
- §6.1 OK — §6.1、outline-ch6:§6.1、code:§Ch2. 四条不变量
- §6.2 OK — §6.2、outline-ch6:§6.2、code:§Ch3. 决策清单
- §小结 OK — §小结、outline-ch6:§构件声明、§6.1
- §术语 OK — §术语、outline-ch6:§构件声明、§6.2

## Probes
- 结构判定: 标题链「诊断 → 本章导读 → 分诊表 → 可复制命令 → 小结 → 术语」完整，§6.0 的「两层」说明与 §小结 路由表前后咬合，可按现象跳读。
- 回读: 无需回读；§6.2 五组注释与五条预期输出一一对应。

SUBAGENT WORK END
