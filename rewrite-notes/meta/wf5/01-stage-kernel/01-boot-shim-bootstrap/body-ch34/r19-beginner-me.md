<!-- wf5 {"body_sha": "925745072d3320e9e8778a278ac2f7ec0b48103e7d8681b8a742dcebbc9f7b39", "commit": "9e7859fd7581080b3fe08f2e0c6a3fbe5b36b819", "dispatch": "ses_wf501bootbodych319beginneca9a755de1e", "reads": {"prompt/briefs/beginner-me.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r19-7a22b563/artifact/body-ch34-1fd5047d.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r19-7a22b563/beginner-me.prompt.md": 1.0}, "role": "beginner-me", "round": "r19", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "3d430346d8b0d56c61434baeb129d9fe22137740f2297e15dea03ce9616a4ec2"}} -->
## Findings
- [P2] §3.2 — `KernelInfo` 行写「从已校验的 `.bss` 落地区构造」，与 §3.7/§4.4 的「先构造、再跑 `validate_requiring_sources`」相反 — 改为「从已落盘的 `.bss` 落地区构造，随后校验」 — 依据: code:§Ch2. 四条不变量
- [P3] §3.3 — 「经 `land_and_store` 落 `.bss` 后构造 `KernelInfo`」顺序反了：v1 是先构造并校验，之后才由 `store_kernel_info` 发布 — 改为「接收侧最终统一经 `land_and_store` 发布 `KernelInfo`」 — 依据: outline-ch34:§3.3
- [P3] §3.1 — `wire` 第一次出现没有解释，定义要到 §3.2.3 才给 — 首次写成「wire（跨镜像的固定宽度字节表示）」 — 依据: outline-ch34:§3.1
- [P3] §3.5 — 「测试衔接」「不是衔接」把「衔接」当作 seam 的技术含义，按字面读不通 — 首次写成「可替换点（测试衔接）」，后文统一用「可替换点」 — 依据: outline-ch34:§3.5
- [P3] §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 — 「`a2` 备用通道」没有说明 `a2` 是什么 — 写成「`a2` 寄存器的备用通道」 — 依据: outline-ch34:§4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖
- [P3] §3.7 — 「建表前的成对门」没有说与什么成对，第一次读会停在「成对」上 — 补「与建表成对：建表前必须通过，不是建表后的后置门」 — 依据: outline-ch34:§3.7

## Verdicts
- §3 OK — 依据: outline-ch34:§Ch3 大纲（设计决策）、code:§Ch3. 决策清单
- §3.1 OK — 依据: outline-ch34:§3.1、fact:fact#F4
- §3.2 OPEN — 依据: code:§Ch2. 四条不变量；对应 Findings 的 [P2] `KernelInfo` 行
- §3.3 OK — 依据: outline-ch34:§3.3、code:§Ch2. 四条不变量
- §3.4 OK — 依据: outline-ch34:§3.4、code:§Ch2. 四条不变量
- §3.5 OK — 依据: outline-ch34:§3.5、code:§Ch3. 决策清单
- §3.6 OK — 依据: outline-ch34:§3.6、code:§Ch3. 决策清单
- §3.7 OK — 依据: outline-ch34:§3.7、code:§Ch2. 四条不变量
- §3.8 OK — 依据: outline-ch34:§3.8
- §4 OK — 依据: outline-ch34:§Ch4 大纲（实现）
- §4.1 OK — 依据: outline-ch34:§4.1
- §4.2 OK — 依据: outline-ch34:§4.2
- §4.3 OK — 依据: outline-ch34:§4.3
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — 依据: outline-ch34:§4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖、code:§Ch4. 衔接声明
- §4.4 OK — 依据: outline-ch34:§4.4、code:§Ch2. 四条不变量
- §4.5 OK — 依据: outline-ch34:§4.5
- §4.6 OK — 依据: outline-ch34:§4.6
- §4.7 OK — 依据: outline-ch34:§4.7、fact:fact#F1
- §4.8 OK — 依据: outline-ch34:§4.8
- §4.9 OK — 依据: outline-ch34:§4.9

## Probes
- 未读懂处: §3.2.1 的 `[ARCH: GET_KINFO …]` 长括注把 32 B 布局、五个读者与删除字段挤在一句里，一次读不完。
- 回读: §3.2 的 `KernelInfo` 行要回读 §3.7 才能确定是「先构造、后校验」。
- 可删句: §4.5 名字池容量的「12 × 16 B（每槽 16 B）」里括注与前半重复。
- 结构判定: Ch3 的「问题 → 主线五行 → 分节」与 Ch4 章首的阅读顺序都有效，帮我定位。
- 术语卡点: §3.4.2 的「两次引导侧注册」与「shim 侧不直接调用 register」并列，第一次读以为互相矛盾。

SUBAGENT WORK END
