# 坏样本 — scope 里写了事实

> 这道门（scope_no_facts）必须拒绝这份文件：主线里写了生产者、所有权与时序断言。

- **本篇主线**：
  - ML-1: 接收段的三个对象：`kinfo_t` 由 `pre_init` 在内核 `.unpaged_bss` 里构建；
    `image[]` 是唯一来源；`kmain` 第二次复制到 `.usermapped`。
- **排除范围**：其余归别篇。
