<!-- wf5 {"body_sha": "1013ca468533eb8382231e3f78528fb0c56e0a7a5edfca60b48165770e75ac10", "commit": "e591782b97a5a0be748c17b73426175a43a0bfe9", "dispatch": "ses_wf501bootbodych307navigaed9121d1b0a7", "reads": {"prompt/briefs/navigator.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r07-96c4ff36/artifact/body-ch34-dd11c06d.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r07-96c4ff36/navigator.prompt.md": 1.0}, "role": "navigator", "round": "r07", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "02fe750abff022359b9ebe54ab2fa871c62d9f9cbf907bb8ca6cf515a33d188b", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "f2c5e59355e2028cf9c5e32399b2f831ca1e497db7e0642d340ebcb15a138c2c"}} -->
## Findings
- [P3] §3.2 — 「§3.2.2 的参数表分歧另读」指错层：十条分歧表实际在 §3.2.2.1。最小修法：把该指引改为 §3.2.2.1。依据: outline-ch34:§3.2
- [P3] §3.4 — §3.4.3 标题的 `free_upper_idx` 在正文从未定义，正文只讲 `freepde_start`，读者无法确认两者是同一字段。最小修法：在 §3.4.3 首句加括注「`free_upper_idx` 即 `freepde_start` 在 wire/`KernelInfo` 侧的字段名」。依据: outline-ch34:§3.4
- [P3] §4.4 — 同一段里「两个直核面」与「两个直核路径」指同一对象。最小修法：统一用一个词，并在首次并列处注明二者同义。依据: outline-ch34:§4.4

## Verdicts
- §3 OK — 对照: outline-ch34:§Ch3 大纲（设计决策）、code:§Ch3. 决策清单
- §3.1 OK — 对照: outline-ch34:§3.1、fact:fact#F4
- §3.2 OK — 对照: outline-ch34:§3.2、code:§Ch1. 核心抽象、fact:fact#F1
- §3.3 OK — 对照: outline-ch34:§3.3、code:§Ch2. 四条不变量、fact:fact#F5
- §3.4 OK — 对照: outline-ch34:§3.4、code:§Ch3. 决策清单、fact:fact#F5
- §3.5 OK — 对照: outline-ch34:§3.5、code:§Ch3. 决策清单
- §3.6 OK — 对照: outline-ch34:§3.6、code:§Ch3. 决策清单
- §3.7 OK — 对照: outline-ch34:§3.7、code:§Ch2. 四条不变量
- §3.8 OK — 对照: outline-ch34:§3.8、code:§Ch2. 四条不变量
- §4 OK — 对照: outline-ch34:§Ch4 大纲（实现）、code:§Ch4. 衔接声明
- §4.1 OK — 对照: outline-ch34:§4.1、code:§Ch4. 衔接声明
- §4.2 OK — 对照: outline-ch34:§4.2、code:§Ch4. 衔接声明
- §4.3 OK — 对照: outline-ch34:§4.3、code:§Ch3. 决策清单
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — 对照: outline-ch34:§4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖、code:§Ch4. 衔接声明
- §4.4 OK — 对照: outline-ch34:§4.4、code:§Ch1. 核心抽象
- §4.5 OK — 对照: outline-ch34:§4.5、code:§Ch3. 决策清单
- §4.6 OK — 对照: outline-ch34:§4.6、code:§Ch3. 决策清单
- §4.7 OK — 对照: outline-ch34:§4.7、fact:fact#F1、fact:fact#F2
- §4.8 OK — 对照: outline-ch34:§4.8、code:§Ch4. 衔接声明
- §4.9 OK — 对照: outline-ch34:§4.9、code:§Ch4. 衔接声明

## Probes
- 跳读点: §3.2.2.1 十条参数分歧与 §4.3A 直核辅助面首读可跳过：前者只影响 GET_MONPARAMS 的边角语义，后者是测试/嵌入式形态；主线在 §3.2 五行与 §4.1/§4.4。
- 结构判定: Ch3 八节从协议换代到失败对照递进，Ch4 十节与章首阅读顺序一一对应；两份章末小结都可从标题定位。

SUBAGENT WORK END
