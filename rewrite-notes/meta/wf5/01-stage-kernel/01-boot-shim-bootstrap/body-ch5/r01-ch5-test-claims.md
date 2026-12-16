<!-- wf5 {"body_sha": "43c228b4a905ff518d1e22210d448941c789f73872b1e3a0bcd3ad9264dcd1f1", "commit": "720503b15163d92cd31f36901cf59b6375424388", "dispatch": "ses_wf501bootbodych501ch5te9ce666239b35", "reads": {"prompt/briefs/ch5-test-claims.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch5/r01-7b69cf88/artifact/body-ch5-1afc961e.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch5/r01-7b69cf88/ch5-test-claims.prompt.md": 1.0}, "role": "ch5-test-claims", "round": "r01", "rules": "cfea16e1578182cf", "unit": "body-ch5", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "outline-ch5": "abc999355b749c5895b4c365636b656bf503039fed385f03d3a2f8fc76e11d66"}} -->
## Findings
- [P1] §5.3 — 示范称「混合 authority 覆盖」尚未覆盖，但 `test_validate_requiring_sources_does_not_borrow_another_inputs_coverage`（kernel_info.rs:773）已构造本 authority 一条只覆盖 kernel span、另一 authority 两条覆盖投影的记录集，并断言 panic「does not cover the projected map」；该分支已有证据，缺口主张不成立 — 最小修法：改用真正未覆盖的分支作示范（如大纲 §5.3 指定的保留区非物理域用例），或明确写该分支已由现有测试覆盖并另选缺口 — 依据: outline-ch5:§5.3
- [P1] §5.5 — 缺口只登记三态（未测 / 已证明不可测 / 已关闭），漏掉大纲要求的第四态「仅静态可证」（关闭证据是 fail-closed 分支加代码审阅或跨目标编译期布局断言），且「已证明不可测 → 只能是真机门」会把 source-order pin 与编译期布局断言这类纯静态证据错误归入真机门 — 最小修法：补「仅静态可证」一行，并写入大纲给的实例（`run_self_boot` halt 侧、两处 bump 池重叠臂、I1 的 wire 布局） — 依据: outline-ch5:§5.5
- [P3] §5.5 — 正文称「§5.1 现列的十四行」，而 §5.1 表实际列出十五个数据行（含 I3 UEFI 发送侧例外行） — 最小修法：改为「十五行」，或若有意只数 I1–I4 行则写明「十四行不变量证据」 — 依据: outline-ch5:§5.5

## Verdicts
- §5 OK — outline-ch5:§Ch5 大纲
- §5.1 OK — outline-ch5:§5.1, code:§Ch2. 四条不变量
- §5.2 OK — outline-ch5:§5.2, code:§Ch4. 衔接声明
- §5.3 OPEN — 依据: outline-ch5:§5.3
- §5.4 OK — outline-ch5:§5.4
- §5.5 OPEN — 依据: outline-ch5:§5.5
- §5.6 OK — outline-ch5:§5.6

## Probes
- 矩阵核对: §5.1 十五行逐行对应真实测试函数，均含断言或 should_panic，没有只调用不断言的空转测试。
- 缺口反查: §5.3 的混合 authority 分支已有测试覆盖，缺口主张不成立；同节 I1 解码边界、I3 backing、I4 端到端缺口经查确实未覆盖。
- 状态表核对: 正文三态，大纲四态，缺「仅静态可证」。
- 计数核对: §5.5 称「十四行」，表实列十五行。
- 门链核对: §5.4 的 run_all.sh、x86/aarch64 bootmarks、riscv64 U-Boot 六个标记均与脚本一致。

SUBAGENT WORK END
