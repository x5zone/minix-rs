<!-- wf5 {"body_sha": "ed359e85785984a236d5db66b160215bb0b31e34bb3ac8e40675f9c5598f0dc7", "commit": "fc8ec35ec275b4fd3a7654cd90da619af386c715", "dispatch": "ses_wf501bootbodych306navigabb2d438ed36b", "reads": {"prompt/briefs/navigator.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r06-a33dd1e9/artifact/body-ch34-823c8c83.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r06-a33dd1e9/navigator.prompt.md": 1.0}, "role": "navigator", "round": "r06", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "02fe750abff022359b9ebe54ab2fa871c62d9f9cbf907bb8ca6cf515a33d188b", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "f2c5e59355e2028cf9c5e32399b2f831ca1e497db7e0642d340ebcb15a138c2c"}} -->
## Findings
- [P3] §4.6 — 末段讲 riscv64 `jump_to_kmain` 的执行位置探针（`medany`/`la`/`auipc`），与本节标题「arena 与分配器换手的落地」不同题，按标题扫读的读者会整段跳过。最小修法：在该段开头加一句把它接回换手（例如「换手的最后一个可观察点是跳转处的执行位置」），或移到 §4.1 并同步改 §3.6 的「`medany` 见 §4.6」。依据: outline-ch34:§4.6

## Verdicts
- §3 OK — outline-ch34:§Ch3 大纲（设计决策）, code:§Ch3. 决策清单
- §3.1 OK — outline-ch34:§3.1, fact:fact#F4
- §3.2 OK — outline-ch34:§3.2, fact:fact#F1
- §3.3 OK — outline-ch34:§3.3, fact:fact#F5
- §3.4 OK — outline-ch34:§3.4, code:§Ch3. 决策清单
- §3.5 OK — outline-ch34:§3.5, code:§Ch3. 决策清单
- §3.6 OK — outline-ch34:§3.6, fact:fact#F3
- §3.7 OK — outline-ch34:§3.7, code:§Ch2. 四条不变量
- §3.8 OK — outline-ch34:§3.8, code:§Ch2. 四条不变量
- §4 OK — outline-ch34:§Ch4 大纲（实现）, code:§Ch4. 衔接声明
- §4.1 OK — outline-ch34:§4.1, code:§Ch4. 衔接声明
- §4.2 OK — outline-ch34:§4.2, code:§Ch4. 衔接声明
- §4.3 OK — outline-ch34:§4.3, code:§Ch4. 衔接声明
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — outline-ch34:§4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖, code:§Ch4. 衔接声明
- §4.4 OK — outline-ch34:§4.4, code:§Ch4. 衔接声明
- §4.5 OK — outline-ch34:§4.5, code:§Ch4. 衔接声明
- §4.6 OK — outline-ch34:§4.6, code:§Ch4. 衔接声明
- §4.7 OK — outline-ch34:§4.7, fact:fact#F1
- §4.8 OK — outline-ch34:§4.8, code:§Ch4. 衔接声明
- §4.9 OK — outline-ch34:§4.9, code:§Ch4. 衔接声明

## Probes
- 跳读点: §4 开头（artifact:508）给了十站阅读顺序；只看接收构造的读者可按 §4.1 入口表 → §4.4 发送视图与接收构造 → §4.5 落地区 → §4.6 换手连读，UEFI 九动作（§4.2）与取件（§4.3/§4.3A）可后补。
- 结构判定: §3/§4 两级章号下的 h4/h5 子节层次一致（§3.2.2.1、§3.2.3.1 分别挂在 §3.2.2、§3.2.3 下），无跳级，也没有只被提一次就消失的孤儿标题。
- 回读: 无；正文的 §X.Y 指路都能在本切片或已存在的前后章（§1.2/§1.3/§2.2/§5.3）找到落点。

SUBAGENT WORK END
