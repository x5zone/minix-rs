# 01-boot-shim-bootstrap — Ch5 大纲

## 本质 / 大纲原则

测试不是证明代码正确，而是逐条说明四条不变量各自被什么证据支撑、什么证据不能支撑。

## 构件声明

- 章首第一句：前面设计了机制，这一章问的是每条不变量凭什么算被验证。
- 小结声明：需要 —— 证据边界是本章唯一的独立结论，后续不重述。
- 术语候选：宿主测试：在开发机上运行目标代码的测试（可用 mock 替代硬件），与真机门相对，本章需要它来划清能证明什么；真机门：需 QEMU/硬件的门，本章需要它来承接宿主测试不能证明的结论。
- 失败对照位置：无
- 边界说明：§5.6 列的是测试反例，不是设计失败对照；设计失败对照只在 Ch3。

## Ch5 大纲

### 5.1 证据矩阵

- 讲什么：设计侧 I1–I4（交接不变量，跨镜像 wire、U-Boot shim 与两个直核面共用；与正文 §1.2 接收侧同名编号语义不同）各自由哪些测试或门正向支撑、又被哪些反例界定不能支撑。I1 值可跨镜像、指针不可：编译期布局断言（跨目标编译，不是宿主测试）与 `envelope_contains_no_sender_pointers`、`envelope_contains_no_static_slice_pointers` 两个无指针扫描测试；I2 来源与 authority：`test_validate_rejects_span_without_source_record`、`authority_binding_requires_a_record_from_the_declared_input`；I3 所有权明确：`report_exposes_only_the_committed_prefixes` 与 `fill_modules_twice_is_refused`/`fill_platform_twice_is_refused`/`fill_param_twice_is_refused`/`fill_map_tables_twice_is_refused`/`fill_source_records_twice_is_refused` 五个单次填充测试；UEFI 通路的例外由 `source_records_cover_the_classified_map_per_descriptor` 证明分类器直写 wire 的 per-descriptor 覆盖；I4 先校验后消费：`test_validate_requiring_sources_rejects_an_empty_partition`、`check_boot_postconditions` 的拒绝用例，以及 `kernel_entries_store_before_any_page_allocation` 的 source-order pin。
- 学会什么：能把任一不变量映射到正反两类证据，并指出矩阵中仍缺的行。
- 代码锚点：`os/libs/minix-boot/src/handoff_v1.rs:WireBootModule`；`os/libs/minix-boot/src/handoff_v1_write.rs:envelope_contains_no_sender_pointers`；`os/libs/minix-boot/src/handoff_v1_write.rs:envelope_contains_no_static_slice_pointers`；`os/libs/minix-boot/src/kernel_info.rs:test_validate_rejects_span_without_source_record`；`os/libs/minix-boot/src/boot_storage.rs:fill_source_records_twice_is_refused`；`os/libs/minix-boot/src/kernel_info.rs:test_validate_requiring_sources_rejects_an_empty_partition`；`os/boot-shim/src/ebs_pair.rs:source_records_cover_the_classified_map_per_descriptor`
- 教学要点：先讲不变量与它要排除的失败，再给测试名；不把绿色测试当覆盖证明。

### 5.2 宿主与真机边界

- 讲什么：宿主测试的能力边界：I1/I3 的结构约束与 I2/I4 的校验拒绝可在宿主证明；真实分页切换、真实固件交接、三架构启动不能由宿主测试证明，留给 §5.4 的真机门。编译期跨目标断言（I1 的 wire 布局）既不是宿主测试也不是真机门，单独列为第三类证据。宿主对不可执行路径只能做 source-order pin（见锚点），不能替代真机执行。
- 学会什么：拿到一份宿主测试报告，能指出它不能替代哪一类真机证据或编译期断言。
- 代码锚点：`os/kernel/tests/init_protection_order_pin.rs:protection_store_refresh_load_entry_base_order`
- 教学要点：用“能证明/不能证明”两列表；不列真机门清单（门链在 §5.4）。

### 5.3 机制到证明对象

- 讲什么：从 Ch1–Ch4 的机制段落反推 §5.1 矩阵尚未覆盖的证明问题：值跨镜像（I1）、来源记录（I2）、单次填充（I3）、建表前校验（I4）各还缺什么断言；只列新增问题，不复述 §5.1 已有测试。示范：非物理域守卫在保留区路径上的直接用例。authority 过滤已由 `authority_filter_tests` 覆盖（`uefi_projection_cannot_be_covered_by_a_dtb_memory_record` 与 `reserved_projection_is_also_authority_filtered` 分别验自由区与保留区），非物理域拒绝已由 `the_source_audit_ignores_non_physical_records` 覆盖自由区的 `records_cover`；但保留区走 `records_cover_mixed`（按种类按页外扩），现有用例没有把一条保留记录改成非物理域再断言 `ReservedSpanWithoutSource`。新测试的断言对象是“kind 为保留、范围（含未对齐）与 authority 都匹配、只有地址域不是 `Physical`”的记录：外扩后本来覆盖保留区，审计仍须拒绝；改回 `Physical` 后通过。它与自由区用例的区别在于穿过按页外扩路径，失败条件是把非物理域记录算进保留区覆盖。
- 学会什么：能从一段机制描述写出一个新测试的断言对象与失败条件。
- 代码锚点：`os/libs/minix-boot/src/memmap_source.rs:audit_source_coverage_for`
- 教学要点：一机制一问；与 §5.1 的分工是“已有证据 vs 新增问题”。

### 5.4 真机门链

- 讲什么：真机门链的三类覆盖与顺序：① `run_all.sh` 的测试内核矩阵（x86/aarch64/riscv 的 hello-boot、test-memmap、test-paging-enable、test-kernel-map），回答内存布局、分页切换与高半映射是否成立；② x86 手工 shim 的 bootmarks 门 `test-shim-bootmarks-x86.sh`，回答 shim→独立镜像的 bootmarks 全序；aarch64 的 `test-shim-bootmarks-aarch64.sh` 只回答 shim 加载段（不判独立镜像是否存活）；③ riscv64 U-Boot 全链门 `test-riscv64-uboot-shim.sh`（6/6 标记），回答 U-Boot→shim→kernel 全链是否打通；`test-riscv64-uboot.sh` 单列为 U-Boot 直载 hello 链，回答固件换手透明。门链依赖：① 是 ②③ 的前提；② 补 x86 的 shim→独立镜像全序与 aarch64 的 shim 加载段；③ 独立验证 riscv 链路。
- 学会什么：能说出一个结论为什么必须由哪类真机门回答，以及门链缺一环时证据链断在哪。
- 代码锚点：`os/qemu-tests/test-kernels/kernel/bootstrap/test-memmap/src/main.rs:main`
- 教学要点：不展开硬件细节；只讲门与结论的对应。

### 5.5 缺口与关闭

- 讲什么：已知证据缺口的登记口径：以“x86 hello-boot 门不检查 memmap 覆盖”为例，缺口登记为“未测”，由 test-memmap 门关闭后转“已关闭”。区分四态：“未测”（可补测试）；“已证明不可测”（宿主不可执行，关闭证据只能是真机门，真机门通过后转“已关闭”，如切页表入口不能在宿主执行，记“已证明不可测”，`test-paging-enable` 门通过后转“已关闭”；宿主侧的 `kernel_entries_store_before_any_page_allocation` 只是辅助的写入次序证据，不能单独关闭该缺口）；“仅静态可证”（无法由运行时测试或真机门稳定触达，关闭证据是 fail-closed 分支加代码审阅，或跨目标编译期布局断言；如设计 Ch4 登记的 `run_self_boot` halt 侧与两处 bump 池重叠臂只靠代码审阅兜底，I1 的 wire 布局由跨目标编译断言钉住）；“已关闭”（关闭证据已通过）。不引入上游没有的缺口账本，只用四态表。
- 学会什么：能把一个缺口写成四态之一，并给出关闭证据。
- 代码锚点：`os/kernel/tests/store_before_alloc_pin.rs:kernel_entries_store_before_any_page_allocation`
- 教学要点：状态迁移必须有证据；不写“以后再说”。

### 5.6 反例与边界

- 讲什么：恒真测试、只调用不断言、错把宿主当真机的三类测试反例（不是设计失败对照），每类给一个可观察的错误结论。
- 学会什么：识别无效证据，并能说出它冒充了哪条不变量的证据。
- 代码锚点：`os/boot-shim/tests/ebs_boundary_audit.rs:pairing_audit_detects_an_injected_violation`
- 教学要点：只讲有学习价值的反例；与 §5.2 的边界表回指，不重复。

## 审查

三架构: 无新语义（本章是测试章，不引入新机制；x86/aarch64/riscv 门链实现各异、语义同一，只验证前四章既有语义，不产生架构差异）。
大纲必须过 instructional-outline + editor-outline + reader-b 三份 3/3；
`INPUT-SHA256` 等于大纲 sha。
