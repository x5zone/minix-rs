<!-- wf5 {"body_sha": "7ebdfc65e7dca07de088f5822f31d2a3a479244f79e96ed88765cf316e6307f8", "commit": "c01df3970d56cde9e358ab4253ef910d017ac8cb", "dispatch": "ses_wf502highebodych603refere9742910c4494", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch6.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch6/r03-962a7e9c/artifact/body-ch6-0931a2de.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch6/r03-962a7e9c/reference.prompt.md": 1.0}, "role": "reference", "round": "r03", "rules": "96a31eba71f10e3f", "unit": "body-ch6", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "outline-ch6": "1507ddc678490ced0bde12abd68d210ba3e9575e0e158caddea4940c3819040c"}} -->
## Findings
- [P2] §小结 — 小结只有路由表与路标注记，缺大纲构件声明要求的三层排查顺序（先静态布局、再动态异常、最后 GDB 读值）；该顺序只在 §6.2 后那段无标题复核文字里出现，且只写到「先静态、后动态」 — 在路由表前加一行：「排查顺序：先静态布局（§6.2 第一至三组）→ 再动态异常（第四组）→ 最后 GDB 读值（第五组）」 — 依据: outline-ch6:§构件声明
- [P3] §6.0 — 导读称「本章只有两层」并只列 §6.1/§6.2，漏掉 §小结 的路由表与 §术语 两个速查入口 — 改为「查询层有两层」，并补一句「查完用 §小结 的现象→小节路由表回查，术语见章末」 — 依据: outline-ch6:§构件声明

## Verdicts
- §6 OK — 对照 outline-ch6:§本质 / 大纲原则、code:§Ch1. 核心抽象；章首段与章节分工清楚
- §6.0 OK — 对照 outline-ch6:§本质 / 大纲原则；导读与基础清单在场（地图措辞见 P3）
- §6.1 OK — 对照 outline-ch6:§6.1；七类症状逐行有怀疑对象与确认动作
- §6.2 OK — 对照 outline-ch6:§6.2；五组命令、关键行与预期读数齐全
- §小结 OPEN — 依据: outline-ch6:§构件声明
- §术语 OK — 对照 outline-ch6:§构件声明；四条术语都在正文有落点

## Probes
- 缺数字: §6.2 第五组 / §小结 第 3 行 — SP 判据只写「落在 kern_virt_base 之上」，x86_64/aarch64 没有 kern_stack_top 的具体读数或等值判据
- 回读: §6.1 第 2/6 行引用 L3b/L5/L9，本章没有 L 清单，只能回 §5.2 查

SUBAGENT WORK END
