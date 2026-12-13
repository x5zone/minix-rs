<!-- wf5 {"body_sha": "cbd183ebb52c7802ec18bc2de0f1bf8d00b576733f3ca3c2febb5e8ecb05dd90", "commit": "f77aad53c98733db6d640f2c7513a5597ef95ef2", "dispatch": "ses_wf501bootbodych305editor9941b8b189ec", "reads": {"prompt/briefs/editor.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r05-17d0174c/artifact/body-ch34-7b263105.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r05-17d0174c/editor.prompt.md": 1.0}, "role": "editor", "round": "r05", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "02fe750abff022359b9ebe54ab2fa871c62d9f9cbf907bb8ca6cf515a33d188b", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "f2c5e59355e2028cf9c5e32399b2f831ca1e497db7e0642d340ebcb15a138c2c"}} -->
## Findings
- [P3] §3 开头 — I1–I4 被统称「设计侧 wire 不变量」，但 I3（所有权）与 I4（校验顺序）不是 wire 属性，上游口径是「设计侧交接不变量」。 — 把「设计侧 wire 不变量」改为「设计侧交接不变量」。 — 依据: §3.2
- [P3] §3.3（`AddressDomain::Virtual` 句） — 只写「普通记录在来源门被拒」，漏了 `UefiExcluded` 可解码为非物理 provenance 的例外，接受集不完整。 — 句末补「（`UefiExcluded` 例外仅作 provenance，覆盖审计忽略它）」。 — 依据: outline-ch34:§3.3、code:§Ch3. 决策清单
- [P3] §4.3A（覆盖表后） — 未说明本节「失败覆盖」是验证覆盖而非 §3.8 的不变量对照，也未回指 §3.8 的失败形态。 — 表后加一句「本节失败覆盖指验证覆盖，不是 §3.8 的不变量对照；失败形态回指 §3.8。」 — 依据: outline-ch34:§4.3A、code:§Ch4. 衔接声明

## Verdicts
- §3 OK — outline-ch34:§Ch3 大纲（设计决策）、code:§Ch3. 决策清单
- §3.1 OK — outline-ch34:§3.1、fact:pre、fact:fact#F4
- §3.2 OK — outline-ch34:§3.2、code:§Ch1. 核心抽象、fact:fact#F1
- §3.3 RESOLVED — F-f6d4a22b2a80 — "wire 侧 `ram_authority` 只接受 0/1，其他值在解码时即 `BadRamAuthority` 拒绝，整包 fail-closed，不落到 `KernelInfo`"
- §3.4 OK — outline-ch34:§3.4、code:§Ch2. 四条不变量
- §3.5 OK — outline-ch34:§3.5、code:§Ch3. 决策清单
- §3.6 OK — outline-ch34:§3.6、fact:fact#F3、code:§Ch3. 决策清单
- §3.7 OK — outline-ch34:§3.7、code:§Ch2. 四条不变量
- §3.8 OK — outline-ch34:§3.8、fact:fact#F2
- §4 OK — outline-ch34:§Ch4 大纲（实现）、code:§Ch4. 衔接声明
- §4.1 OK — outline-ch34:§4.1、code:§Ch4. 衔接声明
- §4.2 RESOLVED — F-bfb188e7bb75 — "`fill_map_tables` 内先 `preflight_dtb`（`NeedBiggerBuffer` 时扩大 buffer 重试），再 `pair_and_classify`（配对循环）分类并 `ExitBootServices`（同一 MapKey）"
- §4.3 OK — outline-ch34:§4.3、code:§Ch4. 衔接声明
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — outline-ch34:§4.3A、code:§Ch4. 衔接声明
- §4.4 OK — outline-ch34:§4.4、code:§Ch1. 核心抽象
- §4.5 OK — outline-ch34:§4.5、code:§Ch4. 衔接声明
- §4.6 OK — outline-ch34:§4.6、code:§Ch2. 四条不变量
- §4.7 OK — outline-ch34:§4.7、fact:fact#F1、fact:fact#F2
- §4.8 OK — outline-ch34:§4.8、code:§Ch4. 衔接声明
- §4.9 OK — outline-ch34:§4.9、code:§Ch4. 衔接声明

## Probes
- 可删句: §4 章首「下列各表按表格列数逐列对齐，读者可按行核对。」只是表格格式说明，删掉不损失语义。
- 回读: §3.2.2 的 16 → 13 → 14 → 10 字段计数链需要读两遍才能跟住。
- 结构判定: Ch3/Ch4 构件齐全（两章小结、§3.8 失败对照、Ch4 无失败对照），术语均行内定义。

SUBAGENT WORK END
