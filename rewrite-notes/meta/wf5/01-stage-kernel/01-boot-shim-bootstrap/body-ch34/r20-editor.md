<!-- wf5 {"body_sha": "01f09d71b54a9a82cb37372e206098fcb358871fe23d34e0f3e4e44ec39910d7", "commit": "fe70978cd5cc57aab610f95d2a250be9e9fc79be", "dispatch": "ses_wf501bootbodych320editor369823b4ee94", "reads": {"prompt/briefs/editor.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r20-533cb9e2/artifact/body-ch34-ba38fa23.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r20-533cb9e2/editor.prompt.md": 1.0}, "role": "editor", "round": "r20", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "3d430346d8b0d56c61434baeb129d9fe22137740f2297e15dea03ce9616a4ec2"}} -->
## Findings
- [P2] §4.4 — §4.4.1 把 `authority_has_source_record` 说成「只在直核面跑」，但 v1 严格路径的 `KernelInfo::validate_requiring_sources` 内部同样调用它（`validate_view(Some(...))`；§3.7 的 v1 链也列了它），只有独立调用点在直核面。 — 改为「`authority_has_source_record`（独立调用只在直核面；v1 严格路径在 `validate_requiring_sources` 内已含同一断言）」。 — 依据: outline-ch34:§4.4, code:§Ch2. 四条不变量
- [P3] §3.4 — §3.4.1 相邻两句重复同一个误设例子：先「把上界地址当区间长度，`add_memmap(0, kern_phys_base)` 会把固件结构扫进“可回收”」，紧接着又以「以 riscv64 链为例，`add_memmap(0, kern_phys_base)` 会把…」重来。 — 删去前一句里重复的调用，直接从「以 riscv64 链为例」展开。 — 依据: outline-ch34:§3.4
- [P3] §4.1 — 「直核面的入口参数由 RISC-V 启动约定给出」把 aarch64 的 `DTB_PA` 也罩在 RISC-V 约定下；aarch64 读链接期常量，不经过 `a0`/`a1`。 — 改为「直核面的入口参数：riscv64 由 RISC-V 启动约定给出（`a0` 是 boot hart id、`a1` 是 DTB 物理地址）；aarch64 用链接期常量 `DTB_PA`」。 — 依据: outline-ch34:§4.1
- [P3] §4.6 — [resume_after_v1_decode](os/kernel/src/lib.rs) 在源码里有三个按架构 cfg 的定义，锚点不唯一（anchor-resolve 报 MULTI-DEF）。 — 括注改为「三个按架构 cfg 定义的恢复入口」，或给符号加架构限定。 — 依据: outline-ch34:§4.6
- [P3] §3.8 — [validate_requiring_sources](os/libs/minix-boot/src/kernel_info.rs) 同时有 `KernelInfo` 与 `BootReport` 两个实现，锚点不唯一（anchor-resolve 报 MULTI-DEF）。 — 可见文本写成 `KernelInfo::validate_requiring_sources`（此处讲接收侧严格门）。 — 依据: outline-ch34:§3.8

## Verdicts
- §3 OK — outline-ch34:§Ch3 大纲（设计决策）, code:§Ch3. 决策清单
- §3.1 OK — outline-ch34:§3.1, fact:pre, fact:fact#F4
- §3.2 OK — outline-ch34:§3.2, code:§Ch2. 四条不变量, fact:fact#F1
- §3.3 OK — outline-ch34:§3.3, fact:fact#F5
- §3.4 OK — outline-ch34:§3.4, code:§Ch3. 决策清单
- §3.5 OK — outline-ch34:§3.5
- §3.6 OK — outline-ch34:§3.6
- §3.7 OK — outline-ch34:§3.7, code:§Ch2. 四条不变量
- §3.8 OK — outline-ch34:§3.8
- §4 OK — outline-ch34:§Ch4 大纲（实现）, code:§Ch4. 衔接声明
- §4.1 OK — outline-ch34:§4.1
- §4.2 OK — outline-ch34:§4.2
- §4.3 OK — outline-ch34:§4.3
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — outline-ch34:§4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖, code:§Ch4. 衔接声明
- §4.4 OPEN — 依据: outline-ch34:§4.4, code:§Ch2. 四条不变量
- §4.5 OK — outline-ch34:§4.5
- §4.6 OK — outline-ch34:§4.6
- §4.7 OK — outline-ch34:§4.7, fact:fact#F1, fact:fact#F2
- §4.8 OK — outline-ch34:§4.8
- §4.9 OK — outline-ch34:§4.9

## Probes
- 可删句: §3.2 五行主线的第 1、2 条与上方四类型表重复（发送侧只构造 `BootReport`、跨镜像序列化进 wire），删去不损失信息。
- 结构判定: Ch3 以设计取舍为主、Ch4 以实现顺序为主，两章都有动机段与小结，不构成参考手册。
- 超载段落: §4.6 从四个名字到 `medany` 连续压入两种进入方式、两张表与 arena 生命周期，一次读不完；只记录，不判级。
- 取证腔: §3.2.4 的 `res=127 zeroed=127` 与 §4.5 的容量依据是必要的证据口径，不是过程痕迹。
- 重复: §3.4.2 与 §4.6 各讲一次「接收侧链接的是这份分配器的另一份副本」；Ch4 可回指 §3.4。
- 锚点自检: `UbootFileLoader` 被 anchor-resolve 报 ZERO-DEF，但 os/boot-shim/src/opensbi_helpers.rs:188 确有 `pub struct UbootFileLoader<'a>`，属泛型符号误报。

SUBAGENT WORK END
