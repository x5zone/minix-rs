<!-- wf5 {"body_sha": "967ec2f135382daef04c5e9936b4c721d72e23ff134cd8b9f9c18ebe4a73d474", "commit": "f77aad53c98733db6d640f2c7513a5597ef95ef2", "dispatch": "ses_wf501bootbodych305beginn148b00e88d18", "reads": {"prompt/briefs/beginner-me.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r05-17d0174c/artifact/body-ch34-7b263105.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r05-17d0174c/beginner-me.prompt.md": 1.0}, "role": "beginner-me", "round": "r05", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "02fe750abff022359b9ebe54ab2fa871c62d9f9cbf907bb8ca6cf515a33d188b", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "f2c5e59355e2028cf9c5e32399b2f831ca1e497db7e0642d340ebcb15a138c2c"}} -->
## Findings
- [P2] §3.2 — 字段计数链「16 → 13 → 14 → 10」是历史收窄叙事：读者只须知现役 10 个语义字段，却被要求跟踪 `startup_objects`/`free_upper_idx`/`bootstrap_start` 等已删字段的加减法，随后正文又要读者「不要把 16 当作现役字段数」，等于自证这段会造成误读。 — 删去链条与「读表前先分开两套数字」里的对应分句，只保留「现役语义字段 10 个」；已删字段去向已有下表。 — 依据: outline-ch34:§3.2, code:§Ch3. 决策清单
- [P3] §3.2 — `[ARCH: GET_KINFO ...]` 用双反引号，与本章其余 `[ARCH: ...]` 的单反引号不一致。 — 统一为单反引号。 — 依据: outline-ch34:§3.2
- [P2] §3.4 — §3.4.1 把五个镜像统称「生产内核镜像」，与 §3.6「直核辅助面不是生产链」冲突；「生产」在文中同时指「非测试构建」和「主线路径」。 — 改为「五个已接线内核镜像（三条生产链 + 两个直核辅助面）」，或在首次出现处点明「生产」只指非测试构建。 — 依据: outline-ch34:§3.4, outline-ch34:§3.6
- [P3] §3.4 — 字段删除段有搭配不顺与历史叙述：「这个字段对最后停在删除」「本字段对释放 16 字节」「字段先是从 … 随后又从 …」。 — 改为「这对字段最终被删除」「这对字段释放 16 字节」，并把两次删除压成「两处都已删除」。 — 依据: outline-ch34:§3.4
- [P3] §4.1 — 「下列各表按表格列数逐列对齐，读者可按行核对」是写作过程提示，不服务读者理解。 — 删去。 — 依据: outline-ch34:§4.1
- [P3] §4.3A — 「备用 `a2` 参数通道已退役」叙述一条已不存在的通道。 — 删去，保留「表址只有 DTB `/chosen` 一条通道」即可。 — 依据: outline-ch34:§4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖
- [P3] §4.6 — `LiveBootstrap ∩ VM-free = ∅` 没有说明是「两集合不相交」。 — 补「（两者不相交）」。 — 依据: outline-ch34:§4.6

## Verdicts
- §3 OK — outline-ch34:§Ch3 大纲（设计决策）, code:§Ch3. 决策清单
- §3.1 OK — outline-ch34:§3.1, fact:fact#F4
- §3.2 OPEN — 依据: outline-ch34:§3.2, code:§Ch3. 决策清单
- §3.4 OPEN — 依据: outline-ch34:§3.4, outline-ch34:§3.6
- §3.5 OK — outline-ch34:§3.5
- §3.6 OK — outline-ch34:§3.6
- §3.7 OK — outline-ch34:§3.7, code:§Ch2. 四条不变量
- §3.8 OK — outline-ch34:§3.8
- §4 OK — outline-ch34:§Ch4 大纲（实现）, code:§Ch4. 衔接声明
- §4.1 OK — outline-ch34:§4.1
- §4.2 OK — outline-ch34:§4.2
- §4.3 OK — outline-ch34:§4.3
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — outline-ch34:§4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖
- §4.4 OK — outline-ch34:§4.4
- §4.5 OK — outline-ch34:§4.5
- §4.6 OK — outline-ch34:§4.6
- §4.7 OK — outline-ch34:§4.7
- §4.8 OK — outline-ch34:§4.8
- §4.9 OK — outline-ch34:§4.9
- §3.3 RESOLVED — F-4d947f187878 — "wire 侧 `ram_authority` 只接受 0/1，其他值在解码时即 `BadRamAuthority` 拒绝，整包 fail-closed，不落到 `KernelInfo`"

## Probes
- 未读懂处: §3.4.1 链接脚本 `_kern_size` 段——`AT(ADDR(...) - _kern_offset)` 与 VMA/LMA 的关系需要回读才能跟上。
- 可删句: §4.1「下列各表按表格列数逐列对齐，读者可按行核对。」
- 回读: §3.2.2 的字段计数段（已作为 P2 记入 Findings）。
- 对账: §3.2.2 正文十条与大纲 §3.2.2 列的十条不完全一致（大纲含 `cttyline`/`cttybaud`、前导空白、越界截断；正文表含 `BOARD`、容量耗尽、记录顺序等）。
- 结构判定: Ch3 有 §3.8 失败对照与小结，Ch4 以 §4.9 小结收束；章首段与术语行内定义齐备，结构完整。

SUBAGENT WORK END
