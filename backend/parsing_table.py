# parsing_table.py
from collections import defaultdict
EPSILON = "epsilon"

def build_parsing_table(grammar, FIRST, FOLLOW):
    table = {A: {} for A in grammar.keys()}
    for A, prods in grammar.items():
        for prod in prods:
            first_alpha = set()
            for X in prod:
                if X not in FIRST:
                    first_alpha.add(X)
                    break
                first_alpha |= (FIRST[X] - {EPSILON})
                if EPSILON not in FIRST[X]:
                    break
            else:
                first_alpha.add(EPSILON)

            for a in first_alpha - {EPSILON}:
                table[A][a] = prod
            if EPSILON in first_alpha:
                for b in FOLLOW[A]:
                    table[A][b] = prod
    return table
