<!-- wf5 {"body_sha": "1b336612c643a4995bbe8e5f895184656901825855c6d8c280cebeab4ef7c6c6", "commit": "5a68439e2c47c7865eb164ae69d60043816c3ec7", "dispatch": "ses_wf501bootbodych312editorec9d099bc8c0", "reads": {"prompt/briefs/editor.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r12-4f20fb6b/artifact/body-ch34-9d7d33c6.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r12-4f20fb6b/editor.prompt.md": 1.0}, "role": "editor", "round": "r12", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "02fe750abff022359b9ebe54ab2fa871c62d9f9cbf907bb8ca6cf515a33d188b", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "f2c5e59355e2028cf9c5e32399b2f831ca1e497db7e0642d340ebcb15a138c2c"}} -->
## Findings
- [P3] §3.2 — §3.2.1 的 23 字段表前括注把「23 个字段 / 20 行 / 三组合并行 / 四字段的 KernelInfo 与 KinfoStruct 双去向」压进一句，读表前要整段记住 — 括注只留「20 行，合并行按字段计，共 23 个字段」，其余说明移到表后一段 — 依据: outline-ch34:§3.2
- [P3] §3.2 — §3.2.1「已删除的 `KernelInfo.user_sp` 曾与 `KinfoStruct.user_sp` 同名不同物……现在只剩」用旧状态解释现状，属迭代叙事 — 改为「`KernelInfo` 没有 `user_sp` 字段；`user_sp` 只存在于 `GET_KINFO` 的 `KinfoStruct` 布局位」 — 依据: outline-ch34:§3.2
- [P3] §3.3 — 第 247 行把三条判据、两条 [ARCH] 与两处「语义同一」连成一句，且「三架构实现各异」与下一处「两边实现各异」不一致（`/memory` 在 Rust 三架构共用一份实现） — 拆成分条列表，并把该处统一为「两边实现各异，语义同一」 — 依据: outline-ch34:§3.3
- [P3] §3.5 — §3.5.1 的 `BootPrepareResult` 引文在源码行尾加「〔编注〕借用调用方 storage 的语义视图」，标注里也声明「为编者加注」，违反节选不改写 — 删掉行尾编注，把解释放进代码块前的正文 — 依据: outline-ch34:§3.5
- [P3] §4.6 — 「`minix-kernel` 自身不再调用 `init`」以旧状态叙述现状，属迭代叙事 — 改为「`minix-kernel` 不调用 `init`：Step 0 看到 `boot_alloc_region()` 为 `None` 时直接停机」 — 依据: outline-ch34:§4.6

## Verdicts
- §3 OK — 对照 outline-ch34:§Ch3 大纲（设计决策）、code:§Ch3. 决策清单
- §3.1 OK — 对照 outline-ch34:§3.1、fact:fact#F4
- §3.2 OK — 对照 outline-ch34:§3.2
- §3.3 OK — 对照 outline-ch34:§3.3、code:§Ch2. 四条不变量
- §3.4 OK — 对照 outline-ch34:§3.4、code:§Ch2. 四条不变量
- §3.5 OK — 对照 outline-ch34:§3.5、code:§Ch3. 决策清单
- §3.6 OK — 对照 outline-ch34:§3.6、code:§Ch3. 决策清单
- §3.7 OK — 对照 outline-ch34:§3.7、code:§Ch2. 四条不变量
- §3.8 OK — 对照 outline-ch34:§3.8、code:§Ch2. 四条不变量
- §4 OK — 对照 outline-ch34:§Ch4 大纲（实现）、code:§Ch4. 衔接声明
- §4.1 OK — 对照 outline-ch34:§4.1、code:§Ch4. 衔接声明
- §4.2 OK — 对照 outline-ch34:§4.2、code:§Ch4. 衔接声明
- §4.3 OK — 对照 outline-ch34:§4.3、code:§Ch4. 衔接声明
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — 对照 outline-ch34:§4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖、code:§Ch4. 衔接声明
- §4.4 OK — 对照 outline-ch34:§4.4、code:§Ch4. 衔接声明
- §4.5 OK — 对照 outline-ch34:§4.5、code:§Ch4. 衔接声明
- §4.6 OK — 对照 outline-ch34:§4.6、code:§Ch4. 衔接声明
- §4.7 OK — 对照 outline-ch34:§4.7、fact:fact#F1
- §4.8 OK — 对照 outline-ch34:§4.8、code:§Ch4. 衔接声明
- §4.9 OK — 对照 outline-ch34:§4.9、code:§Ch4. 衔接声明

## Probes
- 可删句: §3.2 第 72 行「参数表分歧见 §3.2.2，第一次读可以只跟这五行」是读者操作指令，删掉不影响五行主线。
- 回读: §3.2.1 第 105 行表前括注需要回读两遍才能拆出 23 个字段、20 行与三组合并行。
- 未读懂处: §3.3 第 247 行「投影前有三条判据，另加两条 [ARCH] 架构差异」要读到句末才确认第二条 [ARCH] 是 4 GiB 上限。
- 结构判定: Ch3 按设计决策、Ch4 按实现顺序推进，章首段与本章角色相符，未把 Ch1 构件强加给两章。
- 零锚点: anchor-zero-check 报 §3、§3.1、§3.3、§3.6、§3.7、§4.3 六节 0 锚点（失败 0，WARN）；§3.3 候选 40 个最多，建议给 `SourceRecord`/`RamAuthority` 各一处 [symbol](path)。
- 机检: doc-citation-check blocks=7 checked=6 failed=0；anchor-zero-check 失败 0；doc-style-lint error 级 0。

SUBAGENT WORK END
