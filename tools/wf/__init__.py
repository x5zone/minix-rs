"""tools.wf — 一个闭环 × 一张表：按位置登记 verdict 的审查编排器（提案见
prompt/TODO-workflow-glm5.4-20261130.md）。

子模块：
  harness    两个 harness 会话库的只读适配（zcode / opencode），归一成同一接口
  positions  把产物切成位置（标题节、条目、符号），并给出每个位置的内容 blob
  report     评审报告的模板生成与解析（同源，含往返测试）
  ledger     只追加的事件账本
  engine     plan / result / decide / verify / progress 的规则
  cli        命令行入口；`--self-test` 跑全部负例
"""
