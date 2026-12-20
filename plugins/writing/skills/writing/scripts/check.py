"""Flag literal changes for review. A quiet result cannot certify meaning."""
import argparse
import json
import re


LITERALS = re.compile(
    r"```.*?```|`[^`\n]+`"
    r"|[A-Za-z_][A-Za-z0-9]*_[A-Za-z0-9_]+"
    r"|[+-]?\d+(?:[.,]\d+)*(?:[ \t]?(?:%|°[CF]|[A-Za-zµμ]+(?:/[A-Za-z]+)?|밀리초|초|분|시간|일|개|건|회|배))?",
    re.DOTALL,
)
QUALIFIERS = re.compile(
    r"만(?=\s|$|[.,]|은|을|이|도)|않|없|해야|야 한다|수\s*있"
    r"|\b(?:only|unless|not|never|may|might|can|must|should)\b", re.I,
)


def changes(before, after):
    flags = {}
    for name, pattern in (("literals", LITERALS), ("qualifiers", QUALIFIERS)):
        original = pattern.findall(before)
        revised = pattern.findall(after)
        if original != revised:
            flags[name] = {"before": original, "after": revised}
    return flags


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("texts", nargs="+", metavar="TEXT", help="Alternating original and revised passages")
    args = parser.parse_args()
    if len(args.texts) % 2:
        parser.error("Each original needs a revision.")
    for before, after in zip(args.texts[::2], args.texts[1::2]):
        print(json.dumps(changes(before, after), ensure_ascii=False))
