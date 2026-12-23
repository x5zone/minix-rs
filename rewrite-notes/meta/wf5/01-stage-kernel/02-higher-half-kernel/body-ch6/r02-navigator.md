<!-- wf5 {"body_sha": "58bcd6533d0ebcf44108b202d5082c4f459cc0e6e5390f55549def04a148ca39", "commit": "3f9746171292a05092cc831771189ea550d7bf7e", "dispatch": "ses_wf502highebodych602navigaca0b989d6941", "reads": {"prompt/briefs/navigator.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch6.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch6/r02-fdbe3bff/artifact/body-ch6-0931a2de.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch6/r02-fdbe3bff/navigator.prompt.md": 1.0}, "role": "navigator", "round": "r02", "rules": "96a31eba71f10e3f", "unit": "body-ch6", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "outline-ch6": "1507ddc678490ced0bde12abd68d210ba3e9575e0e158caddea4940c3819040c"}} -->
## Findings
- [P3] §小结 — 路由表第一行把「故障地址在低半或高半」两支都指到 §6.2 第四/五组，但 §6.1 第 2 行（高地址支）的确认动作是第一组 `readelf -lW` 与第三组 `check-layout.sh` 的 L3b/L5，路由与分诊表不一致。 — 拆成两行：低地址 → 第四组、第五组；高地址 → 第一组、第三组。 — 依据: outline-ch6:§6.1

## Verdicts
- §6 OK — 依据: §6, §6.0
- §6.1 OK — 依据: §6, §6.0（对照 outline-ch6:§6.1）
- §6.2 OK — 依据: §6, §6.0（对照 outline-ch6:§6.2 与 code:§Ch2. 四条不变量）
- §小结 OK — 依据: §6, §6.0（对照 outline-ch6:§构件声明）
- §术语 OK — 依据: §6, §6.0（对照 outline-ch6:§构件声明）
- §6.0 RESOLVED — F-f322ce97a013 — "启动链上下文见 §3.6–§3.8 与 §4.5。"

## Probes
- 跳读点: §6.2 第三组的 L4 关键行与第五组的 GDB 会话可单独跳读；§6.1 表第一行的嵌套括注可略过，故障时刻的实质区分在表后那一段。
- 结构判定: 章首段 → §6.0 导读 → §6.1 分诊表 → §6.2 五组命令 → 小结路由表 → 术语，先现象、后命令、末路由，可跳读。
- 回读: §6.0 的 §3.6–§3.8/§4.5 与 §6.1 注记的 §5.3 都按标题核对过，确实存在于本篇。
- 章末结论: 小结的路由表五行覆盖 §6.1 八行症状，可当回头检索的入口；第一行高地址支的路由偏差已记在 Findings。

SUBAGENT WORK END
