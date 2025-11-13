# grammar_reader.py
# Loads grammar from a text file and returns grammar dict, start symbol, and nonterminals.

def load_grammar(filename):
    grammar = {}
    nonterminals = set()
    start_symbol = None

    with open(filename, "r") as file:
        for line in file:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if "->" not in line:
                print(f"⚠️ Invalid production: {line}")
                continue

            lhs, rhs = line.split("->")
            lhs = lhs.strip()
            rhs_alternatives = [r.strip().split() for r in rhs.split("|")]

            grammar[lhs] = rhs_alternatives
            nonterminals.add(lhs)
            if start_symbol is None:
                start_symbol = lhs

    return grammar, start_symbol, nonterminals
