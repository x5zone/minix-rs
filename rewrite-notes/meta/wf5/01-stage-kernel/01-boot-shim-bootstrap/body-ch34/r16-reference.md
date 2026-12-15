<!-- wf5 {"body_sha": "fa63d68a20d255d3b3b0bfdc8d4dbbc38906ae207c3ffba6daa31dd8f8744da4", "commit": "1062c8ceb2e848684caac97b94f207f31225cc30", "dispatch": "ses_wf501bootbodych316refere98359a648790", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r16-5e5dee8b/artifact/body-ch34-8f0902c5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r16-5e5dee8b/reference.prompt.md": 1.0}, "role": "reference", "round": "r16", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "3d430346d8b0d56c61434baeb129d9fe22137740f2297e15dea03ce9616a4ec2"}} -->
## Findings
- [P3] §3.2 — 字段台账段：「当前交接结构中只有 `KinfoStruct.user_sp`」把 GET_KINFO 载荷说成交接结构，与上段「KinfoStruct 是 32 B 的 GET_KINFO 载荷」相抵，随机翻到这里的读者会以为 user_sp 仍在交接里。最小修法：改成「当前活着的 user_sp 只有 KinfoStruct.user_sp（GET_KINFO 载荷）」。
- [P3] §3.2 — 参数表段：「主表十处都落在 `GET_MONPARAMS` 的 wire 上可观察」把 syscall 返回的参数字节叫 wire，而本篇 wire 专指 `BootHandoffV1` 的跨镜像字节表示，概念混名。最小修法：改成「GET_MONPARAMS 返回的参数字节上可观察」。
- [P3] §4.2 — 描述符分类段：四类容量上限中 `side_cap` 只出现这一次，没有释义、数值或定义处，而其余三个都能在 §3.2.3.1 / §4.5 找到落点。最小修法：补一句 `side_cap` 是什么、在哪定义，或与其余三个并列回指。
- [P3] §4.5 — 「读数见 §3.2 的 `res=127 zeroed=127`」只指到父节，实际读数在 §3.2.4 的深拷不变量段，查表要再跳一层。最小修法：把 §3.2 改成 §3.2.4。

## Verdicts
- §3 OK — §3, outline-ch34:§Ch3 大纲（设计决策）
- §3.1 OK — §3.1, outline-ch34:§3.1, fact:fact#F4
- §3.2 OK — §3.2, outline-ch34:§3.2, code:§Ch1. 核心抽象
- §3.3 RESOLVED — F-30104f2f832e — "wire 解码拒绝 `id != local_source`；语义身份只用 `(input_object, local_source)`"
- §3.4 OK — §3.4, outline-ch34:§3.4, fact:fact#F5
- §3.5 OK — §3.5, outline-ch34:§3.5
- §3.6 OK — §3.6, outline-ch34:§3.6, fact:fact#F3
- §3.7 OK — §3.7, outline-ch34:§3.7
- §3.8 OK — §3.8, outline-ch34:§3.8, code:§Ch2. 四条不变量
- §4 OK — §4, outline-ch34:§Ch4 大纲（实现）, code:§Ch4. 衔接声明
- §4.1 OK — §4.1, outline-ch34:§4.1
- §4.2 OK — §4.2, outline-ch34:§4.2
- §4.3 OK — §4.3, outline-ch34:§4.3
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — §4.3A, outline-ch34:§4.3A
- §4.4 OK — §4.4, outline-ch34:§4.4
- §4.5 OK — §4.5, outline-ch34:§4.5
- §4.6 OK — §4.6, outline-ch34:§4.6
- §4.7 OK — §4.7, outline-ch34:§4.7
- §4.8 OK — §4.8, outline-ch34:§4.8
- §4.9 OK — §4.9, outline-ch34:§4.9

## Probes
- 缺数字: §4.5 `MEMMAP_REGION_STORE_LEN = 128` 只写“直接定义在 globals.rs”，未与 §3.2.3.1 的 `WIRE_MEMMAP_CAP = 128` 对上口径，随机翻到本节要回读 §3.2.3.1 才知道 128 的来源。
- 回读: §4.2 全节用 `EBS` 简称，首次定义在 §3.2.1，从 §4.2 打开需回跳一次。
- 回读: §3.1 的「三条 v1 路径」早于 §3.2.3 对「协议身份 v1 / 信封版本 v10」的区分，随机打开 §3.1 可能把 v1 当成信封版本。

SUBAGENT WORK END
