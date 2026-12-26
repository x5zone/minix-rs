"""shellparse — 结构化读 shell 命令；判断留给调用方。

写边界的旧做法是三组正则去认「哪一段像写文件」，补一个写法就漏一个、误一个
（`sed --in-place`、`tar -xf`、`patch`、`git apply`、`ruby -pi`、`node -e` 全漏；
`grep "rm"`、`echo "x > y"` 全误杀）。这里改成词法解析：

  · 按**引号外**的 `;` `&&` `||` `|` `&` 与换行切成简单命令；
  · 每条命令取命令位（去掉 `VAR=val` 前缀与 `sudo`/`env`/`xargs` 一类前缀）；
  · 重定向只认引号外的 `>`/`>>`；引号里的 `>` 是普通字符；
  · 命令替换 `$(…)` 与反引号里的内容递归解析，作为子命令返回。

输出是纯数据（`Command` 列表）。「拒还是放」由调用方按角色能力决定：
**认不出的一律拒**，不再维护一张「看起来像写」的词表。
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

# 命令位前缀：剥掉它们之后，真正的程序在下一个词。
_PREFIX_PROGRAMS = {
    "sudo", "doas", "env", "command", "builtin", "nohup", "time", "nice", "ionice",
    "timeout", "stdbuf", "unbuffer", "chronic", "setsid", "watch", "xargs",
}


def _braced_expansion(text: str, i: int) -> tuple[str, int]:
    """读 `${VAR#pat}` / `${VAR:-x}` 这类展开的整体，返回 (原文, 结束下标)。

    花括号是语法而不是命令分隔符：`${v#DtbMemMapError::}` 旧实现在 `{`、`}` 上
    切开命令，把 `v#DtbMemMapError::` 当程序名判成「不在只读白名单里」，整轮拒收。
    """
    n = len(text)
    j, depth = i + 2, 1
    quote = ""
    while j < n and depth:
        c = text[j]
        if quote:
            if c == "\\" and quote != "'" and j + 1 < n:
                j += 2
                continue
            if c == quote:
                quote = ""
        elif c in "'\"":
            quote = c
        elif c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                j += 1
                break
        elif c == "(":
            p = 1
            j += 1
            while j < n and p:
                if text[j] == "(":
                    p += 1
                elif text[j] == ")":
                    p -= 1
                j += 1
            continue
        j += 1
    return text[i:j], j


def _bare_brace_word(text: str, i: int) -> tuple[str, int]:
    """读裸 brace expansion `{a,b}.rs` 的整体；组语法 `{ cmd; }` 不算。

    花括号里只要有空白或命令分隔符，就是 shell 组；没有则是同一词的展开。
    返回 (原文, 结束下标)；不是 brace expansion 时返回 ("", i)。
    """
    n = len(text)
    j, depth = i + 1, 1
    while j < n and depth:
        c = text[j]
        if c in " \t\r\n;|&":
            return "", i
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
        j += 1
    return (text[i:j], j) if depth == 0 else ("", i)


def _is_assignment(tok: str) -> bool:
    import re
    return bool(re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", tok))


def _scan_paren(text: str, i: int, depth: int = 1) -> int:
    """从 '(' 之后扫描到匹配的 ')'（含），跳过引号与反斜杠里的括号。"""
    n = len(text)
    j = i
    q = ""
    while j < n and depth:
        c = text[j]
        if q:
            if c == "\\" and q != "'" and j + 1 < n:
                j += 2
                continue
            if c == q:
                q = ""
        elif c in "'\"":
            q = c
        elif c == "\\" and j + 1 < n:
            j += 2
            continue
        elif c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
        j += 1
    return j


@dataclass
class Command:
    """一条简单命令。argv[0] 是程序名（basename），argv[1:] 是它自己的参数。"""

    argv: list[str] = field(default_factory=list)
    redirects: list[str] = field(default_factory=list)   # 引号外的写重定向目标
    reads: list[str] = field(default_factory=list)       # 引号外的读重定向源（`< f`）
    dynamic: bool = False                                # 出现 `$VAR` / `$(…)` / 反引号
    heredoc: bool = False                                # 命令后带 heredoc 正文
    raw: str = ""
    shell_function: bool = False                         # 本段脚本内定义的 shell 函数调用

    @property
    def program(self) -> str:
        if not self.argv:
            return ""
        return self.argv[0].rsplit("/", 1)[-1]

    def flags(self) -> list[str]:
        return [a for a in self.argv[1:] if a.startswith("-") and a != "-"]

    def operands(self) -> list[str]:
        """非选项参数（`--` 之后的全部参数也算操作数）。"""
        out: list[str] = []
        seen_dd = False
        for a in self.argv[1:]:
            if a == "--":
                seen_dd = True
                continue
            if not seen_dd and a.startswith("-") and a != "-":
                continue
            out.append(a)
        return out


@dataclass
class Parsed:
    commands: list[Command] = field(default_factory=list)
    redirects: list[str] = field(default_factory=list)   # 顶层重定向（命令位为空时也收）
    dynamic: bool = False
    heredocs: list[str] = field(default_factory=list)    # heredoc 正文（stdin）
    ok: bool = True            # False = 引号不闭合之类，按「认不出」处理
    reason: str = ""


def _split(out: list[Command], text: str, depth: int = 0,
           funcs: set[str] | None = None) -> None:
    """把 text 切成简单命令，就地追加。"""
    if funcs is None:
        funcs = set()
    if depth > 8:
        out.append(Command(argv=[], dynamic=True, raw=text))
        return
    n = len(text)
    i = 0
    seg_start = 0
    quote = ""
    cmd = Command()
    words: list[str] = []
    cur: list[str] = []
    cur_open = False
    case_patterns = False

    def flush_word(i: int) -> None:
        nonlocal cur, cur_open
        if cur_open or cur:
            words.append("".join(cur))
            cur, cur_open = [], False

    def flush_cmd(i: int) -> None:
        nonlocal cmd, words, case_patterns
        flush_word(i)
        if words:
            _apply(cmd, words)
            if cmd.argv and cmd.argv[0] in funcs:
                cmd.shell_function = True
            ci = next((k for k, w in enumerate(words) if w == "case"), -1)
            if ci >= 0 and all(w in SHELL_KEYWORDS for w in words[:ci]):
                # `case` may follow control keywords (`do case … in`) in the same segment.
                case_patterns = True
            elif not case_patterns:
                out.append(cmd)
        elif not case_patterns and (cmd.redirects or cmd.reads):
            out.append(cmd)
        cmd, words = Command(), []

    while i < n:
        ch = text[i]
        if quote:
            if ch == "\\" and quote != "'" and i + 1 < n:
                cur.append(text[i:i + 2]); i += 2; continue
            if ch == quote:
                quote = ""
                cur_open = True
            else:
                cur.append(ch)
            i += 1
            continue
        if ch in "'\"":
            quote = ch
            cur_open = True
            i += 1
            continue
        if ch == "#" and not cur_open and not cur:
            # 注释：`#` 在词首（行首/空白或分隔符之后）才开启注释，一直到行尾。
            # `$#` 与 `${#v}` 不是注释（前面已有 `$` 分支吃掉）；词内的 `#` 也不是。
            j = text.find("\n", i)
            i = n if j < 0 else j
            continue
        if ch == "`":
            j = text.find("`", i + 1)
            if j < 0:
                cmd.dynamic = True
                i += 1
                continue
            inner = text[i + 1:j]
            cmd.dynamic = True
            inner_out: list[Command] = []
            _split(inner_out, inner, depth + 1, funcs)
            out.extend(inner_out)
            i = j + 1
            continue
        if text[i:i + 3] == "$((":
            # 算术展开 $(( ... )) 里的 & | ; 是运算符，不是命令分隔符；
            # 整段收成一个动态词（`printf ... $(( (x >> 30) & 0x1FF ))` 实测误杀）。
            j = i + 3
            depth_p = 2
            q = ""
            while j < n and depth_p:
                c = text[j]
                if q:
                    if c == "\\" and q != "'" and j + 1 < n:
                        j += 2
                        continue
                    if c == q:
                        q = ""
                elif c in "'\"":
                    q = c
                elif c == "(":
                    depth_p += 1
                elif c == ")":
                    depth_p -= 1
                j += 1
            cur.append(text[i:j])
            cur_open = True
            cmd.dynamic = True
            i = j
            continue
        if ch == "$" and i + 1 < n and text[i + 1] == "(":
            j = _scan_paren(text, i + 2, 1)
            inner = text[i + 2:max(i + 2, j - 1)]
            cmd.dynamic = True
            inner_out = []
            _split(inner_out, inner, depth + 1, funcs)
            out.extend(inner_out)
            i = j
            continue
        if ch == "$" and i + 1 < n and text[i + 1] == "{":
            word, i = _braced_expansion(text, i)
            cur.append(word)
            cur_open = True
            cmd.dynamic = True
            continue
        if ch == "$" and i + 1 < n and (text[i + 1].isalpha() or text[i + 1] in "_{"):
            cmd.dynamic = True
            cur.append(ch)
            cur_open = True
            i += 1
            continue
        if ch == "\\" and i + 1 < n:
            nxt = text[i + 1]
            if nxt == "\n":                      # 续行
                i += 2
                continue
            cur.append(nxt)
            cur_open = True
            i += 2
            continue
        if ch in " \t\r":
            flush_word(i)
            i += 1
            continue
        if ch in "<>" and i + 1 < n and text[i + 1] == "(":
            # 进程替换 `<(cmd)` / `>(cmd)`：括号内是子命令，外壳把整段当一个词参数。
            # 不吞掉会让 `diff <(cat a) b` 的 `b` 被切成程序名（seam r01 实测：
            # `02-higher-half-kernel.md 不在只读白名单里`）。
            j = i + 2
            depth_p = 1
            q = ""
            while j < n and depth_p:
                c = text[j]
                if q:
                    if c == "\\" and q != "'" and j + 1 < n:
                        j += 2
                        continue
                    if c == q:
                        q = ""
                elif c in "'\"":
                    q = c
                elif c == "(":
                    depth_p += 1
                elif c == ")":
                    depth_p -= 1
                j += 1
            inner = text[i + 2:max(i + 2, j - 1)]
            cmd.dynamic = True
            inner_out: list[Command] = []
            _split(inner_out, inner, depth + 1, funcs)
            out.extend(inner_out)
            cur.append(text[i:j])
            cur_open = True
            i = j
            continue
        if ch == "&" and i + 1 < n and text[i + 1] == ">":
            # &> / &>> 是写重定向
            j = i + 2
            while j < n and text[j] in ">":
                j += 1
            while j < n and text[j] in " \t":
                j += 1
            tgt, i = _read_word(text, j)
            if tgt:
                cmd.redirects.append(tgt)
            continue
        if ch == ">" or (ch.isdigit() and i + 1 < n and text[i + 1] == ">"):
            j = i + 1 if ch == ">" else i + 2
            while j < n and text[j] == ">":
                j += 1
            while j < n and text[j] in " \t":
                j += 1
            tgt, i = _read_word(text, j)
            if tgt:
                cmd.redirects.append(tgt)
            else:
                cmd.dynamic = True
            continue
        if ch == "<" and i + 1 < n and text[i + 1] == "<":
            # heredoc：`<<WORD` 之后同行的剩余部分是分隔符，正文是**下一条命令的 stdin**，
            # 不是命令本身。不切开就会把脚本正文当成程序名（实测把只读 python 脚本
            # 判成「print 不在只读白名单里」）。此处只把 `<<` 与分隔符吞掉，
            # 正文由 parse() 在切分之后剥离。
            j = i + 2
            if j < n and text[j] == "-":
                j += 1
            while j < n and text[j] in " \t":
                j += 1
            while j < n and (text[j].isalnum() or text[j] in "_'"):
                j += 1
            cmd.heredoc = True
            i = j
            continue
        if ch == "<":
            j = i + 1
            while j < n and text[j] in "<>&":
                j += 1
            # `2>&1` 的 `&1` 是 fd 复制，不是文件
            if j < n and text[j] == "&" and j + 1 < n and text[j + 1].isdigit():
                flush_word(i)
                i = j + 2
                continue
            while j < n and text[j] in " \t":
                j += 1
            tgt, i = _read_word(text, j)
            if tgt:
                cmd.reads.append(tgt)
            continue
        if ch == "&" and i + 1 < n and text[i + 1].isdigit():
            # 紧跟数字的 `&` 是上一个重定向的 fd（`>&2`），不是后台分隔符
            i += 2
            continue
        if ch == "+" and not cur_open and not cur:
            # `find -exec … {} +` 的终止符：归到前一条命令，不切开
            flush_word(i)
            if words:
                words.append("+")
            i += 1
            continue
        if ch == "(" and not case_patterns:
            # 函数定义 `name() { ... }`：函数名不是被执行的程序。
            name = "".join(cur).strip()
            if not words and name and re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", name):
                j = i + 1
                while j < n and text[j] in " \t":
                    j += 1
                if j < n and text[j] == ")":
                    funcs.add(name)
                    cur, cur_open = [], False
                    i = j + 1
                    continue
        if ch == ")" and case_patterns:
            # `case … in pat1|pat2)` 的模式词不是命令；`)` 结束模式列表。
            flush_cmd(i)
            case_patterns = False
            i += 1
            continue
        if ch == "{":
            word, j = _bare_brace_word(text, i)
            if word:
                cur.append(word)
                cur_open = True
                cmd.dynamic = True
                i = j
                continue
        if ch in ";|&\n(){}":
            flush_cmd(i)
            i += 1
            continue
        cur.append(ch)
        cur_open = True
        i += 1
    if quote:
        out.append(Command(dynamic=True, raw=text))
        return
    flush_cmd(n)


def _norm_path(t: str) -> str:
    """词法归一：去引号、合并斜杠、消解 `.`/`..`。不做符号链接解析（沙箱负责那层）。"""
    parts: list[str] = []
    for seg in t.replace("\\", "/").split("/"):
        if seg == "..":
            if parts:
                parts.pop()
        elif seg not in ("", "."):
            parts.append(seg)
    return "/".join(parts)


def resolve_target(target: str, root: str) -> str:
    """把写目标归一成绝对路径（相对路径按 root 拼）。纯词法，不解析符号链接。"""
    t = target.strip().strip("'\"")
    if not t:
        return str(root)
    if t.startswith("~"):
        import os
        t = os.path.expanduser(t)
    import os
    if os.path.isabs(t):
        return os.path.normpath(t)
    return os.path.normpath(os.path.join(str(root), t))


def _read_word(text: str, j: int) -> tuple[str, int]:
    """从 j 起读一个词（受引号限制），返回 (词, 新下标)。"""
    n = len(text)
    while j < n and text[j] in " \t":
        j += 1
    quote = ""
    buf: list[str] = []
    while j < n:
        c = text[j]
        if quote:
            if c == "\\" and quote != "'" and j + 1 < n:
                buf.append(text[j:j + 2]); j += 2; continue
            if c == quote:
                quote = ""
            else:
                buf.append(c)
            j += 1
            continue
        if c in "'\"":
            quote = c
            j += 1
            continue
        if c == "{":
            word, jj = _bare_brace_word(text, j)
            if word:
                buf.append(word)
                j = jj
                continue
        if c in " \t;|&\n(){}<>":
            break
        if c == "\\" and j + 1 < n:
            buf.append(text[j + 1]); j += 2; continue
        if c == "$" and j + 1 < n and text[j + 1] == "{":
            word, j = _braced_expansion(text, j)
            buf.append(word)
            continue
        buf.append(c)
        j += 1
    return "".join(buf), j


def _apply(cmd: Command, words: list[str]) -> None:
    """把一条命令的词表归成 argv：剥掉赋值前缀与 sudo/env 一类前缀。"""
    ws = list(words)
    while ws and _is_assignment(ws[0]):
        ws = ws[1:]
    while ws:
        prog = ws[0].rsplit("/", 1)[-1]
        if prog not in _PREFIX_PROGRAMS:
            break
        ws = ws[1:]
        if prog == "xargs":
            # xargs 自己的选项：`-0`（无参数）、`-n 1` / `-I{}`（带参数）
            while ws and ws[0].startswith("-"):
                opt = ws.pop(0)
                if opt in ("-n", "-I", "-P", "-L", "-s", "-a", "-E", "-d") and ws:
                    ws.pop(0)
        # timeout 的第一个非选项参数是时长；xargs 后面直接是命令
        if prog == "timeout":
            while ws and ws[0].startswith("-"):
                ws = ws[1:]
            if ws:
                ws = ws[1:]
        elif prog in ("nice", "ionice"):
            while ws and ws[0].startswith("-"):
                ws = ws[1:]
        elif prog == "env":
            while ws and ws[0].startswith("-"):
                ws = ws[1:]
            while ws and _is_assignment(ws[0]):
                ws = ws[1:]
        elif prog in ("command", "builtin"):
            # `command -v foo` / `builtin -V foo` 只查位置，不执行 foo。
            if ws and ws[0] in ("-v", "-V"):
                ws = []
                break
            while ws and ws[0].startswith("-"):
                ws = ws[1:]
        elif prog == "timeout":
            pass
        elif prog not in ("command", "builtin", "nohup", "time", "stdbuf",
                          "unbuffer", "chronic", "setsid", "watch"):
            pass
    cmd.argv = ws


_HEREDOC = re.compile(r"<<-?\s*(['\"]?)([A-Za-z_][A-Za-z0-9_]*)\1")


def strip_heredocs(text: str) -> tuple[str, list[str]]:
    """把 heredoc 正文摘出来，返回 (其余命令文本, 正文列表)。

    正文是 stdin 内容，不参与命令位判定；但要留给调用方做「内联代码里有没有写 API」
    的判定（`python3 - <<EOF` 的写动作在正文里）。"""
    bodies: list[str] = []
    lines = text.split("\n")
    out: list[str] = []
    i = 0
    while i < len(lines):
        line = lines[i]
        m = _HEREDOC.search(line)
        if not m:
            out.append(line)
            i += 1
            continue
        tag = m.group(2)
        # 保留 `<<` 之后同行剩下的部分（`cat <<EOF > out` 的重定向在分隔符后面）
        out.append((line[:m.start()] + line[m.end():]).rstrip())
        i += 1
        body: list[str] = []
        while i < len(lines) and lines[i].strip() != tag:
            body.append(lines[i])
            i += 1
        i += 1                      # 跳过结束标记
        bodies.append("\n".join(body))
    return "\n".join(out), bodies


def parse(text: str) -> Parsed:
    """解析一段 shell（可以是 `bash -c` 的整段）。不抛异常。"""
    out: list[Command] = []
    stripped, bodies = strip_heredocs(text or "")
    try:
        _split(out, stripped)
    except Exception as exc:                     # 解析器自己的问题按「认不出」处理
        return Parsed(commands=[], ok=False, reason=str(exc)[:120])
    top = [c for c in out if c.redirects]
    redirects = [r for c in top for r in c.redirects]
    dynamic = any(c.dynamic for c in out)
    return Parsed(commands=[c for c in out if c.argv or c.redirects or c.reads],
                  redirects=redirects, dynamic=dynamic, heredocs=bodies)


# ---------------------------------------------------------------------------
# 只读白名单：认不出的一律按「可能写」处理
# ---------------------------------------------------------------------------
# shell 的结构关键字：它们是语法的一部分，不是被执行的程序。
# 把它们当命令会让 `for f in …; do …; done` 被逐词判成「for 不在白名单里」。
SHELL_KEYWORDS = {"for", "do", "done", "while", "until", "if", "then", "else",
                  "elif", "fi", "case", "esac", "in", "!", "{", "}", "[[", "]]",
                  "continue", "break", "return", "select", "function", "coproc",
                  # 只设 shell 变量的内建：不碰文件，逐词判会误杀只读复核
                  # （ch7 实测：`declare -A` / `local x` 被判「不在只读白名单里」）。
                  "declare", "local", "export", "readonly", "typeset", "unset",
                  "shift", "set", "read", "alias", "unalias", "wait", "exit",
                  "shopt", "let"}

READ_ONLY_PROGRAMS = {
    "ls", "cat", "head", "tail", "grep", "egrep", "fgrep", "rg", "ag", "ack",
    "fd", "fdfind",
    "wc", "sort", "uniq", "cut", "tr", "diff", "cmp", "file", "stat", "du", "df",
    "pwd", "echo", "printf", "which", "whereis", "type", "basename", "dirname",
    "realpath", "readlink", "sha256sum", "sha1sum", "md5sum", "cksum", "jq", "yq",
    "tree", "nl", "column", "fold", "fmt", "paste", "join", "comm", "seq", "expr",
    "test", "[", "true", "false", ":", "date", "uname", "id", "whoami", "hostname",
    "sed", "find", "git", "awk", "gawk", "mawk", "xxd", "od", "hexdump", "strings",
    "tac", "rev", "expand", "unexpand", "look", "pr", "split", "csplit",
    "cd", "pushd", "popd", "sh", "bash",
    # Device-tree inspectors: read a blob and print; no output-file flag.
    "fdtdump", "fdtget",
    # Binary inspectors: read an ELF and print; no output-file flag.
    "readelf", "nm", "objdump",
    # wf5 read-only gate scripts that reviewers may run during a round.
    "doc-style-lint.sh", "tutorial-rubric-check.py", "doc-citation-check.py",
    "doc-density-check.sh", "anchor-zero-check.py", "outline-contract-check.py",
}
# 解释器：只在「没有就地改写标志、内联代码里也没有写 API」时按只读处理。
# 内联代码的写 API 是每种语言里有限的一组名字；认不出按会写处理。
_INTERPRETERS = {"perl", "ruby", "node", "nodejs", "python", "python3", "php", "lua"}
# 写 API 词元：出现即按「会写」处理（fail-closed）。
# 注意不能把裸 `open(` 列进来：`json.load(open('x'))` 是最常见的**只读**写法，
# 判它会误杀只读脚本（对抗评审的 reproducer）。写成 `open(…,'w')` 的才在下面单列。
_CODE_WRITE_TOKENS = (
    "write_text", "write_bytes", "writeFile", "writeFileSync", "appendFile",
    "File.write", "IO.write", "unlink", "os.remove", "os.rmdir", "os.rename",
    "os.replace", "os.makedirs", "os.mkdir", "os.symlink", "os.link",
    # `import shutil` / `subprocess.__name__` 是只读；只有这些调用才是写
    "shutil.copy", "shutil.move", "shutil.rmtree", "shutil.copytree",
    "os.system", "subprocess.run", "subprocess.call", "subprocess.check_output",
    "subprocess.Popen", "subprocess.check_call", "child_process.", "os.chmod",
    "os.chown", "fwrite", "Path.mkdir", "mkdir(", "rmdir(", "rename(",
    # 会话库是验收证据：写它就是伪造回执
    "sqlite3.connect", "sqlite3.Connection", ".touch(", "os.truncate",
    "zipfile.ZipFile", "tarfile.open", "gzip.open", "Path.write",
)
# 写模式 open：`open(p,'w')` / `open(p, "a")` / `open(p, mode="wb")`
_OPEN_WRITE_RE = re.compile(
    r"open\s*\([^)]*,\s*(?:mode\s*=\s*)?[\'\"][rbt]*[wax+]")
# git 的只读子命令（其余子命令按「可能写」处理）。
GIT_READ_SUBCOMMANDS = {
    "status", "log", "show", "diff", "blame", "grep", "ls-files", "ls-tree",
    "rev-parse", "cat-file", "describe", "shortlog", "reflog", "show-ref",
    "for-each-ref", "merge-base", "diff-tree", "whatchanged", "count-objects",
    "version", "help", "branch", "tag", "remote", "config", "var", "check-ignore",
}
# 这些程序的「写」由参数决定（-i、-delete、重定向），不带这些参数就是只读。
_FIND_EXEC_FLAGS = ("-exec", "-execdir", "-ok", "-okdir")
# /dev/null 与 fd 复制不是写目标（`cmd 2>/dev/null` 是最常见的只读写法）
_SINK_TARGETS = {"/dev/null", "/dev/stderr", "/dev/stdout", "&1", "&2", "/dev/zero"}
# awk 的写是 `print > "f"` / `print | "cmd"` / `system(...)`；比较与正则交替不是写
_AWK_WRITE_RE = re.compile(r"(?:print|printf)\s*(?:>>?|\|)|system\s*\(")


def _sed_inplace(cmd: Command) -> bool:
    """sed 带不带就地改写：`-i`、`-i.bak`、`--in-place`，以及 `-ni`/`-Ei` 这类
    短选项组合（同一串单字母里含 i）。`-Mstrict` 这类带参数的选项不算。"""
    for a in cmd.argv[1:]:
        if a == "--":
            break
        if not a.startswith("-"):
            continue
        if a.startswith("--"):
            if a == "--in-place" or a.startswith("--in-place="):
                return True
            continue
        if a.startswith("-i"):
            return True
        # 组合短选项：全部是小写单字母、以 i 结尾（`-pi`、`-ni`、`-Ei`）
        if re.fullmatch(r"-[a-z]{1,6}i", a):
            return True
    return False


def _interp_inplace(cmd: Command) -> bool:
    """解释器的就地改写标志：perl/ruby 的 `-i`（含 `-pi`、`-ni` 组合）、`--in-place`。"""
    return _sed_inplace(cmd)


# 复制/移动类：最后一个操作数是目标。
_COPY_LIKE = {"cp", "mv", "install", "rsync", "ln", "scp"}
# 原地/目标式写入：所有操作数都是写目标。
_ALL_TARGETS = {"touch", "rm", "rmdir", "mkdir", "truncate", "dd", "chmod", "chown",
                "tee", "shred", "unlink", "mkfifo", "mknod"}
# 下载/解包/打补丁：最后一个操作数是输出。
_OUTPUT_LAST = {"wget", "curl", "tar", "unzip", "gunzip", "gzip", "bzip2", "xz",
                "zstd", "7z", "patch"}


def command_writes(cmd: Command) -> tuple[bool, list[str], str]:
    """一条简单命令会不会写文件：返回 (会写?, 写目标, 理由)。

    白名单里的程序按参数判；不在白名单里的程序一律按「会写」处理（fail-closed）。
    写目标可能是空表（例如 `cargo build` 的实际产物路径算不出来），调用方按「会写」拒。
    对 test-audit 这类「允许写但只能在 tmp 下」的角色，目标必须尽量报准：
    报错方向就会把合法命令误杀、把越界写放行。"""
    prog = cmd.program
    if cmd.shell_function:
        return False, [], ""
    if prog in SHELL_KEYWORDS:
        # 结构关键字本身不执行；它后面的词由解析器当成别的命令逐个判。
        return (False, [], "") if not cmd.redirects else (True, list(cmd.redirects),
                                                          "结构关键字带重定向")
    if not prog:
        return ((True, list(cmd.redirects), "空命令或只有重定向")
                if cmd.redirects else (False, [], ""))
    real_redirects = [x for x in cmd.redirects
                      if x not in _SINK_TARGETS and not x.startswith("/dev/fd/")]
    if real_redirects:
        return True, real_redirects, f"{prog} 的重定向"
    if prog in _INTERPRETERS:
        if _interp_inplace(cmd):
            return True, [], f"{prog} 就地改写（-i）"
        code = " ".join(cmd.argv[1:])
        if any(tok in code for tok in _CODE_WRITE_TOKENS) or _OPEN_WRITE_RE.search(code):
            return True, [], f"{prog} 内联代码里有写 API"
        return False, [], ""
    if prog == "rustup":
        # Read-only rustup queries (version/show/target list/toolchain list).
        args = [a for a in cmd.argv[1:] if not a.startswith("-")]
        if (not args or args[0] == "show"
                or (len(args) > 1 and args[0] in ("target", "toolchain")
                    and args[1] in ("list", "active"))):
            return False, [], ""
        return True, [], f"rustup {args[0] if args else ''}"
    if prog == "rustc":
        # rustc 只有在显式给了输出参数时才写文件；输出目标交给调用方按可落地集合判。
        args = list(cmd.argv[1:])
        targets: list[str] = []
        for i, a in enumerate(args):
            if a in ("-o", "--out-dir") and i + 1 < len(args):
                targets.append(args[i + 1])
            elif a.startswith("--out-dir="):
                targets.append(a.split("=", 1)[1])
        return (True, targets, "rustc 输出") if targets else (False, [], "")
    if prog.startswith("qemu-system-"):
        # QEMU system binaries are read-only for version/help queries and
        # ordinary runs; reject only when an argument names an output sink.
        args = list(cmd.argv[1:])
        for i, a in enumerate(args):
            if a in ("-D", "-dump-vmstate", "-drive", "-blockdev", "-hda",
                     "-hdb", "-hdc", "-hdd", "-cdrom", "-fsdev", "-virtfs"):
                return True, [], f"{prog} {a}"
            if a in ("-serial", "-monitor", "-chardev") and i + 1 < len(args):
                target = args[i + 1]
                if target not in ("none", "null", "stdio", "mon:stdio", "vc", "mon:vc"):
                    return True, [], f"{prog} {a} {target}"
        return False, [], ""
    if prog in READ_ONLY_PROGRAMS:
        if prog == "sed" and _sed_inplace(cmd):
            ops = cmd.operands()
            # sed 的第一个操作数是表达式（除非用了 -e/-f），其余是文件。
            has_e = any(a in ("-e", "--expression", "-f", "--file") for a in cmd.argv[1:])
            files = ops if has_e else ops[1:]
            return True, files, "sed --in-place"
        if prog == "find":
            args = cmd.argv[1:]
            if "-delete" in args:
                return True, [], "find -delete"
            for flag in _FIND_EXEC_FLAGS:
                if flag not in args:
                    continue
                j = args.index(flag)
                rest = args[j + 1:]
                # 取到 `;` / `+` / `\;` 为止的内层命令
                stop = next((k for k, a in enumerate(rest) if a in (";", "+", "\\;")),
                            len(rest))
                inner = rest[:stop]
                if inner and inner[0].rsplit("/", 1)[-1] in READ_ONLY_PROGRAMS:
                    # `find … -exec grep -l x {} +` 是只读
                    continue
                return True, [], f"find {flag}"
        if prog == "git":
            args = list(cmd.argv[1:])
            i = 0
            while i < len(args):
                a = args[i]
                if a in ("-C", "--git-dir", "--work-tree", "-c", "--namespace"):
                    i += 2                     # 选项带一个参数
                    continue
                if a.startswith("-"):
                    i += 1
                    continue
                break
            sub = args[i] if i < len(args) else ""
            if sub not in GIT_READ_SUBCOMMANDS:
                return True, [], f"git {sub or '(无子命令)'}"
        if prog in ("awk", "gawk", "mawk"):
            # 只看程序文本里的写语法：`print > "f"` / `printf | "cmd"` / `system(…)`。
            # `awk '$3 > 100'` 与 `awk '/a|b/'` 是只读（引号里的 `>` 不是重定向）。
            blob = " ".join(cmd.argv[1:])
            if _AWK_WRITE_RE.search(blob):
                return True, [], "awk 里 print 重定向/system()"
        if prog in ("sh", "bash"):
            # `bash -c "…"` 的整段是另一条命令：递归判，把内层的写目标带上来。
            for i, a in enumerate(cmd.argv):
                if a in ("-c", "--command") and i + 1 < len(cmd.argv):
                    inner = parse(cmd.argv[i + 1])
                    targets: list[str] = []
                    for ic in inner.commands:
                        w, t, why = command_writes(ic)
                        if w:
                            targets.extend(t)
                            if not t:
                                return True, [], f"bash -c 里：{why}"
                    targets.extend(inner.redirects)
                    return bool(targets), targets, "bash -c 里的写"
            return False, [], ""
        return False, [], ""
    ops = cmd.operands()
    if prog in _COPY_LIKE:
        return True, ops[-1:], f"{prog} 写到"
    if prog in _ALL_TARGETS:
        return True, ops, f"{prog} 写到"
    if prog in _OUTPUT_LAST:
        out = [a for a in ops if not a.startswith("-")]
        return True, out[-1:], f"{prog} 输出到"
    if any(ch in prog for ch in "*?["):
        # `case` 的分支模式（`*test*|*audit*`）不是可执行程序；shell 会把它
        # 当作匹配模式而不是命令名。真正的命令名不会以 glob 元字符开头。
        return False, [], ""
    return True, [], f"{prog} 不在只读白名单里"
