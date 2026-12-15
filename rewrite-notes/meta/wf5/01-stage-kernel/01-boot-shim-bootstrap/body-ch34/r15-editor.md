<!-- wf5 {"body_sha": "01ff60a5c56e8b3c0bc33bffba539064e7c66d29891871d30a0df03bceeaec47", "commit": "f72514296d1f5c6e3b3d77ad328a97590a23a25e", "dispatch": "ses_wf501bootbodych315editor286e362acc09", "reads": {"prompt/briefs/editor.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r15-d6a1b4c1/artifact/body-ch34-35b659f2.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r15-d6a1b4c1/editor.prompt.md": 1.0}, "role": "editor", "round": "r15", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "3d430346d8b0d56c61434baeb129d9fe22137740f2297e15dea03ce9616a4ec2"}} -->
## Findings
- [P2] §4.7 — `alloc_lowest` 段称「64 位侧的直接对应机制已在后续实现中移除（`AP_GO` 停车邮箱已删…）」，与同节表格「低地址拷入端已有 install_at」及 [smp.rs:fn smp_init] 里仍在使用的 `install_at`/`fill_bootstrap` AP 启动路径矛盾，并把停车邮箱与 AP 启动混为一谈。最小修法：改为「64 位侧把 AP 跳板拷到固定低地址（`install_at`），不经过从记录最低处分配；非当选核在本地 `wfi` 停车」，删去「已在后续实现中移除」。依据: outline-ch34:§4.7, code:§Ch4. 衔接声明

## Verdicts
- §3 OK — outline-ch34:§Ch3 大纲（设计决策）, code:§Ch3. 决策清单
- §3.1 OK — outline-ch34:§3.1, fact:fact#F4
- §3.2 RESOLVED — F-de648a4bdcd4 — "接管者是接收侧的常量/构建身份，不是 `KernelInfo` 结构字段"
- §3.3 RESOLVED — F-2f0b5d6c32a0 — "投影与来源审计的判据如下，另加两条 [ARCH] 架构差异"
- §3.4 OK — outline-ch34:§3.4, code:§Ch3. 决策清单, fact:fact#F5
- §3.5 OK — outline-ch34:§3.5, code:§Ch3. 决策清单
- §3.6 OK — outline-ch34:§3.6, code:§Ch3. 决策清单
- §3.7 OK — outline-ch34:§3.7, code:§Ch2. 四条不变量
- §3.8 OK — outline-ch34:§3.8, code:§Ch2. 四条不变量
- §4 OK — outline-ch34:§Ch4 大纲（实现）, code:§Ch4. 衔接声明
- §4.1 OK — outline-ch34:§4.1, code:§Ch4. 衔接声明
- §4.2 OK — outline-ch34:§4.2, fact:pre
- §4.3 RESOLVED — F-a7383c0cc337 — "零字节或裁剪后为空的模块在取页前 fail-fast、不构造 `len = 0` 的 `BootModule`"
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — outline-ch34:§4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖, code:§Ch4. 衔接声明
- §4.4 OK — outline-ch34:§4.4, code:§Ch4. 衔接声明
- §4.5 OK — outline-ch34:§4.5, code:§Ch1. 核心抽象
- §4.6 OK — outline-ch34:§4.6, code:§Ch3. 决策清单
- §4.7 RESOLVED — F-c4cf2d8213c3 — "D-I4 校验顺序对应 C 在覆盖 `boot_procs` 与 `cstart` 之前的 `sizeof` 断言"
- §4.7 OPEN — 依据: outline-ch34:§4.7
- §4.8 OK — outline-ch34:§4.8, code:§Ch4. 衔接声明
- §4.9 OK — outline-ch34:§4.9, code:§Ch4. 衔接声明

## Probes
- 可删句: §4.6 第 1 段「该函数是 §3.4 的 `BootAlloc::resume` 全局实例包装，参数同 `resume`」与 §4.1 的辅助名释义重复，可删。
- 结构判定: Ch3 设计章与 Ch4 实现章的章型各按角色成立：Ch3 有失败对照与本章小结，Ch4 无失败对照（§4.3A 明标验证覆盖）、§4.9 有本章小结。
- 回读: §3.2.3.1 来源分区段要读两遍才能分开「UEFI 只写 wire」与「U-Boot 写 BootStorage 40 槽再序列化」。

SUBAGENT WORK END
