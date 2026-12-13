<!-- wf5 {"body_sha": "daa71973140b5e866ba99d8e11d8702b681bf385e9bfc22a6e9cae4e1a0c4610", "commit": "f77aad53c98733db6d640f2c7513a5597ef95ef2", "dispatch": "ses_wf501bootbodych305instru7d3147ce21c0", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r05-17d0174c/artifact/body-ch34-7b263105.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r05-17d0174c/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r05", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "02fe750abff022359b9ebe54ab2fa871c62d9f9cbf907bb8ca6cf515a33d188b", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "f2c5e59355e2028cf9c5e32399b2f831ca1e497db7e0642d340ebcb15a138c2c"}} -->
## Findings
- [P2] §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 — 覆盖表未说明它是验证覆盖而非 §3.8 的不变量对照，也不回指 §3.8，读者会误当 Ch4 的失败对照（构件声明里 Ch4 失败对照为无） — 表前补一句“本表是验证覆盖，不是 §3.8 的不变量对照；失败形态见 §3.8” — 依据: outline-ch34:§4.3A
- [P2] §3.2 — §3.2.2.1 的十条与大纲点名的十条不完全对应：缺“前导空白”，cttyline/cttybaud 只在表外一句带过，另有“ARCH 取值”“记录顺序”等大纲未列的行，读者拿不到大纲承诺的学习点 — 按大纲十条补齐或合并，并在表前说明重切依据 — 依据: outline-ch34:§3.2, code:§Ch3. 决策清单
- [P3] §3.2 — 16→13→14→10 的字段计数链是版本沿革叙事，读者只需现役 10 个语义字段；随后又提醒“不要把 16 当作现役字段数”，等于先制造混淆再消解 — 删去链条，只留“现役 10 个语义字段”与“22 是 C 的累计退场数”两句 — 依据: outline-ch34:§3.2
- [P3] §4.1 — §3.2 说两种通道形态（跨镜像跳转 / 直核自引导）的定义见 §4.1，但 §4.1 只有跨镜像入口寄存器表，直核入口参数又推给 §4.4，指路落空 — 在 §4.1 开头补一句两种形态的定义，或把 §3.2 的指路改成 §4.1/§4.4 两处 — 依据: outline-ch34:§4.1
- [P3] §3.7 — 大纲把 validate_view 列为门链的分级辅助（严格/宽松共用、不单独成环），正文只在 §3.3 出现一次 validate_view(None)，§3.7 无落点 — 在 §3.7 门表后补一句它的分级作用与“不单独成链环” — 依据: outline-ch34:§3.7

## Verdicts
- §3 OK — outline-ch34:§Ch3 大纲（设计决策）, code:§Ch3. 决策清单
- §3.1 OK — outline-ch34:§3.1, fact:fact#F4
- §3.2 OPEN — 依据: outline-ch34:§3.2, code:§Ch3. 决策清单
- §3.3 OK — outline-ch34:§3.3, code:§Ch2. 四条不变量, fact:fact#F5
- §3.4 OK — outline-ch34:§3.4, code:§Ch3. 决策清单
- §3.5 OK — outline-ch34:§3.5, code:§Ch3. 决策清单
- §3.6 OK — outline-ch34:§3.6, code:§Ch3. 决策清单
- §3.7 OK — outline-ch34:§3.7, code:§Ch4. 衔接声明
- §3.8 OK — outline-ch34:§3.8, code:§Ch2. 四条不变量
- §4 OK — outline-ch34:§Ch4 大纲（实现）, code:§Ch4. 衔接声明
- §4.1 OK — outline-ch34:§4.1
- §4.2 OK — outline-ch34:§4.2
- §4.3 OK — outline-ch34:§4.3
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OPEN — 依据: outline-ch34:§4.3A
- §4.4 OK — outline-ch34:§4.4
- §4.5 OK — outline-ch34:§4.5
- §4.6 OK — outline-ch34:§4.6
- §4.7 OK — outline-ch34:§4.7, fact:fact#F1, fact:fact#F2
- §4.8 OK — outline-ch34:§4.8
- §4.9 OK — outline-ch34:§4.9

## Probes
- 未落地前置: §3.3 的 push_span（os/libs/minix-boot/src/memmap_source.rs）首次出现时未说明它把区间推进/夹取到哪里，读者无法理解“固件前缀的内向取整”由谁完成。
- 结构判定: 构件声明逐章核对通过：Ch3 的小结与 §3.8 失败对照都在，Ch4 小结在 §4.9；没有以别名保留“不需要”的构件（§4.3A 覆盖表是大纲自带，不是 §3.8 的失败对照）。
- 三架构判定: §3.3、§3.4.3、§3.6、§4.1 的对照段都有共同语义句（§3.4.3 由“三架构都实现 Paging::inherit_supervisor_half…”点明），没有只并列机制的“堆细节”。
- 节序建议: Ch4 已有阅读路径；Ch3 建议补一条（五行主线 → §3.2.1 → §3.3 → §3.7 → §3.8），并可考虑把 §3.2.4 深拷不变量后移到 §3.7 附近，减轻 §3.2 的负荷。
- 回读: §3.2.2 的字段计数段读了两遍才分清 10 与 16；§3.2.3.1 的分区偏移算术（256+2048=2304 … 29184，余量 3584）核对一致。
- 可删句: §4.6“顺序反了，Step 0 会看到 boot_alloc_region() 为 None…”与 §3.4.2 末段几乎逐字重复，保留一处并互指即可。

SUBAGENT WORK END
