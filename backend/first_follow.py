# first_follow.py
# Compute FIRST and FOLLOW sets for a given grammar

EPSILON = "epsilon"
ENDMARKER = "$"


def compute_first(grammar, nonterminals):
    FIRST = {nt: set() for nt in nonterminals}

    def first_of(symbols):
        result = set()
        for sym in symbols:
            # If sym is terminal
            if sym not in nonterminals:
                result.add(sym)
                return result
            # If sym is nonterminal
            result |= (FIRST[sym] - {EPSILON})
            if EPSILON not in FIRST[sym]:
                return result
        result.add(EPSILON)
        return result

    changed = True
    while changed:
        changed = False
        for A in nonterminals:
            for prod in grammar[A]:
                before = len(FIRST[A])
                FIRST[A] |= first_of(prod)
                if len(FIRST[A]) != before:
                    changed = True
    return FIRST


def compute_follow(grammar, start_symbol, nonterminals, FIRST):
    FOLLOW = {nt: set() for nt in nonterminals}
    FOLLOW[start_symbol].add(ENDMARKER)

    changed = True
    while changed:
        changed = False
        for A in nonterminals:
            for prod in grammar[A]:
                for i, B in enumerate(prod):
                    if B not in nonterminals:
                        continue
                    beta = prod[i + 1:]
                    if beta:
                        first_beta = set()
                        epsilon_in_beta = True
                        for X in beta:
                            if X in nonterminals:
                                first_beta |= (FIRST[X] - {EPSILON})
                                if EPSILON not in FIRST[X]:
                                    epsilon_in_beta = False
                                    break
                            else:
                                first_beta.add(X)
                                epsilon_in_beta = False
                                break
                        before = len(FOLLOW[B])
                        FOLLOW[B] |= (first_beta - {EPSILON})
                        if epsilon_in_beta:
                            FOLLOW[B] |= FOLLOW[A]
                        if len(FOLLOW[B]) != before:
                            changed = True
                    else:
                        before = len(FOLLOW[B])
                        FOLLOW[B] |= FOLLOW[A]
                        if len(FOLLOW[B]) != before:
                            changed = True
    return FOLLOW
