# utils.py
import re

ENDMARKER = "$"

def tokenize(expr):
    token_spec = [
        ("ID", r"[A-Za-z_]\w*"),
        ("NUM", r"\d+"),
        ("PLUS", r"\+"),
        ("MUL", r"\*"),
        ("LPAREN", r"\("),
        ("RPAREN", r"\)"),
        ("SKIP", r"[ \t]+"),
        ("MISMATCH", r"."),
    ]
    tok_regex = "|".join("(?P<%s>%s)" % pair for pair in token_spec)
    tokens = []
    for mo in re.finditer(tok_regex, expr):
        kind = mo.lastgroup
        value = mo.group()
        if kind == "ID":
            tokens.append(("id", value))
        elif kind == "NUM":
            tokens.append(("num", value))
        elif kind == "PLUS":
            tokens.append(("+", value))
        elif kind == "MUL":
            tokens.append(("*", value))
        elif kind == "LPAREN":
            tokens.append(("(", value))
        elif kind == "RPAREN":
            tokens.append((")", value))
        elif kind == "SKIP":
            continue
        elif kind == "MISMATCH":
            raise SyntaxError(f"Unexpected character {value}")
    tokens.append((ENDMARKER, ENDMARKER))
    return tokens
