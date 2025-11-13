EPSILON = "epsilon"

def build_parsing_table(grammar, FIRST, FOLLOW):
    """
    Build LL(1) parsing table.
    
    For each production A → α:
    1. For each terminal a in FIRST(α), add A → α to M[A, a]
    2. If ε is in FIRST(α), for each terminal b in FOLLOW(A), add A → α to M[A, b]
    """
    table = {A: {} for A in grammar.keys()}
    conflicts = []
    
    for A, prods in grammar.items():
        for prod in prods:
            # Compute FIRST(α) for this production
            first_alpha = compute_first_of_sequence(prod, FIRST, grammar.keys())
            
            # For each terminal in FIRST(α) except epsilon
            for terminal in first_alpha - {EPSILON, 'ε'}:
                if terminal in table[A]:
                    conflicts.append(f"Conflict at M[{A}, {terminal}]: {table[A][terminal]} vs {prod}")
                table[A][terminal] = prod
            
            # If epsilon is in FIRST(α), use FOLLOW(A)
            if EPSILON in first_alpha or 'ε' in first_alpha:
                for terminal in FOLLOW[A]:
                    if terminal in table[A]:
                        conflicts.append(f"Conflict at M[{A}, {terminal}]: {table[A][terminal]} vs {prod}")
                    table[A][terminal] = prod
    
    if conflicts:
        print("\n⚠️  [bold yellow]Grammar is not LL(1)! Conflicts detected:[/bold yellow]")
        for conflict in conflicts:
            print(f"  • {conflict}")
    
    return table


def compute_first_of_sequence(symbols, FIRST, nonterminals):
    """
    Compute FIRST set of a sequence of symbols.
    
    FIRST(X1 X2 ... Xn):
    - Add FIRST(X1) - {ε}
    - If ε ∈ FIRST(X1), add FIRST(X2) - {ε}
    - Continue until we find a symbol without ε, or reach the end
    - If all symbols can derive ε, add ε to result
    """
    result = set()
    
    # Handle epsilon production explicitly
    if symbols == ['ε'] or symbols == ['epsilon']:
        result.add(EPSILON)
        return result
    
    all_have_epsilon = True
    
    for symbol in symbols:
        if symbol in nonterminals:
            # It's a nonterminal
            result |= (FIRST[symbol] - {EPSILON, 'ε'})
            if EPSILON not in FIRST[symbol] and 'ε' not in FIRST[symbol]:
                all_have_epsilon = False
                break
        else:
            # It's a terminal
            result.add(symbol)
            all_have_epsilon = False
            break
    
    # If all symbols can derive epsilon, add epsilon to result
    if all_have_epsilon:
        result.add(EPSILON)
    
    return result