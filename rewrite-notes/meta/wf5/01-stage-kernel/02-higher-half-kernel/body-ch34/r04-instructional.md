<!-- wf5 {"body_sha": "a583a73f75929d82a4dda8cbf9707eb1e2053553283c1ef3a0d0c7711f9585a8", "commit": "7cb8efa0f004b52b0f1da2b8c8e31af97e6d7799", "dispatch": "ses_wf502highebodych304instru0630892188d3", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r04-c8c560b4/artifact/body-ch34-958d7337.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r04-c8c560b4/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r04", "rules": "96a31eba71f10e3f", "unit": "body-ch34", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch34": "df744ef5ad3eed17d13eb2edfb86a4a16939ec2f1c3871287a61d73c6ad045a6"}} -->
## Findings
- [P1] §4（Ch4 整体；实例见 §4.1–§4.6） — 大纲「构件声明」把 Ch4 的失败对照声明为「无（失败对照归 Ch3 设计章）」，正文仍以「会怎样」保留同一功能（§4.1 基址写错，§4.2 BSS 清零与去掉重叠检测，§4.3 两处反例，§4.4 三条推演，§4.5 照搬 v1 重拷与照搬 x86_64 单镜像，§4.6 两段式布局照搬）。最小修法：把这些反例移入 Ch3 对应设计节，或只留一句结论并指回 Ch3；若要保留，先在大纲「构件声明」把 Ch4 的失败对照改为「需要」并重冻大纲。依据: outline-ch34:§构件声明
- [P2] §3（章末小结） — 小结三条只回收 §3.1/§3.2/§3.3/§3.5/§3.6–§3.8，§3.4 的大页决策（HugePages 扩展 trait、split_huge）没有着落，与大纲对 Ch3 小结「§3.1–§3.8 逐节回收」不符。最小修法：补一句「大页作为可选能力收进 HugePages 扩展 trait，基础 Paging 不背它」。依据: outline-ch34:§构件声明
- [P2] §4.5（§4.5.1） — 「本节按架构逐臂给出」只给了 aarch64 与 riscv64 的 rust_image_main 代码，x86_64 的入口臂只在末段以散文描述，按承诺等第三段代码的读者会落空。最小修法：补 x86_64 的极短臂（arena 入参 → arch_boot_resume_v1），或把承诺改成「给出 aarch64/riscv64 的分道代码；x86_64 见末段与 01 篇」。依据: outline-ch34:§4.5/4.6 完整路径与 C 对照
- [P3] §4.3（Step 2 代码段） — 代码用 `kern_huge` 作为内核高半映射的页尺寸，正文却从未说明它就是 `plan_kernel_mapping` 选出的粒度。最小修法：在引语或注释里加一句「`kern_huge` 是 `plan_boot_pages` 选出的页尺寸（`policy.page_size()`）」。依据: §3.5
- [P3] §3.5（选择阶梯段） — 先讲 `plan_kernel_mapping`，随后又说 `arch_boot_impl` 调用 `plan_boot_pages`，两个入口谁包谁没有交代。最小修法：改成「`arch_boot_impl` 调用 `plan_boot_pages`（先 `support.validate`，再调 `plan_kernel_mapping` 与 `plan_dm_policy`）」。依据: §3.5
- [P3] §4.4（三条形态表之后） — 表已列三行形态，紧接着的「还有第三种执行形态」按行数读是第四种。最小修法：改为「还有另一类执行形态：x86_64/aarch64 的内联测试载体」。依据: §4.4
- [P3] §4.1（riscv64 基址复算段） — 「恒等映射（覆盖低 4GiB，即 VPN[2] = 0..3）」把 Step 1 说成铺满低 4GiB，与 §4.3 的 [ARCH: boot 最小恒等窗口；跨镜像通路不再铺低 4 GiB] 矛盾。最小修法：改为「恒等窗口所在的低 4GiB 地址范围（VPN[2] = 0..3）」。依据: §4.3
- [P3] §4.6（阶段对照表） — 三架构并列 + C 列的对照只有机制与 J 列，全节没有一句把「实现各异、语义同一」说出来。最小修法：表后加一句「三架构在同一阶段做同一件事（J1–J4），差异只在指令与寄存器」。依据: outline-ch34:§4.5/4.6 完整路径与 C 对照

## Verdicts
- §3 OPEN — 依据: outline-ch34:§构件声明
- §3.0 OK — code:§Ch1. 核心抽象
- §3.1 OK — outline-ch34:§3.1, code:§Ch3. 决策清单
- §3.2 OK — outline-ch34:§3.2, code:§Ch3. 决策清单
- §3.3 OK — outline-ch34:§3.3, code:§Ch3. 决策清单
- §3.4 OK — outline-ch34:§3.4, code:§Ch3. 决策清单
- §3.5 OK — outline-ch34:§3.5, code:§Ch3. 决策清单
- §3.6 OK — outline-ch34:§3.6/3.7/3.8 映射与跳转契约, code:§Ch2. 四条不变量
- §3.7 OK — outline-ch34:§3.6/3.7/3.8 映射与跳转契约, code:§Ch3. 决策清单
- §3.8 OK — outline-ch34:§3.6/3.7/3.8 映射与跳转契约, code:§Ch2. 四条不变量
- §失败现场： OK — outline-ch34:§3.1, outline-ch34:§3.2
- §4 OPEN — 依据: outline-ch34:§构件声明
- §4.0 OK — outline-ch34:§Ch4 大纲（实现详解）, code:§Ch4. 衔接声明
- §4.1 OK — outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放
- §4.2 OK — outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放, code:§Ch4. 衔接声明
- §4.3 OK — outline-ch34:§4.3/4.4 建根与成对跳转, code:§Ch2. 四条不变量
- §4.4 OK — outline-ch34:§4.3/4.4 建根与成对跳转, code:§Ch3. 决策清单
- §4.5 OPEN — 依据: outline-ch34:§4.5/4.6 完整路径与 C 对照
- §4.6 OK — outline-ch34:§4.5/4.6 完整路径与 C 对照

## Probes
- 未落地前置: §3.0 的 J1–J4 四条不变量——本章只用编号指路（J1 落 §3.1、J2 落 §3.3/§3.5、J3 落 §3.6、J4 落 §3.8），切片内没有给出四条的判据；读者若未在 Ch1/Ch2 见过，就无法把编号还原成不变量。
- 节序建议: 保持大纲序（§3.1→§3.8、§4.1→§4.6）；§3.3 对 §3.5 的前向依赖（栈顶 = 基址 + 跨距）已显式指路，无需换序。
- 结构判定: Ch3 设计取舍→Ch4 实现的分工成立；§4.1→§4.6 沿装载→建根→跳转的顺序展开，与 §4.0 的问题入口一致。

SUBAGENT WORK END
