# -*- coding: utf-8 -*-
"""把 UI 布局数值从 1792×1008 空间转换为 1280×720 像素 UI 空间（一次性迁移脚本）。
- 布局长度 / 间距 / 边距 ×5/7（1280/1792），四舍五入到逻辑像素
- 字号映射到像素字体可用档位：≤22→12、≤34→24、≤52→36、>52→48；描边 ×0.35
- 五处保护不缩放：Color(...)、PackedVector2Array/PackedColorArray、*.scale = Vector2(...)、return Vector2(...)、draw_* 行
不处理：颜色分量、tween 时长、比例因子(0/0.5/1)。
"""
import io
import re
import sys

K = 1280.0 / 1792.0


def fs(n):
    n = int(n)
    if n <= 22:
        return 12
    if n <= 34:
        return 24
    if n <= 52:
        return 36
    return 48


def osz(n):
    return max(2, int(round(int(n) * 0.35)))


def klen(tok):
    try:
        v = float(tok)
    except ValueError:
        return tok
    if v in (0.0, 0.5, 1.0):
        return tok
    return str(int(round(v * K)))


def find_call(text, name, start=0):
    """返回 (call_start, args_start, args_end, call_end) —— name( ... ) 的匹配括号位置。"""
    idx = text.find(name + "(", start)
    while idx != -1:
        # 前面不能是标识符字符（排除 e.g. _make_label 里的 make_label）
        if idx > 0 and (text[idx - 1].isalnum() or text[idx - 1] == "_"):
            idx = text.find(name + "(", idx + 1)
            continue
        i = idx + len(name) + 1
        depth = 1
        in_str = False
        while i < len(text) and depth > 0:
            ch = text[i]
            if in_str:
                if ch == "\\":
                    i += 2
                    continue
                if ch == '"':
                    in_str = False
            else:
                if ch == '"':
                    in_str = True
                elif ch == "(":
                    depth += 1
                elif ch == ")":
                    depth -= 1
            i += 1
        return idx, idx + len(name) + 1, i - 1, i
    return None


def split_args(argstr):
    """按顶层逗号切分参数（尊重括号与字符串）。"""
    parts, cur, depth, in_str, i = [], [], 0, False, 0
    while i < len(argstr):
        ch = argstr[i]
        if in_str:
            cur.append(ch)
            if ch == "\\" and i + 1 < len(argstr):
                cur.append(argstr[i + 1])
                i += 2
                continue
            if ch == '"':
                in_str = False
        else:
            if ch == '"':
                in_str = True
                cur.append(ch)
            elif ch in "([{":
                depth += 1
                cur.append(ch)
            elif ch in ")]}":
                depth -= 1
                cur.append(ch)
            elif ch == "," and depth == 0:
                parts.append("".join(cur))
                cur = []
            else:
                cur.append(ch)
        i += 1
    if cur or parts:
        parts.append("".join(cur))
    return parts


def transform_calls(text, name, handler):
    out = []
    pos = 0
    n = 0
    while True:
        got = find_call(text, name, pos)
        if got is None:
            out.append(text[pos:])
            break
        cs, as_, ae, ce = got
        out.append(text[pos:cs])
        args = split_args(text[as_:ae])
        new_args = handler(args)
        out.append(name + "(" + ",".join(new_args) + ")")
        pos = ce
        n += 1
    return "".join(out), n


def h_label(args):
    if len(args) >= 2 and args[1].strip().isdigit():
        args[1] = args[1].replace(args[1].strip(), str(fs(args[1].strip())))
    return args


def h_title(args):
    if len(args) >= 2 and args[1].strip().isdigit():
        args[1] = args[1].replace(args[1].strip(), str(fs(args[1].strip())))
    if len(args) >= 4 and args[3].strip().isdigit():
        args[3] = args[3].replace(args[3].strip(), str(osz(args[3].strip())))
    return args


def h_button(args):
    if len(args) >= 2 and args[1].strip().isdigit():
        args[1] = args[1].replace(args[1].strip(), str(fs(args[1].strip())))
    return args


def h_panel(args):
    if len(args) >= 1 and args[0].strip().isdigit():
        args[0] = args[0].replace(args[0].strip(), str(max(2, int(round(int(args[0].strip()) * K)))))
    return args


def h_sep(args):
    if len(args) >= 2 and args[1].strip().isdigit():
        args[1] = args[1].replace(args[1].strip(), str(max(1, int(round(int(args[1].strip()) * K)))))
    return args


def h_icon(args):
    if len(args) >= 2:
        m = re.fullmatch(r"\s*([\d.]+)\s*", args[1])
        if m:
            args[1] = " " + str(int(round(float(m.group(1)) * K))) + ".0"
    return args


NUM_RE = re.compile(r"(?<![\w.])(\d+(?:\.\d+)?)(?![\w.])")


def h_vec2(args):
    if len(args) != 2:
        return args
    return [NUM_RE.sub(lambda m: klen(m.group(1)), a) for a in args]


SKIP_VEC = ("PackedVector2Array", "PackedColorArray", "draw_", ".scale =", "return Vector2", "scale = Vector2")


def transform_text(text):
    stats = {}
    for name, handler in [
        ("make_title_label", h_title),
        ("make_label", h_label),
        ("style_button", h_button),
        ("make_panel", h_panel),
        ("add_theme_constant_override", h_sep),
        ("_make_icon", h_icon),
    ]:
        text, n = transform_calls(text, name, handler)
        stats[name] = n
    # Vector2：逐行处理 + 保护
    lines = text.split("\n")
    vec_n = 0
    for i, line in enumerate(lines):
        if "Vector2(" not in line:
            continue
        if any(tok in line for tok in SKIP_VEC):
            continue
        # 跳过 EdgeGlow._draw 的绘制代码块行（含 draw_polygon / PackedColorArray 已在 SKIP 中）
        new_line, n = transform_calls(line, "Vector2", h_vec2)
        if n:
            lines[i] = new_line
            vec_n += n
    stats["Vector2"] = vec_n
    return "\n".join(lines), stats


def main():
    for rel in sys.argv[1:]:
        p = rel
        s = io.open(p, encoding="utf-8").read()
        out, stats = transform_text(s)
        io.open(p, "w", encoding="utf-8", newline="\n").write(out)
        print(p, stats)


if __name__ == "__main__":
    main()
