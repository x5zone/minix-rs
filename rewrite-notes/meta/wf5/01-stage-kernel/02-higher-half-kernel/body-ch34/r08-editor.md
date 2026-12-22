<!-- wf5 {"body_sha": "c05a7fcd4809cef6af16e26f9d2732df022a72710fd7b261210dcdcfe481f565", "commit": "ea0745eeb39b3d288ab61294ff6b65cabb6c223f", "dispatch": "ses_wf502highebodych308editor89eb82d5f2c2", "reads": {"prompt/briefs/editor.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r08-4cc5d22e/artifact/body-ch34-ec21e0d5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r08-4cc5d22e/editor.prompt.md": 1.0}, "role": "editor", "round": "r08", "rules": "96a31eba71f10e3f", "unit": "body-ch34", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch34": "0b2bb889db9d1f630ac32e705d4409e6ffed5f19ad9cfed23297cba93a1e5884"}} -->
## Findings
- [P1] §3.7 — 「形参与断言可能各说各话的那条缝已经消掉」把英文 seam 直译成「缝」，中文读者容易理解成物理缝隙 — 改为「形参与断言可能不一致的那处缺口已经消掉」 — 依据: §3.7
- [P2] §4.5 — 三处临时简写没有定义（「表址闸」「取件库」「riscv64 的 `jr` 在源文件」），读者无法确定所指 — 分别改为「表地址校验」「读取模块表复用 `opensbi_helpers`」，并删去「（riscv64 的 `jr` 在源文件）」或写明是哪份源文件 — 依据: §4.5
- [P3] §3.7 — 「再算一次对齐这笔账」把算式与三种坏法①②③压在同一个长段里，按条对照费劲 — 拆成算式一段、三种情形三条列表 — 依据: §3.7
- [P3] §4.4 — 「以上按实现现状列出」是空转的元注，删去不损失信息 — 删除该句 — 依据: §4.4
- [P3] §4.5 — riscv64 接收臂代码块里出现「〔编注〕」夹注，读者会以为它是源文件注释 — 移到代码块前的正文说明 — 依据: §4.5

## Verdicts
- §3 OK — 对照 outline-ch34:§Ch3 大纲（Rust 设计决策）、code:§Ch3. 决策清单、§3.0
- §3.0 OK — 对照 §3, §3.0, outline-ch34:§构件声明
- §3.1 OK — 对照 §3.1, outline-ch34:§3.1, fact:fact#F1, code:§Ch2. 四条不变量
- §3.2 OK — 对照 §3.2, outline-ch34:§3.2, fact:fact#F4
- §3.3 OK — 对照 §3.3, outline-ch34:§3.3, fact:fact#F2
- §3.4 OK — 对照 §3.4, outline-ch34:§3.4, code:§Ch3. 决策清单
- §3.5 OK — 对照 §3.5, outline-ch34:§3.5, fact:fact#F1
- §3.6 OK — 对照 §3.6, outline-ch34:§3.6/3.7/3.8 映射与跳转契约, code:§Ch3. 决策清单
- §3.7 OPEN — 依据: §3.7, outline-ch34:§3.6/3.7/3.8 映射与跳转契约
- §3.8 OK — 对照 §3.8, outline-ch34:§3.6/3.7/3.8 映射与跳转契约, code:§Ch4. 衔接声明
- §失败现场： OK — 对照 §3.1, §3.2, §失败现场：
- §小结 OK — 对照 §3, §3.1, §3.2, §3.3, §3.4, §3.5, outline-ch34:§构件声明
- §术语 OK — 对照 §3, §3.0, outline-ch34:§构件声明
- §4 OK — 对照 outline-ch34:§Ch4 大纲（实现详解）、code:§Ch4. 衔接声明、§4.0
- §4.0 OK — 对照 §4, §4.0, outline-ch34:§Ch4 大纲（实现详解）
- §4.1 OK — 对照 §4.1, outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放, code:§Ch3. 决策清单
- §4.2 OK — 对照 §4.2, outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放, fact:fact#F4
- §4.3 OK — 对照 §4.3, outline-ch34:§4.3/4.4 建根与成对跳转, code:§Ch3. 决策清单
- §4.4 OK — 对照 §4.4, outline-ch34:§4.3/4.4 建根与成对跳转, code:§Ch3. 决策清单
- §4.5 OPEN — 依据: §4.5, outline-ch34:§4.5/4.6 完整路径与 C 对照
- §4.6 OK — 对照 §4.6, outline-ch34:§4.5/4.6 完整路径与 C 对照, fact:fact#F3
- §小结 OK — 对照 §4, §4.1, §4.2, §4.3, §4.4, §4.5, §4.6, outline-ch34:§构件声明
- §术语 OK — 对照 §4, §4.0, outline-ch34:§构件声明

## Probes
- 可删句: §4.4 末段「以上按实现现状列出。」是空转元注，删去不损失信息
- 结构判定: Ch3 按设计取舍展开、Ch4 按实现顺序展开，章首段与必需要件齐备
- 读者卡点: §4.5 的协议段计数与五条通路归属要回读前文才能对齐
- 回读: §4.5 的 `arch_boot` / `arch_boot_impl` / `arch_boot_finish` 三层关系读两遍可复原

SUBAGENT WORK END
