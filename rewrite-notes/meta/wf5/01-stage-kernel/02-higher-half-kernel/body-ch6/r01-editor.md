<!-- wf5 {"body_sha": "17fa09e06f0b8e6da1afce4f12779f606fb6c998dd8ce34d6a1a1eeb6c70db3d", "commit": "d82c7e8be28d37823e063aba955f979f3f1d8c4c", "dispatch": "ses_wf502highebodych601editor6653b8dcd01f", "reads": {"prompt/briefs/editor.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch6.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch6/r01-d9e393fd/artifact/body-ch6-8eb36685.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch6/r01-d9e393fd/editor.prompt.md": 1.0}, "role": "editor", "round": "r01", "rules": "96a31eba71f10e3f", "unit": "body-ch6", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "outline-ch6": "1507ddc678490ced0bde12abd68d210ba3e9575e0e158caddea4940c3819040c"}} -->
## Findings
- [P1] §6.2 — 正文三处用英文直译词「direct leg」（第 76、82、95 行），对应禁用的「腿」类直译，中文书里没有通行说法 — 最小修法：三处统一改为「direct 通路」或「低地址直跳通路」（如「低地址直跳通路的 `la` 取低地址后加 delta」） — 依据: §6.2, §6
- [P1] §6.2 — 大纲「构件声明」把失败对照标为「无」，正文第 97–113 行仍以「失败现场如下」之名保留失败对照功能（把高半取指失败归因于 `AT()` 的具体误判 + 复算命令） — 最小修法：删去「失败现场如下」整块及前置 `---`，把「先 `readelf -lW` 查 VMA/LMA 与 Step 2，排除后才怀疑换栈/跳转」一句并入 §6.1 第 2 行的确认动作 — 依据: §6.2, §6.0
- [P2] §6.2 — 第 87 行「预期：…」与第 89–95 行「五组命令的预期输出：…」逐项重复同一份预期读数，读者要读两遍 — 最小修法：删去第 87 行的汇总「预期」段，只保留第 89–95 行的分组预期（或反向删列表留一句） — 依据: §6.2, §6
- [P2] §6.0 — 「#### 问题入口」小标题与「阅读本节前需要以下基础」清单和章首段重复，且属于标签通路、构件声明未列 — 最小修法：删去 §6.0 整节，把 EBS 释义与两条前置基础并入章首段或就近行内定义 — 依据: §6.0, §6
- [P2] §小结 — 三条小结停在「三层顺序 / 三个时刻 / 入口标记」的原则复述，不是 Ch6 要求的现象→小节路由表 — 最小修法：改为 3–4 行路由表，每条症状对应到 §6.1 哪一行与 §6.2 哪组命令（如「布局读数异常 → §6.1 第 3/6 行 + §6.2 第一/三组」） — 依据: §小结, §6.2
- [P3] §6.1 — 表格首行症状格里塞入三层嵌套括注（三个故障时刻 + 两处回指），单格过长不易扫读 — 最小修法：把三个时刻的区分移到表格下方一行「故障时刻判别」注记 — 依据: §6.1, §6

## Verdicts
- §6 OK — 依据: §6, §6.0
- §6.0 OPEN — 依据: §6.0, §6
- §6.1 OK — 依据: §6.1, §6
- §6.2 OPEN — 依据: §6.2, §6
- §小结 OPEN — 依据: §小结, §6.2
- §术语 OK — 依据: §术语, §6.2

## Probes
- 可删句: §6.2 第 97–113 行「失败现场如下」整块，与 §6.1 第二行及 §6.2 第一/三组重复
- 结构判定: Ch6 使用说明型章，§6.0 导读与章首段职责重叠
- 回读: 分诊表与五组命令能支撑读者自查，但预期输出重复两遍打断回读
- 母语检查: 检出英文直译「direct leg」三处，其余中文通顺
- 三架构: §6.2 注释分别给出三架构 L4 平移量与 GDB 寄存器名，点明语义同一
- 构件核对: 失败对照声明为无而正文保留「失败现场」，属构件功能违规
- 依据引用: 五组命令的 L3b/L5/L9、FAIL 行集合、阶段路标均已在源码核对
- 盲区: 未逐条实跑 QEMU 与 GDB 流程，只做静态核对
- 自评: 本轮给 2 条 P1、3 条 P2、1 条 P3，findings 均给最小修法与替代建议

SUBAGENT WORK END
