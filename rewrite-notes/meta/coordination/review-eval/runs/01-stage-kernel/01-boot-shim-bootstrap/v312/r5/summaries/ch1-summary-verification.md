DOC: 01-boot-shim-bootstrap.md
CHAPTER: 1
VERDICT: FAITHFUL

## 输入核对

摘要第 3 行 `INPUT-SHA256: 2b27fad44351a18bb50c11c55f850db78e501546c87ddb1cb2742021854e97f8`。

Replay: `sha256sum /home/xzhao/github/minix-rs/tmp/review-loop/01-stage/chapters/01-boot-shim-bootstrap/ch1-ad3790cd.md` → `2b27fad44351a18bb50c11c55f850db78e501546c87ddb1cb2742021854e97f8  /home/xzhao/github/minix-rs/tmp/review-loop/01-stage/chapters/01-boot-shim-bootstrap/ch1-ad3790cd.md`，与摘要一致。

## 三项近期事实

### 1. 临时定位符 I1

摘要第 35 行完整保留：发送侧地址只能作为临时定位符，所指内容必须在发送侧内存可被复用之前复制到接收方拥有的存储，复制完成后不得再解引用。切片第 36 行原文同义；摘要第 36 行另保留跨边界句柄/标识与三种破坏现象，摘要第 47、49 行保留物理指针与虚拟指针失败面差异及句柄外延。未发现把“临时定位符”写成可长期依赖的失真。

### 2. 路径角色

摘要第 24 行先声明“角色按路径分记，不用一句通则覆盖所有腿”；第 25 行 C x86（固件通过 E820 声明内存，引导器是发送侧、内存图的转交者与记录写入者），第 26 行 C ARM（`setup_mbi` 用常量自造一条可用区间，内核同时是声明者、写入者、发送侧与所有者），第 27 行 Rust UEFI/DTB 腿（固件声明原始区间，boot-shim 分类、派生并发布）。

摘要第 28 行保留“内核始终是接收方”“发布与所有权按每个区间或记录分别记”“转交者只是搬运，不算来源”；第 29 行保留声明者、所有者、转交者可以重合也可以分开，以及 C ARM 的 `setup_mbi` 是声明者与所有者重合、没有转交者的例子；第 30 行保留固件与引导器角色按 §1.1 分记、C ARM 不能套用 x86 分工的术语警示。切片第 18、45、125 行逐项对应。未发现把 C ARM 说成“固件声明、引导器转交”之类的错误通则。

### 3. C 与 Rust 的镜像位置

摘要第 56–58 行：镜像位置由链接时的布局结果确定；C 侧不把镜像位置放进交接结构，由链接布局重建，只核对物理区间与来源，不作为交接结构载荷参与 I1/I3；Rust 跨镜像腿把 `kern_virt_base`、`kern_phys_base`、`kern_size` 三个链接派生值写进 wire，接收侧按值校验，按值参与 I1/I3。

摘要第 59–60 行保留切片第 116、124 行的术语口径；第 61 行保留切片第 45 行的 Rust 新增门与 C 侧限制（memmap 只抄数值、Multiboot 没有版本字段、`cut_memmap` 不拒绝界外镜像）。未发现“C 也把镜像位置放进交接结构”或“Rust 仅重建、不交付”的错述。

## 完整性与忠实性

- 三类数据（第 20、24、25、26 行）、按值交付（第 28 行）、I1–I4（第 36–39 行）、边界条件（第 41、43、47 行）、错误分支（第 51、53 行）、示例数值与拒绝情形（第 91、96 行）、承重接缝（第 59 行）、范围外派发（第 65–69 行）、术语锚点（第 114–133 行）均在摘要中。摘要第 31–52 行覆盖 I1–I4 及其说明，第 63–69 行覆盖接缝，第 71–78 行覆盖范围与示例。
- 未发现原文无法支撑的断言。锚点抽查回放：

Replay: `grep -n '临时定位符\|setup_mbi\|kern_virt_base\|BootReport' /home/xzhao/github/minix-rs/tmp/review-loop/01-stage/chapters/01-boot-shim-bootstrap/ch1-ad3790cd.md` → 命中第 18、28、36、45、77、88、107、116、118、120、124 行；摘要引用的第 18、28、36、45、116、124 行均能定位到对应陈述。

Replay: `grep -n '临时定位符\|setup_mbi\|kern_virt_base\|kern_phys_base\|kern_size\|E820\|UEFI/DTB\|链接布局' /home/xzhao/github/minix-rs/rewrite-notes/meta/coordination/review-eval/runs/01-stage-kernel/01-boot-shim-bootstrap/v312/r5/summaries/ch1-summary.md` → 命中第 15、25、26、27、29、35、37、45、57、58、59、60、82 行，与上述对账位置一致。

## 非阻断观察

- 摘要第 27 行只写“boot-shim 分类、派生并发布”，未保留切片第 28 行的 `BootReport` 类型名；角色语义完整，类型名可在下游按需回查。
- 摘要第 29、45 行未显式复述切片第 45 行“所有者是负责发布完整数据的一方”“声明者是产生数据并给出依据的一方”两句定义；I3 与 I2 的判据已覆盖其含义。
- 摘要第 77 行把切片第 91 行的 I4 数值检查标为“接受判据”，未同时列出切片第 94 行“交接载荷与交接结构记录均通过各自适用的 I1–I4”的完整接受结论；属压缩表述，非事实错误。

结论：三项近期事实全部在场且无失真；未发现下游判断所需的阻断级缺漏或错误。VERDICT: FAITHFUL
