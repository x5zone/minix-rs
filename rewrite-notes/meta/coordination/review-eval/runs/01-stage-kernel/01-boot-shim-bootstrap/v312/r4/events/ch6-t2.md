DOC: 01-boot-shim-bootstrap.md
CHAPTER: 6
UNIT 6.0: PASS — 导读声明的 6.1–6.8 内容与实际章节一一对应，前置概念均指向前面章节，未在本章内自造未定义术语。 `[ch6-5fc84ca3.md:7]`
UNIT 6.1: PASS — 里程碑表的适用腿标注自洽：`step0 validate ok` 仅直核面、`step1+2` 覆盖两个直核面加三条 v1 发送腿、`kernel-image: step4 …` 仅 aarch64 v1 接收腿；`v0`–`v4` 两次打印与“v1 发送腿只打子步”的说明不冲突，`[raw] arena=`/`v4`/`step1+2` 三档停点顺序与 6.3 一致。 `[ch6-5fc84ca3.md:45]`
UNIT 6.2: PASS — 四条 panic 约束与 6.5、6.7 的复述一致；诊断钩子的“每个二进制各自一份 `.bss`”与直核面/v1 接收侧两处注册点的说法前后一致，未把 shim 侧落空误写成内核侧判据。 `[ch6-5fc84ca3.md:82]`
UNIT 6.3: PASS — 前两行明确标为 C 原作对照，其余行的触发点、现场信号、下一步与 6.1 的三档停点和 6.4 的三层排查对得上；降级 `assert_bootstrap_outside_memmap` 的范围说明与 6.1 和 6.7 一致。 `[ch6-5fc84ca3.md:90]`
UNIT 6.4: PASS — 五条真机门脚本成员与 §5.4 一致，aarch64 直核面不在五条内的说明正确；两条裸 QEMU UEFI 命令均带 `-serial stdio`，串口捕获层可达；GDB 第三层的断点与 6.1 的接收腿分工一致。 `[ch6-5fc84ca3.md:116]`
UNIT 6.5: PASS — 正确路径与错误路径的对照与 6.2 一致，后果描述（第二次故障覆盖原始 panic）没有与 panic 约束冲突。 `[ch6-5fc84ca3.md:174]`
UNIT 6.6: PASS — 最小示例命令与 6.4 第一层相同，预期关键行的出现顺序与 6.1 路标及 §5.4 判据一致。 `[ch6-5fc84ca3.md:183]`
UNIT 6.7: PASS — 小结五条分别复述 6.1、6.2、6.1、6.4、6.3 的结论，未新增与正文冲突的断言。 `[ch6-5fc84ca3.md:187]`
UNIT 6.8: PASS — 术语定义与正文用法一致：EBS、裸串口、里程碑路标、生产腿、v1 腿/直核面、`CR2`/`epc` 的口径均能在 6.1–6.7 中找到对应用法。 `[ch6-5fc84ca3.md:195]`
grep -n '^UNIT 6\.' rewrite-notes/meta/coordination/review-eval/runs/01-stage-kernel/01-boot-shim-bootstrap/v312/r4/unit-audit/ch6-final.md
