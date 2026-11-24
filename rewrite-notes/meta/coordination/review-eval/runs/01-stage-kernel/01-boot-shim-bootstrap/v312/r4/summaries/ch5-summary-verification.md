DOC: 01-boot-shim-bootstrap.md
CHAPTER: 5
VERDICT: FAITHFUL

## 输入一致性

Summary 第 3 行记录的 `INPUT-SHA256: 6df6cfd8…ddc25` 与实际切片同一，验证针对的就是该摘要所依据的文本。

REPLAY: `sha256sum tmp/review-loop/01-stage/chapters/01-boot-shim-bootstrap/ch5-5fc84ca3.md` → `6df6cfd80d657467e90cf195bd0a7a07e4b2ae387da0659f54d307fd5b4ddc25`；`wc -l` → `107`。

## 宿主读数（专项核对）

四个读数与第 34 行逐字一致，顺序、包名、形态与分母均无改动：`cargo test -p minix-boot --lib` 190/0、`-p boot-shim --lib` 136/0、`-p minix-kernel --features mock --lib` 866/0/8、`-p minix-elf --lib` 27/0。Summary 第 24 行四项齐全；第 26 行最小示例引用的 190/0 与 866/0/8 与第 89 行一致。

REPLAY: `grep -n -E '190/0|136/0|866/0/8|27/0' tmp/review-loop/01-stage/chapters/01-boot-shim-bootstrap/ch5-5fc84ca3.md` → 命中第 34 行与第 89 行，读数与 Summary 第 24、26 行相同。

## “不证明什么”列（专项核对）

逐行对账第 25–30 行的矩阵，四项均无遗漏、无反向表述：

- I1：第 27 行三项（不证明任意畸形 wire、负控只覆盖已知变体、aarch64 UEFI 只到发送侧分类点）全部落在 Summary 第 11 行。
- I2：第 28 行“UEFI 腿的 source 由分类器直写 wire，宿主只测分类器”落在 Summary 第 13 行。
- I3：第 29 行的两层（覆盖深度不同 + 不证明覆盖范围外无未检查调用点 + 不证明所有调用点遵守 one-shot）落在 Summary 第 14–15 行；第 29 行细分的三条深度陈述另在第 21 行，落在 Summary 第 42–44 行，未把 riscv64 `bootface` 的 fail-closed 或 aarch64 直核的 SMP 判据误写成走到 `kmain`。
- I4：第 30 行的“不证明所有畸形布局、只覆盖接收侧已构造负例、aarch64 UEFI 未执行接收侧 I4 校验”落在 Summary 第 17 行；“v1 发送侧窗口消费（`prepare_kernel_image_v1`）不在 §5.4 门链内”“接收侧顺序由调用序与代码走查保证”落在 Summary 第 18 行。

## 锚点抽查

Summary 的 `第 N 行` 锚点全部指向切片中的对应内容，未发现错行：第 7 行是问题入口，第 17 行是证据标签，第 19 行是“不能互相借用”，第 21 行是 I3 三条深度陈述，第 23 行是成员差异与 SKIP 定性，第 34 行是宿主读数，第 38 行与第 44–46 行是 §5.3 机制表，第 48 行是零化结论，第 52 行是 `DTB_CFGTABLE=1` 语义，第 54、58–64 行是腿成员与门链，第 68–74 行是缺口记录，第 78 行是 SKIP/负控误读，第 82–89 行是最小示例，第 93–97 行是小结，第 101–106 行是术语。

REPLAY: `grep -n -E '不证明|one-shot|prepare_kernel_image_v1|发送侧分类点|SKIP' tmp/review-loop/01-stage/chapters/01-boot-shim-bootstrap/ch5-5fc84ca3.md` → 命中第 19、25、27、29、30、42、44、46、60、68、78、97、104 行，与 Summary 的引用行一致。

## 非阻断观察（不影响判定）

- 跨章指针被概括为“第 4 章”“第 3 章”（Summary 第 18、41、49 行），切片原文给的是 §4.2、§4.4.1、§3.6、§3.2.4；因 Summary 同时保留 §5.1 第 30 行等章内锚点，下游可回查，故属概括而非失真。
- Summary 第 25 行“真机门也不反过来证明宿主侧的形状约束”是第 19 行“不能互相借用”的推论，非逐字原文，语义不冲突。
- §5.0 的前置概念清单（第 11–13 行）未收录，对证据矩阵的下游使用非必需。

结论：宿主读数零偏差，“不证明什么”列逐项完整，锚点可重放核对，摘要足以支撑下游对本章证据边界的引用。
