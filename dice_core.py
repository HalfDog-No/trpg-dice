import random

MAX_DICE = 1000
MAX_SIDES = 1_000_000


def roll(count, sides):
    results = []
    for _ in range(count):
        results.append(random.randint(1, sides))
    return results


def parse_dice(text):
    text = text.strip().lower().replace(" ", "")
    keep = None
    keep_n = 0

    if "kh" in text:
        text, keep_text = text.split("kh")
        keep = "kh"
        keep_n = int(keep_text)
    elif "kl" in text:
        text, keep_text = text.split("kl")
        keep = "kl"
        keep_n = int(keep_text)

    count_text, sides_text = text.split("d")
    count = int(count_text) if count_text else 1
    sides = int(sides_text)

    if count < 1 or sides < 1:
        raise ValueError("数量和面数都必须大于 0")
    if count > MAX_DICE or sides > MAX_SIDES:
        raise ValueError("骰子数量或面数过大")
    if keep is not None and (keep_n < 1 or keep_n > count):
        raise ValueError("优势骰数量不对")
    return count, sides, keep, keep_n


def evaluate(expr):
    expr = expr.strip().lower().replace(" ", "")
    if not expr:
        raise ValueError("表达式不能为空")

    parts = expr.replace("-", "+-").split("+")
    total = 0
    lines = []

    for part in parts:
        sign = 1
        if part.startswith("-"):
            sign = -1
            part = part[1:]
        if part == "":
            raise ValueError("格式不对")

        if "d" in part:
            count, sides, keep, keep_n = parse_dice(part)
            r = roll(count, sides)

            # 显示用的后缀：kh1 / kl2 等；普通骰子为空
            suffix = f"{keep}{keep_n}" if keep else ""
            name = f"{'-' if sign < 0 else ''}{count}d{sides}{suffix}"

            if keep == "kh":
                kept = sorted(r, reverse=True)[:keep_n]
                label = f"取高{keep_n}"
            elif keep == "kl":
                kept = sorted(r)[:keep_n]
                label = f"取低{keep_n}"
            else:
                kept = r
                label = ""

            base = sum(kept)
            total += sign * base

            if label:
                lines.append(f"{name} → {r}  {label}:{kept} = {sign * base}")
            else:
                lines.append(f"{name} → {r} = {sign * base}")
        else:
            value = int(part)
            total += sign * value
            lines.append(f"{sign * value:+d}")

    return total, lines
