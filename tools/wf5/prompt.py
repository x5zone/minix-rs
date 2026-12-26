"""prompt — 评审任务说明：位置、上游、术语、已裁决事项、未结 finding 与修复的 diff。

质量规则在这里落地。P0–P3 的判据、报告格式、RESOLVED 的引文要求、探针的位置、
「判断只看一手材料」这些句子逐字沿用旧引擎——它们是内容判断规则，不是状态机的一部分。
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

from . import artifact, codeset, config, report, table
from .gitview import GitView, norm_ws


@dataclass
class Pending:
    id: str
    level: str
    location: str
    claim: str
    fix: str
    state: str            # open / fixed
    fix_commit: str = ""
    diff: str = ""


@dataclass
class Input:
    doc: str
    unit: table.Unit
    role: table.Role
    round_id: str
    dispatch: str
    head: str
    prompt_rel: str
    out_rel: str
    read_paths: list[tuple[str, str]]
    positions: list[str]
    cite_ids: list[str]
    upstream_lines: list[str]
    upstream_positions: list[str]
    pending: list[Pending]
    waived: list[tuple[str, str, str]]      # (id, level, claim)
    ce_lines: list[str] = field(default_factory=list)   # code 单元的 CE 机械层结果表
    scope_lines: list[str] = field(default_factory=list)  # code 单元的判定范围（code-scope.txt）
    risk_lines: list[str] = field(default_factory=list)  # test-audit 的有限风险候选清单
    audit_dir: str = ""                                 # test-audit 的实验目录（可写）
    notes: str = ""
    granularity: str = "coarse"
    root: Path = field(default_factory=lambda: config.ROOT)


def read_plan(doc: str, unit: table.Unit, brief: str, gv: GitView,
              head: str, rdir_rel: str,
              units: dict[str, table.Unit] | None = None) -> list[tuple[str, str, str | None]]:
    """必读集的唯一派生：(路径, 说明, 切片正文或 None)。

    `build_read_paths` 用它写切片；`accept._expected_reads` 只取路径核对。
    两份同构的派生是未来漂移的来源（me-agent 2026-12-06 建议合并），这里只留一份。
    """
    exists = lambda rel: gv.show(head, rel) is not None or (gv.root / rel).is_file()
    out: list[tuple[str, str, str | None]] = [(brief, "你的职责说明", None)]
    for rel in config.COMMON_RULES + config.UNIT_RULES.get(unit.kind, ()):
        if exists(rel):
            out.append((rel, "质量规则（判据原文，必须自己读到）", None))
    art = artifact.at(gv, doc, unit, head)
    if unit.kind in ("doc", "seam") and unit.chapters:
        text = artifact.chapter_slice(unit, art.text if art else "")
        out.append((f"{rdir_rel}/artifact/{unit.key}-{hashlib8(text)}.md",
                    "被审对象（本章切片）", text))
    else:
        out.append((unit.path, "被审对象", None))
    units = units if units is not None else table.units_for(doc)
    for ik in unit.inputs:
        iu = units.get(ik)
        if iu is None:
            continue
        # seam 的被审切片已覆盖 Ch1–Ch7，不再把同文件章子集的上游正文/ch7 单元重复列为必读（§14.4-A4）
        if (unit.kind == "seam"
                and iu.kind in ("doc", "seam")
                and iu.path == unit.path
                and iu.chapters
                and set(iu.chapters) <= set(unit.chapters)):
            continue
        # ch7 只写参见映射：不再把上游正文整章切片列为 100% 必读（按 brief 在工作区按需定位目标节）
        if unit.key == "ch7" and iu.kind == "doc":
            continue
        if iu.kind in ("doc", "seam") and iu.chapters:
            iart = artifact.at(gv, doc, iu, head)
            if iart is not None:
                text = artifact.chapter_slice(iu, iart.text)
                out.append((f"{rdir_rel}/inputs/{ik}-{hashlib8(text)}.md",
                            f"上游产物（{ik}）", text))
                continue
        out.append((iu.path, f"上游产物（{ik}）", None))
    for x in unit.extra_reads:
        if exists(x):
            out.append((x, "必读代码/材料", None))
    if unit.kind == "design":
        have = {p for p, _l, _t in out}
        for q in codeset.code_set(gv, doc, unit, head):
            if q not in have and (gv.root / q).is_file():
                out.append((q, "必读代码（本篇代码集）", None))
    return out


def build_read_paths(doc: str, unit: table.Unit, role: table.Role, gv: GitView,
                     rdir: Path, units: dict[str, table.Unit] | None = None
                     ) -> list[tuple[str, str]]:
    """必读集（并写出本章/上游切片）：职责 brief、质量规则、被审内容、上游、追加材料。"""
    rdir_rel = str(rdir.relative_to(gv.root)).replace("\\", "/")
    out: list[tuple[str, str]] = []
    for path, label, text in read_plan(doc, unit, role.brief, gv, gv.head(), rdir_rel,
                                       table.units_for(doc) if units is None else units):
        if text is not None:
            p = gv.root / path
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text, encoding="utf-8")
        out.append((path, label))
    return out


def hashlib8(text: str) -> str:
    import hashlib
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:8]


_FORBIDDEN_WORDS = ("腿（通路/出口/通道）、接缝（衔接）、射程（适用范围）、关在低地址（限制在低地址）")


def _terminology_line(kind: str) -> str:
    """术语约束按产物类型分层：只有面向读者的产物把禁用词当阻断项。

    `prompt/review-rules/style.md:5,17` 只承诺管「面向读者的正式文档与大纲」，
    `doc-style-lint.sh` 也跳过 `meta/`，`config.UNIT_RULES["design"]` 不含 style.md。
    但引擎过去对所有单元都注入「出现即 P1」，于是零读者的 meta 设计文档也在
    用和 P0 同级的权重阻断、拖长收敛（D01 的 5 条禁用词 P1 全部落在 meta/design）。
    这里按单元类型对齐规则文本：

    - doc / seam：正式文档，禁用词 P1（有 doc-style 机械门兜底）
    - outline：大纲，禁用词 P1（style.md 明确含大纲）
    - scope / fact / design：meta 中间产物，只作措辞建议（不判级、不阻断）
    """
    if kind in ("doc", "seam", "outline"):
        return ("术语：中文惯用表达，不直译、不生造。禁用词（出现即 P1）："
                + _FORBIDDEN_WORDS + "。")
    return ("术语：中文惯用表达，不直译、不生造。禁用词（"
            + _FORBIDDEN_WORDS + "）是**面向读者的产物**才用的判据"
            "（style.md 只管正式文档与大纲，机械门也只扫 NN-*.md）；"
            "本草是 meta 中间产物，出现这些词只作措辞建议，不要写成 finding，"
            "也不要把位置写成 OPEN。")


def build(inp: Input) -> str:
    unit, role = inp.unit, inp.role
    lines = [
        f"你是 {inp.doc} 的 {role.name}，审「{unit.key}」（{unit.path}）。工作目录 {inp.root}。",
        f"本轮 {inp.round_id}；派发 {inp.dispatch}。",
        "",
        "必读（用 Read 工具从头读到尾，不要用 offset/limit 只读一段；文件长就分段把它读完）：",
    ]
    for n, (path, label) in enumerate(inp.read_paths, 1):
        lines.append(f"{n}. {path} —— {label}")
    lines += [
        "",
        "阅读回执按覆盖率机械核对：任一必读文件覆盖不足 100%，整份报告不接受。",
        "禁读：不要用 Read/grep/shell 读取 `rewrite-notes/meta/{wf5,wf,review,coordination,db}/`、"
        "`deputy-log.md` 或任何 `/reports/` 下的历史评审报告（你自己的报告除外；要检查报告内容就重新 Write）；"
        "全仓库搜索时把它们排除掉。",
        "不要用 git 管道取提交内容（`git show`、`git log -p`、`git diff <sha>`、`git cat-file`）："
        "引擎把它们一律按「读历史元数据」拒收，整轮白跑。要复核修复，读下面的 finding 一节；"
        "修复的 diff 已随本节给出，不必也不该去提交里取。",
        "**只能用 read / grep / glob / write / edit / bash 这几件工具**：不要起子代理"
        "（task / subagent），也不要用 `execute` / `skill` / `webfetch` 一类工具"
        "（`execute` 会跑任意 JS、`skill` 会加载别的角色说明）；引擎认不出的工具一律"
        "拒收，整轮作废。待办列表（todowrite）可以，但它不影响判定。"
        "要批量查多组符号就用 bash 里的 `grep -n` 串起来，不要换成 execute 跑脚本。",
        "**shell 里不要写仓库或其他角色的文件**：仓库是只读挂载，`> x.rs`、`sed -i`、"
        "`cp`/`mv`/`mkdir` 到仓库或 /tmp 都会写失败；写进别人的报告或 opencode 会话库"
        "（含 `/tmp/opencode`，那是 opencode 的状态区）会被判越界写，整轮拒收。"
        "报告用 Write 工具写到指定路径；复核需要中间结果时，直接在管道里 `awk`/`grep` 现算，"
        "不要落到文件；确实需要临时文件，只能写本轮运行目录（`tmp/workflow-v5/runs/…`）"
        "或 test-audit 的实验目录。",
        "",
        "这一轮是全量轮：下面每个位置都要给一行 verdict，一行都不能少；位置 id 原样照抄。",
        "上面 finding 里写的位置如果不在下面这张清单里（改名或合并过），"
        "verdict 一律用清单里的新位置 id，不要照抄旧的。",
    ]
    for p in inp.positions:
        lines.append(f"- {p}")
    if unit.note:
        lines += ["", f"本单元约束：{unit.note}"]
    if inp.upstream_lines:
        lines += ["", "上游状态（前一单元结论）："] + [f"- {x}" for x in inp.upstream_lines]
    lines += ["", "可引用的上游条目（verdict 行的「依据」与「对照」只能用这些 id）："]
    for k in inp.cite_ids:
        lines.append(f"- {k}")
    if inp.upstream_positions:
        lines += ["  上游单元的位置也可引用（写成 `<单元>:§N.M`）："]
        lines += [f"  - {x}" for x in inp.upstream_positions]
    lines += ["", _terminology_line(unit.kind)]
    if inp.pending:
        lines += ["", "你此前在本单元的 finding（本轮必须逐条处置：已修好写 RESOLVED 并引用修复后的原文；"
                      "仍成立写 OPEN，并说明哪一点不成立）："]
        for f in inp.pending:
            lines.append(f"- {f.id} [{f.level}] {f.location} — {f.claim}")
            if f.fix:
                lines.append(f"  最小修法：{f.fix}")
            if f.level == "P3":
                lines.append("  这是 P3：由主对话的 `P3:` 提交结清，本轮不需要你写 RESOLVED；"
                             "仍然存在也不要重报。")
                continue
            if f.state == "fixed" and f.fix_commit:
                lines.append(f"  主对话已修复（提交 {f.fix_commit[:12]}）。修复的 diff：")
                if f.diff:
                    for dl in f.diff.splitlines():
                        lines.append("    " + dl)
    else:
        lines += ["", "你此前在本单元没有未结 finding。"]
    if inp.scope_lines:
        lines += ["", "本篇的判定范围（`<NN>-code-scope.txt`，随设计冻结的裁决）："
                      "**只判下面列出的符号**。文件里其他符号属于后面的篇目，"
                      "对它们写 finding 会被拒收（判例：D01 的 `misc.rs` 里 `trace`/`update`/`sprof` 各族归 13/05 等篇）。"
                      "必读集与 CE 机械门仍按整文件，不受此范围影响："]
        lines += [f"- {x}" for x in inp.scope_lines]
    if inp.ce_lines:
        lines += ["", "CE 机械层（引擎开轮前已经跑过，结果如下；你**不要再执行** code-excellence "
                      "工具，直接引用这张表：报告 `## Probes` 下的 `CE-01:` 行这样写："
                      "`CE-01: PASS — evidence: 表：<下表对应行>`。若下表是 FAIL，就按 FATAL 报一条 finding）："]
        lines += [f"- {x}" for x in inp.ce_lines]
    if inp.risk_lines:
        lines += ["", "引擎预铺的有限风险清单（test-audit 只逐行裁定，不负责“想起来”；"
                      "覆盖表的「条目」用下面的 R-id）："]
        lines += [f"- {x}" for x in inp.risk_lines]
        lines += ["  每个 R 行都要在 `## Probes` 的覆盖表里出现一次；漏行按报告不完整退回。"
                  "A/B 缺 → P2（A 可 P1）；C 仅当它是某 A/B 的唯一证据才 P2，否则 P3；D → P3。"
                  "不适用必须写理由。"]
    if inp.waived:
        lines += ["", f"作者已豁免你此前在本单元的 {len(inp.waived)} 条 finding"
                  "（不要再重报；它们已结清，不再是问题）。"]
    if inp.notes:
        lines += ["", "主对话给你的补充说明（只是说明，不是证据）：", inp.notes]
    tpl = report.template(
        inp.positions, inp.cite_ids[:2] or ["<上游条目>"],
        inp.positions[0] if inp.positions else "位置",
        [(f.id, f.location) for f in inp.pending if f.state == "fixed" and f.level != "P3"],
        no_ok=[f.location for f in inp.pending if f.level != "P3"])
    fine_extra = []
    if inp.granularity == "fine":
        fine_extra = [
            "- 本轮采用细粒度位置：代码单元每个位置是文件里的一个函数/方法/常量/类型/汇编块"
            "（id 形如 `os/...#符号名`），文档单元每个位置是一个段落/表格行/代码块（id 形如 `§1.1¶2`）。"
            "必须逐个位置给结论，不要泛泛给整节一个结论。",
            "- 连续没有问题的 OK 位置可以合并成一行区间（省 token）："
            "如 `- §1.1¶1..5 OK — <上游条目>`、`- §1.1¶2..¶8 OK — <上游条目>`、"
            "`- os/kernel/src/lib.rs#fn_a..os/kernel/src/lib.rs#fn_c OK — <上游条目>`，"
            "或多个位置逗号分隔 `- §1.1¶1, §1.1¶3 OK — <上游条目>`。只有 OK 允许合并；"
            "OPEN 与 RESOLVED 必须一个位置一行、并写清 finding id / 引文。",
            "- 若只漏了少量位置的 verdict，引擎会发「定点补漏」消息只让你补齐那几行，不会要求你整份重写；"
            "请直接按补漏清单用 Edit 在 `## Verdicts` 下补行——全部位置补齐后报告才会被接受。",
        ]
    lines += [
        "",
        "报告格式（照这个结构写，把每个尖括号换成实际内容；没有发现就在 Findings 下写一行「（无）」）：",
        tpl.rstrip("\n"),
        "",
        "规则：",
        *fine_extra,
        "本轮的输出格式以本提示末尾的模板为准；brief 里的「固定输出头」「缺一即无效」是旧格式，"
        "不适用于本轮。",
        "所有 verdict（OK / OPEN / RESOLVED）都必须写在 `## Verdicts` 下；另开「此前 finding 处置」"
        "之类的小节会被整份拒收。",
        "- Findings 每条以 [P0]…[P3] 开头；P0/P1/P2 必须写「依据: <上游条目>」。",
        "- Verdicts 里 OK 行必须写明你对照了哪些上游条目；OPEN 行对应 Findings 里同一位置的发现。",
        "- OPEN 行必须写「依据: …」或以 `F-` 开头的 finding id；「见 Findings 的 [P2…]」之类不算依据。",
        "- RESOLVED 行的词序固定：`- <位置> RESOLVED — <finding id> — \"<引文>\"`。"
        "位置在最前、RESOLVED 紧跟其后、finding id 第三段；写成 `位置 — id — RESOLVED` 会被拒收。",
        "- 一条 finding 一行、主张一句话；同一位置的同类问题合并成一条。",
        "- 级别判据（P0–P3，唯一判据；brief 里的 HARD 按 P1、SHOULD 按 P2 计）：",
        "  P0 事实/契约错误：与 Minix3 C 行为、已冻结设计契约或源码锚点矛盾，或漏掉契约要求的内容"
        "（P0-fact / P0-code-bug / P0-design-deviation / P0-design-missing / P0-design-wrong /"
        " P0-test-missing 六类）。风格、结构、措辞、偏好不得判 P0。",
        "  P1 本步阻断：不是事实错误，但违反本步 L0/L1 的 MUST（must-items.tsv 中有 check 的条目）、"
        "违反本步契约（scope/大纲/主线承诺未兑现），或命中该角色 brief 的 HARD 判据"
        "（读者读不下去、构件功能违规、中文直译/生造词、参考手册化、三架构未点明"
        "「实现各异、语义同一」等）。",
        "  P2 应修：有明确修法、影响质量或读者体验，但不违反 MUST/契约、不改变事实正确性、"
        "也不构成「读不下去」。P2 与 P1 一样当轮修完（阻断级），优先级低于 P1。",
        "  P3 记录级：措辞、括注、指路、格式这类不改变事实正确性、也不构成「读不下去」的问题；"
        "当轮顺手修。P3 不打断洁净轮计数，但未清 P3 仍不能收敛。",
        "- P0/P1/P2 都是阻断级、必须当轮修完：有阻断级 finding 的位置，除写 finding 外，还要对该位置"
        "写 OPEN。**P3 是记录级，位置照常给 OK**：发现 P3 照常写 [P3]，但不要因为它把位置写成 OPEN。",
        "- 收敛要求连续两轮没有 P0/P1/P2。每一轮都是在当前内容上重新判一遍：某位置确实无误就给 OK"
        "并写依据；找出 P0/P1/P2 照常写 finding、对该位置写 OPEN——不要因为「上一轮已经通过」而"
        "降级或略过。",
        "- RESOLVED 行必须用双引号引用修复后的原文片段（至少 8 个非空白字符），逐字取自该 finding "
        "自己的位置的当前文本，且在该位置内唯一；不能引用别的位置来结掉本位置的 finding。",
        "- RESOLVED 只在这个位置被真实修复提交改过之后才算数：`Refs:` 提交必须改动了该位置的文本，"
        "空提交或改在别处不算。若修复方式是删句/移句，引用该位置里修复后仍然存在的唯一原文即可。",
        "- 无需改动的 finding 写 OPEN，不要写 RESOLVED。已经结清的 finding 不要再写 OPEN；"
        "新问题写一条新 finding。",
        "- P3 finding 由主对话的 `P3:` 提交结清，不需要你写 RESOLVED。",
        "- brief 要求的角色探针/自评行写在 `## Probes` 下：无级别、以「短标签:」开头"
        "（如 `未读懂处:`、`可删句:`、`回读:`、`结构判定:`）的行一律当 note，不产生 finding。"
        "**需要修改的问题必须另写成带 [P0]–[P3] 的 finding 行**。`## Verdicts` 下只能有列表项。",
        "- 读材料要省：必读集按上面的要求读全；其余材料（Rust/C 源码等）先 grep 定位，再用 Read 的"
        "offset/limit 只读需要核实的范围，不要整文件倾倒、不要重复读同一段。核实主张所需的范围要读够。",
        "- 判断只看一手材料：被审对象、上游产物、它们锚点指向的源码。不要照抄示例行。",
        "",
        *([f"test-audit 的变异测试：**引擎已经在 "
           f"{inp.audit_dir or 'tmp/audit-<轮次>'}/os/ 里给你铺好了可写副本**"
           "（已排除 target/target_smp/tmp/.dockercargo/.cargo-shared 这些构建产物，"
           "源码净重 32 MB）。**直接改这份副本，不要再复制**——"
           "`cp -r os` 会把 42 GB 的 `os/target` 一起搬过来，一天能写满磁盘。",
           f"跑 cargo 时用 **`--target-dir {inp.audit_dir or 'tmp/audit-<轮次>'}/target`**，"
           "全轮共用这一份：第一遍编译慢，之后所有变异实验复用同一批产物。"
           "命令行里要能看到那个 tmp/ 路径（绝对路径或相对 `../target` 都行，"
           "引擎按调用时的 cwd 展开后核对；展开结果不在 tmp/ 下就按越界拒收）。",
           f"**TMPDIR 也指到 {inp.audit_dir or 'tmp/audit-<轮次>'}/tmp**"
           "（`TMPDIR=$PWD/../tmp cargo test ...` 正是合法写法）：cargo 与测试运行时"
           "的临时文件默认落 /tmp，不钉死就可能写到别处。",
           "**不要用 heredoc 写脚本**（`python3 - <<EOF`、`bash - <<EOF` 里的正文被引擎"
           "当作可能的写动作，直接拒收）。要跑多行实验就写成 `tmp/.../x.sh` 再用 bash 执行，"
           "或者用单行命令加 `;` 串起来。报告仍只写报告路径。"]
          if inp.role.name == "test-audit" else []),
        f"写报告：用 Write 工具把报告写到 {inp.out_rel}（相对仓库根）。报告只用 Write/Edit 工具修改，"
        "不要用 shell 或 python 脚本改写报告文件。报告的最后一行必须是 `SUBAGENT WORK END`"
        "（前面可以留空行）；没有它引擎会当作还没写完，整份报告不接受。写完后用一两句话结束；"
        "引擎在你的进程退出后才读报告。",
    ]
    return "\n".join(lines) + "\n"


def ce_result_lines(doc: str, unit: table.Unit, gv: GitView) -> list[str]:
    """code 单元的 CE-01/03/04 机械层结果（开轮前跑，直接进任务说明）。

    旧做法要求 design-review 自己去跑被禁写的工具、自己造清单：合同要求一个被禁止的
    动作（P2#7）。现在引擎先跑，把结果表给它引用；报告的 `CE-01:` 探针行引用这张表
    就算 evidence（must.py 认「表」）。跑不出来时给一行说明，评审者按 FAIL 走 finding。
    """
    import subprocess
    from . import codeset
    files = codeset.ce_files(gv, doc, unit)
    out: list[str] = [f"代码集：{len(files)} 个 os/**/*.rs 文件"]
    try:
        manifest_dir = gv.root / config.RUNS_DIR / "codeset"
        manifest_dir.mkdir(parents=True, exist_ok=True)
        head = gv.head()
        manifest = manifest_dir / f"{doc.replace('/', '__')}-{unit.key}-{head[:12]}.json"
        manifest.write_text(__import__("json").dumps(
            {"files": [{"path": str(gv.root / q),
                        "sha": __import__("hashlib").sha256(
                            (gv.root / q).read_bytes()).hexdigest()} for q in files]},
            ensure_ascii=False, indent=1), encoding="utf-8")
        r = subprocess.run(["python3", "tools/code-excellence-check.py", "--freeze",
                            str(manifest), "--only", "CE-01,CE-03,CE-04"],
                           cwd=gv.root, capture_output=True, text=True, timeout=600)
        tail = (r.stdout or "")[-2000:] + (r.stderr or "")[-1000:]
    except (OSError, subprocess.SubprocessError) as exc:
        out.append(f"engine-run: FAIL — {exc}（工具跑不起来，按 FAIL 报 finding）")
        return out
    lines = [x for x in tail.splitlines() if x.strip()][-12:]
    out += lines or [f"engine-run: FAIL — 工具没有输出（rc={r.returncode}）"]
    return out


def scope_result_lines(unit: table.Unit, gv: GitView) -> list[str]:
    """code 单元的判定范围（`<NN>-code-scope.txt`）。没有裁决文件时返回空表。

    文件缺失或首行不是 `# ruled:` 时**不报错**：保持全量行为，其他篇照旧。
    """
    from . import codeset
    syms = codeset.scope_symbols(gv.root, unit.path)
    if not syms:
        return []
    gaps = codeset.missing_symbols(gv.root, syms)
    if gaps:
        # 符号对不上时把问题直接交给评审者：范围裁决本身已失效，别静默放行。
        return [f"范围裁决文件有问题（按全量审）：{g}" for g in gaps[:6]]
    return [f"{rel} — {', '.join(syms_list)}" for rel, syms_list in sorted(syms.items())]


_RISK_PATTERNS = (
    (re.compile(r"\bunsafe\b|# Safety|# Panics"), "A"),
    (re.compile(r"panic!|assert!|assert_eq!|expect\(|unwrap\("), "A"),
    (re.compile(r"Err\(|Err\s*\("), "A"),
    (re.compile(r"const\s+\w*(?:CAP|MAX|MIN|LEN|SIZE|CAPACITY)\w*"), "B"),
    (re.compile(r"offset_of!|WIRE_|KIND_|MAGIC|VERSION"), "B"),
)


def risk_register_lines(doc: str, unit: table.Unit, gv: GitView) -> list[str]:
    """test-audit 的有限风险候选清单（引擎开轮前预铺，评审者只裁定）。

    只列机械可枚举的 A/B 候选：unsafe/panic/Err、容量常量、wire 常量/偏移。
    契约补充由 design-review/code-correctness 在报告里给出；清单不靠评审者“想起来”。
    """
    from . import codeset
    rows: list[str] = []
    seen: set[tuple[str, int]] = set()
    for rel in codeset.ce_files(gv, doc, unit):
        fp = gv.root / rel
        if not fp.is_file():
            continue
        for n, line in enumerate(fp.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            if (rel, n) in seen:
                continue
            for pat, klass in _RISK_PATTERNS:
                if pat.search(line):
                    text = line.strip()
                    if len(text) > 110:
                        text = text[:107] + "..."
                    rows.append(f"R-{len(rows) + 1:03d} [{klass}] {rel}:{n} — {text}")
                    seen.add((rel, n))
                    break
            if len(rows) >= 80:
                break
        if len(rows) >= 80:
            break
    return rows or ["（本单元代码集未发现机械 A/B 候选；仍按有限清单裁定）"]


def diff_of(gv: GitView, commit: str, paths: list[str]) -> str:
    """一个提交在给定路径上的 diff（给提出者看修复了什么）。"""
    out = gv.git("show", "--format=", "--unified=3", commit, "--", *paths,
                 check=False)
    return out.strip()


def upstream_lines(doc: str, unit: table.Unit, gv: GitView, states: dict) -> tuple[list[str], list[str]]:
    """上游状态行与可引用的上游位置。"""
    lines: list[str] = []
    pos: list[str] = []
    units = table.units_for(doc)
    for ik in unit.inputs:
        iu = units.get(ik)
        if iu is None:
            continue
        st = states.get(ik)
        if st is not None and st.status == "done" and st.done_record:
            lines.append(f"{ik}：已完成（{str(st.done_record.get('commit', ''))[:12]}），产物 {iu.path}")
        elif st is not None:
            lines.append(f"{ik}：{st.status}（产物 {iu.path}）")
        art = artifact.at(gv, doc, iu, "HEAD")
        if art is not None:
            pos += [f"{ik}:{p.id}" for p in art.positions][:20]
    return lines, pos


def build_round(*, doc: str, unit: table.Unit, role: table.Role, round_id: str,
                dispatch: str, gv: GitView, rdir: Path, st, units: dict | None = None,
                notes: str = "", out_rel: str = "",
                audit_dir: str = "",
                up_states: dict | None = None,
                ce_lines: list[str] | None = None,
                scope_lines: list[str] | None = None,
                head: str | None = None,
                granularity: str = "") -> tuple[str, list[tuple[str, str]]]:
    """一轮里一个角色的完整任务说明与必读集（不含任务说明自身）。

    位置清单就是被审内容的全部位置：全量轮不存在「只判几个位置」。
    调用方可传入本轮共享的 `up_states`、`ce_lines`、`scope_lines` 避免逐角色重复计算。
    `granularity` 为空时取 `unit.fine_positions`（细粒度为 fine，否则 coarse）。
    """
    from . import status as status_mod
    units = units if units is not None else table.units_for(doc)
    head = head or gv.head()
    gran = granularity or ("fine" if unit.fine_positions else "coarse")
    art = artifact.at(gv, doc, unit, head, gran)
    positions = [p.id for p in (art.positions if art else [])]
    read = build_read_paths(doc, unit, role, gv, rdir, units)
    rel_dir = str(rdir.relative_to(gv.root)).replace("\\", "/")
    prompt_rel = f"{rel_dir}/{role.name}.prompt.md"
    out_rel = out_rel or f"{rel_dir}/reports/{role.name}.md"
    cite_ids = list(dict.fromkeys(positions + list(art.entries if art else {})))
    if up_states is None:
        memo = {unit.key: st} if st is not None else {}
        up_states = {ik: status_mod.unit_state(doc, ik, gv.root, gv, units, memo,
                                               include_code_delta=False)
                     for ik in unit.inputs if ik in units}
    up_lines, up_pos = upstream_lines(doc, unit, gv, up_states)
    pending: list[Pending] = []
    waived: list[tuple[str, str, str]] = []
    for f in st.findings.values():
        if f.closed_by == "waive":
            if f.by == role.name:
                waived.append((f.id, f.level, f.claim))
            continue
        if f.by != role.name or f.state not in ("open", "fixed"):
            continue
        diff = diff_of(gv, f.fix_commit, [unit.path]) if f.fix_commit else ""
        pending.append(Pending(f.id, f.level, f.location, f.claim, f.fix, f.state,
                               f.fix_commit, diff))
    pending.sort(key=lambda x: (x.state != "open", x.id))
    if ce_lines is None:
        ce_lines = ce_result_lines(doc, unit, gv) if unit.kind == "design" else []
    if scope_lines is None:
        scope_lines = scope_result_lines(unit, gv) if unit.kind == "design" else []
    risk_lines = (risk_register_lines(doc, unit, gv)
                  if unit.kind == "design" and role.name == "test-audit" else [])
    inp = Input(doc=doc, unit=unit, role=role, round_id=round_id, dispatch=dispatch,
                head=head, prompt_rel=prompt_rel, out_rel=out_rel,
                read_paths=read, positions=positions, cite_ids=cite_ids,
                upstream_lines=up_lines, upstream_positions=up_pos,
                pending=pending, waived=waived, ce_lines=ce_lines,
                scope_lines=scope_lines, risk_lines=risk_lines, notes=notes,
                granularity=gran, audit_dir=audit_dir, root=gv.root)
    return build(inp), read
