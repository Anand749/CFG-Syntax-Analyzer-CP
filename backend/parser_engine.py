import re

class Node:
    def __init__(self, symbol):
        self.symbol = symbol
        self.children = []

    def add_child(self, child):
        self.children.append(child)

    def __repr__(self, level=0):
        ret = "\t" * level + repr(self.symbol) + "\n"
        for child in self.children:
            ret += child.__repr__(level + 1)
        return ret


class Parser:
    def __init__(self, grammar, start_symbol):
        self.grammar = grammar            # dictionary: {nonterminal: [[production1], [production2], ...]}
        self.start_symbol = start_symbol
        self.tokens = []
        self.pos = 0

    def parse(self, input_expr):
        # Import tokenizer
        from utils import tokenize
        
        # Tokenize input properly
        try:
            token_pairs = tokenize(input_expr.strip())
            self.tokens = [token for token, value in token_pairs]
        except SyntaxError as e:
            return False, None, [f"Tokenization error: {str(e)}"]
        
        self.pos = 0
        self.steps = []  # Track parsing steps

        root = Node(self.start_symbol)
        success = self._parse_nonterminal(self.start_symbol, root)

        # Success only if entire input is consumed and parsing didn't fail
        if success and self._current_token() == "$":
            return True, root, self.steps
        return False, root, self.steps

    def _current_token(self):
        return self.tokens[self.pos]

    def _match(self, expected):
        if self._current_token() == expected:
            self.pos += 1
            return True
        return False

    def _parse_nonterminal(self, symbol, parent_node):
        # if symbol is terminal, match directly
        if symbol not in self.grammar:
            if self._match(symbol):
                parent_node.add_child(Node(symbol))
                return True
            else:
                return False

        # try each production
        for production in self.grammar[symbol]:
            save_pos = self.pos
            temp_node = Node(symbol)
            success = True
            
            # Log the production being tried
            prod_str = ' '.join(production)
            self.steps.append(f"Trying production: {symbol} -> {prod_str}")

            # empty (epsilon) production
            if production == ['ε'] or production == ['epsilon']:
                temp_node.add_child(Node('ε'))
                parent_node.add_child(temp_node)
                self.steps.append(f"Applied epsilon production: {symbol} -> ε")
                return True

            for sym in production:
                if sym in self.grammar:
                    if not self._parse_nonterminal(sym, temp_node):
                        success = False
                        break
                else:
                    if not self._match(sym):
                        success = False
                        break
                    temp_node.add_child(Node(sym))
                    self.steps.append(f"Matched terminal: {sym}")

            if success:
                parent_node.add_child(temp_node)
                self.steps.append(f"Successfully applied: {symbol} -> {prod_str}")
                return True
            else:
                # rollback if this production fails
                self.pos = save_pos
                self.steps.append(f"Backtracking from: {symbol} -> {prod_str}")

        return False


# Utility function to load grammar from text file
def load_grammar(file_path):
    grammar = {}
    with open(file_path) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            lhs, rhs = line.split("->")
            lhs = lhs.strip()
            alternatives = [alt.strip().split() for alt in rhs.split("|")]
            grammar[lhs] = alternatives
    return grammar
