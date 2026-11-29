# 02-higher-half-kernel 轨迹（HY4 夜七，全新重跑）

> 本夜起点：D02 全部 14 步 pending。

## 一、14 步逐行表
| 步 | status | 轮次 | 门 | 派发 | me | 处置 |
|---|---|---|---|---|---|---|

## 二、每步循环历史

## 三、上游回退记录

## 四、REPEATED-DEFECT

## 五、gaps

## 六、阶段 A 修复记录

## 七、真实代码变更

## 阶段 A 修复记录（夜七）
### 第 1 轮
- 缺陷 P1（step6，轨迹绑定）：design-review 的 CE 证据按 brief 写「命令 → 输出摘要」，
  replay_evidence 把整行当 shell，尾部 `→ rows[0]...` 致 exit=2、complete 卡住。
- 修法：`tools/workflow-run.py:ce_evidence_commands` 在 replay 前截去 `→`/`=>`/`<-` 之后
  的注解，仍真跑同一条命令、门不放宽。
- 验证：`workflow-run --self-test rc=0`；step6 complete 重跑。服务 G3。
- PENDING（需另一 agent 交接）：me 报告用中文「判决一/二/三」被 A3 判无节号；
  me 事件在 subagent 尚未 flush 时登记为 weak，需重登记——均属主对话操作纪律。
