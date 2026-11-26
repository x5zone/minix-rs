# style-baseline — 存量篇的显式文风基线

只用于**已经存在**的正式篇目：`doc-style-lint --diff-file` 在零新增行时，如果没有本目录
对应的 `.allow` 文件，就按全量检查；有 `.allow` 文件则暂准通过并打印提示。

新稿/重写稿不要创建 `.allow`。D01 重写（P4）时删除对应文件。
