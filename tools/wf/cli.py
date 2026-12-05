"""cli — 新闭环的命令行入口。

    python3 -m tools.wf plan     --doc D --unit U --cause 首次|重判|作者指令
    python3 -m tools.wf result   --round RID --role ROLE --report PATH --session SID
    python3 -m tools.wf preflight    --round RID --role ROLE      # 评审者结束前自检（只读）
    python3 -m tools.wf dispatch-check --round RID                # 派发后立刻核对（只读）
    python3 -m tools.wf handover     --doc D                      # 新主会话的冷启动简报
    python3 -m tools.wf decide   --round RID --decisions FILE.json
    python3 -m tools.wf gates    --doc D --unit U
    python3 -m tools.wf verify   --doc D [--unit U]
    python3 -m tools.wf progress --doc D
    python3 -m tools.wf author   --act read|reclassify|resolve --mid M [--digest S] ...
    python3 -m tools.wf --self-test

账本默认写在 rewrite-notes/meta/wf/ledger-exp-20261201/events.jsonl（只追加、随修复提交入库；
试点账本 ledger-pilot-20261201/ 与预交接 r01 ledger-r01-prehandover-20261201/ 已归档）；
运行目录默认 tmp/workflow-wf/runs/（会话产物，不入库）。
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import engine as E
from .engine import CAUSES, canonical_cause

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_LEDGER = ROOT / "rewrite-notes" / "meta" / "wf" / "ledger-exp-20261201"
DEFAULT_RUNS = ROOT / "tmp" / "workflow-wf" / "runs"


def _engine(args) -> E.Engine:
    return E.Engine(Path(args.ledger), Path(args.runs), root=ROOT)


def _ledger_line(eng: E.Engine) -> str:
    if eng.draft:
        return "⚠ 草稿账本：模型档位不限，这里的「收敛」不是完成证据；终审只认正式账本"
    a = eng.ledger_anchor()
    return "" if a["anchored"] else f"⚠ 账本未入库：{a['detail']}——只追加核验未生效；提交账本后才会生效"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="wf", description="一个闭环 × 一张表")
    ap.add_argument("--ledger", default=str(DEFAULT_LEDGER))
    ap.add_argument("--runs", default=str(DEFAULT_RUNS))
    ap.add_argument("--self-test", action="store_true")
    sub = ap.add_subparsers(dest="cmd")

    p = sub.add_parser("plan", help="开一轮")
    p.add_argument("--doc", required=True)
    p.add_argument("--unit", required=True)
    # 三种起因；旧名（重派/依据集变化/规则变化/裁决/确认/清扫）仍接受，归入新名
    p.add_argument("--cause", required=True)
    p.add_argument("--notes", default="")

    p = sub.add_parser("result", help="登记一份评审报告")
    p.add_argument("--round", required=True)
    p.add_argument("--role", required=True)
    p.add_argument("--report", required=True)
    p.add_argument("--session", default="",
                   help="子会话 id；留空则按「首条消息与本轮引子逐字一致」自动查找")

    p = sub.add_parser("decide", help="登记修复决策")
    p.add_argument("--round", required=True)
    p.add_argument("--decisions", required=True, help="JSON 文件：数组，每项含 finding_id 与 disposition")

    p = sub.add_parser("gates", help="在 HEAD 上跑本单元的机械门")
    p.add_argument("--doc", required=True)
    p.add_argument("--unit", required=True)

    p = sub.add_parser("verify", help="从 git + harness + 账本重算收敛状态")
    p.add_argument("--doc", required=True)
    p.add_argument("--unit", default="")
    p.add_argument("--brief", action="store_true",
                   help="只输出下一步用得上的摘要（几 KB）；默认输出完整状态 JSON（可达 180KB）")

    p = sub.add_parser("progress", help="派生视图（向作者汇报只用它的输出）")
    p.add_argument("--doc", required=True)

    p = sub.add_parser("author", help="作者权力：read / reclassify / resolve / defer")
    p.add_argument("--act", required=True,
                   choices=["read", "reclassify", "resolve", "defer"])
    p.add_argument("--mid", required=True, help="作者消息 id（session:<消息 id> 里的消息 id）")
    p.add_argument("--digest", default="")
    p.add_argument("--doc", required=True)
    p.add_argument("--result", default="")
    p.add_argument("--note", default="")
    p.add_argument("--finding", default="")
    p.add_argument("--level", default="")
    p.add_argument("--reason", default="")
    p.add_argument("--defer-until", default="")
    p.add_argument("--defer-consequence", default="")

    p = sub.add_parser("recover", help="回收本轮 nonce 下未登记的子会话报告")
    p.add_argument("--round", required=True)

    p = sub.add_parser("preflight", help="评审者自检：按登记时的同一套规则核对（只读，不写账本）")
    p.add_argument("--round", required=True)
    p.add_argument("--role", required=True)
    p.add_argument("--report", default="")

    p = sub.add_parser("dispatch-check", help="派发后立刻核对首条消息/档位/读回执（只读）")
    p.add_argument("--round", required=True)

    p = sub.add_parser("handover", help="给新主会话的冷启动简报（只读）")
    p.add_argument("--doc", required=True)

    p = sub.add_parser("audit", help="空转与产品体量统计（只读）")
    p.add_argument("--doc", required=True)

    p = sub.add_parser("draft-init", help="把 --ledger 指向的（新）账本目录标记为草稿账本")
    p.add_argument("--note", required=True, help="为什么用草稿账本（例如：免费模型预跑 D01）")
    p = sub.add_parser("next", help="按依赖顺序给出下一个动作（无人值守编排）")
    p.add_argument("--doc", required=True)
    p.add_argument("--json", action="store_true")

    args = ap.parse_args(argv)
    if args.self_test:
        from .selftest import main as selftest
        return selftest()
    if not args.cmd:
        ap.print_help()
        return 2
    try:
        if args.cmd == "plan":
            if canonical_cause(args.cause) not in CAUSES:
                raise E.EngineError(f"未知的起因 {args.cause}：只能是 " + " / ".join(CAUSES)
                                    + "（旧名 重派/依据集变化/规则变化/裁决/确认/清扫 都归入 重判）")
            r = _engine(args).plan(args.doc, args.unit, args.cause, args.notes)
            print(f"ROUND {r['round_id']}  {args.doc} / {args.unit}  cause={args.cause}")
            print(f"  head={r['plan']['head'][:12]}  规则指纹={r['plan']['rules']}")
            for role, pr in r["plan"]["prompts"].items():
                need = r["need"][role]
                print(f"  {role}: 待判 {len(need)} 个位置 → 任务说明 {pr['path']}，报告写到 {pr['out']}")
                print(f"    位置: {' '.join(need) if need else '（无；本轮已全覆盖）'}")
            print("  派发：首条消息逐字用 `next --json` 给出的 bootstrap（不要读任务说明文件）")
            return 0
        if args.cmd == "result":
            res = _engine(args).result(args.round, args.role, args.report, args.session)
            print(f"DISPATCH {args.role}: {'VOID' if res['void'] else 'registered'}  seq={res['seq']}")
            for reason in res["reasons"]:
                print(f"  [void] {reason}")
            for f in res["findings"]:
                print(f"  finding {f['id']} [{f['level']}] {f['location']} — {f['claim'][:50]}"
                      + ("（跨单元）" if f.get("cross_unit") else ""))
            for v in res["verdicts"]:
                print(f"  verdict {v['location']} {v['verdict']}"
                      + (f" → {v['finding_id']}" if v["finding_id"] else ""))
            for u in res["unparsed"]:
                print(f"  [需修正] {u}")
            for x in res.get("invalid_lines", []):
                print(f"  [行级无效·不计覆盖] {x}")
            for fid in res.get("skipped") or []:
                print(f"  [漏判·这条仍未决] {fid}：评审者没有给出它的有效处置行（没写，或写了被判无效）；"
                      "next 会点名补判（连续两轮就刹停）")
            if not res["void"] and res.get("invalid_lines"):
                print(f"  （{len(res['invalid_lines'])} 行无效：这些位置保持未覆盖，"
                      "下一轮只需重判它们；其余行已登记）")
            return 0 if not res["void"] else 3
        if args.cmd == "decide":
            decisions = json.loads(Path(args.decisions).read_text(encoding="utf-8"))
            d = _engine(args).decide(args.round, decisions)
            print(f"DECIDE seq={d['seq']}  {d['decisions']} 条去向已登记")
            for x in d["cross_unit"]:
                print(f"  （跨单元，由 {x['location'].split('#')[0]} 单元的修复决策处置）{x['id']}")
            for x in d.get("failed_points") or []:
                print(f"  ⚠ 这条反驳的命令没有跑通：{x}。评审者下一轮看得到这个 rc，多半不认；"
                      "换成能通过（rc=0）的命令重新登记，或改用 FIX / ESCALATE")
            return 0
        if args.cmd == "gates":
            g = _engine(args).gates(args.doc, args.unit)
            for name, rc in g["results"].items():
                print(f"GATE {name}: {'PASS' if rc == 0 else f'FAIL rc={rc}'}")
            return 0 if g["ok"] else 4
        if args.cmd == "verify":
            eng = _engine(args)
            if args.doc not in eng.docs:
                raise E.EngineError(f"未登记的篇：{args.doc}")
            if args.unit and args.brief:
                st = eng.brief(args.doc, args.unit)
                print(json.dumps(st, ensure_ascii=False, indent=1, default=str))
                return 0 if st["converged"] else 1
            if args.unit:
                st = eng.verify(args.doc, args.unit)
                print(json.dumps(st, ensure_ascii=False, indent=1, default=str))
                return 0 if st["converged"] else 1
            bad = []
            for key in eng.docs.get(args.doc, ()):
                st = eng.verify(args.doc, key)
                print(f"{key}: {'converged' if st['converged'] else 'NOT converged'}")
                if not st["converged"]:
                    bad.append(key)
                    print(f"  未覆盖: { {r: p for r, p in st['uncovered'].items() if p} }")
                    print(f"  未决阻断: {[f['id'] for f in st['open_blocking']]}")
                    print(f"  门未过: {st['gates_missing']}  上游: {st['upstream']}  "
                          f"工作区干净: {st['clean']}")
            return 0 if not bad else 1
        if args.cmd == "progress":
            eng = _engine(args)
            if args.doc not in eng.docs:
                raise E.EngineError(f"未登记的篇：{args.doc}")
            pr = eng.progress(args.doc)
            print(f"{pr['doc']}  轮次 {pr['rounds']}")
            led = _ledger_line(eng)
            if led:
                print(led)
            print(f"{'unit':16s} {'state':22s} {'轮':>3s} {'派发':>4s} {'作废':>4s} "
                  f"{'提交':>4s} {'+行':>5s} {'-行':>5s} {'阻断':>4s} {'backlog':>7s} "
                  f"{'未覆盖':>6s} {'升级':>4s} {'撤回':>4s}")
            for key, u in pr["units"].items():
                print(f"{key:16s} {u['state']:22s} {u['rounds']:3d} {u['dispatches']:4d} "
                      f"{u['void']:4d} {u['commits']:4d} {u['add']:5d} {u['del']:5d} "
                      f"{u['open_blocking']:4d} {u['backlog']:7d} {u['uncovered']:6d} "
                      f"{u['escalated']:4d} {u['retracted']:4d}"
                      + (f"  门未过:{u['gates_missing']}" if u["gates_missing"] else ""))
            return 0
        if args.cmd == "author":
            a = _engine(args).author(args.act, args.mid, digest=args.digest, doc=args.doc,
                                     result=args.result, note=args.note,
                                     finding_id=args.finding, level=args.level,
                                     reason=args.reason,
                                     defer_until=args.defer_until,
                                     defer_consequence=args.defer_consequence)
            print(f"AUTHOR {args.act}: {json.dumps(a, ensure_ascii=False)}")
            return 0
        if args.cmd == "audit":
            a = _engine(args).audit(args.doc)
            print(json.dumps(a, ensure_ascii=False, indent=1))
            return 0
        if args.cmd == "draft-init":
            mark = Path(args.ledger) / E.DRAFT_MARK
            events = Path(args.ledger) / "events.jsonl"
            if mark.exists():
                raise E.EngineError(f"{mark} 已存在：{mark.read_text(encoding='utf-8').strip()}")
            if events.exists() and events.stat().st_size:
                raise E.EngineError(f"{events} 已有事件：有历史的账本不能改标为草稿；请换一个新目录")
            Path(args.ledger).mkdir(parents=True, exist_ok=True)
            import datetime as _dt
            mark.write_text(f"草稿账本（不计完成证据） {_dt.datetime.now().isoformat(timespec='seconds')}\n"
                            f"{args.note}\n", encoding="utf-8")
            print(f"已标记草稿账本：{args.ledger}（之后所有命令都带 --ledger {args.ledger}）")
            return 0
        if args.cmd == "next":
            nxt = _engine(args).next_action(args.doc)
            print(json.dumps(nxt, ensure_ascii=False, indent=1) if args.json
                  else json.dumps(nxt, ensure_ascii=False))
            return 0
        if args.cmd == "preflight":
            pf = _engine(args).preflight(args.round, args.role, args.report)
            print(f"PREFLIGHT {args.round} / {args.role}: {'可以结束' if pf['ok'] else '还有问题'}")
            for x in pf["problems"]:
                print(f"  - {x}")
            print("  检查项: " + json.dumps(pf["checks"], ensure_ascii=False, default=str))
            return 0 if pf["ok"] else 1
        if args.cmd == "dispatch-check":
            dc = _engine(args).dispatch_check(args.round)
            for it in dc["roles"]:
                flag = "OK" if it["found"] and not it["problems"] else "注意"
                print(f"  {it['role']:20s} {flag}" + (f"  session={it['session']}" if it.get("session")
                                                   else "  未发现首条消息逐字一致的子会话"))
                for x in it["problems"]:
                    print(f"      - {x}")
                if it.get("read_coverage"):
                    print(f"      必读进度: " + " ".join(f"{k}={v}" for k, v in it["read_coverage"].items()))
            for u in dc["unmatched_sessions"]:
                print(f"  [首条消息不符] session={u['session']} 开头: {u['first_80']!r}")
            return 0
        if args.cmd == "handover":
            print(_engine(args).handover(args.doc), end="")
            return 0
        if args.cmd == "recover":
            out = _engine(args).recover(args.round)
            for r in out:
                print(f"RECOVER {r.get('role')}: {'VOID' if r.get('void') else 'registered'} "
                      f"seq={r.get('seq')}")
            print(f"共回收 {len(out)} 份")
            return 0
        ap.print_help()
        return 2
    except (E.EngineError, KeyError) as exc:
        print(f"⛔ {exc}", file=sys.stderr)
        return 2
