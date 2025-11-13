from utils import tokenize, ENDMARKER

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
    def __init__(self, grammar, start_symbol, parsing_table):
        self.grammar = grammar
        self.start_symbol = start_symbol
        self.parsing_table = parsing_table
        self.tokens = []
        self.pos = 0
        self.errors = []

    def parse(self, input_expr):
        """Parse the input expression using LL(1) parsing table."""
        self.tokens = tokenize(input_expr)
        self.pos = 0
        self.errors = []
        
        root = Node(self.start_symbol)
        success = self._parse_nonterminal(self.start_symbol, root)
        curr_type, _ = self._current_token()

        # Return success only if entire input consumed
        if success and curr_type == ENDMARKER:
            return root, True
        
        if curr_type != ENDMARKER:
            self.errors.append(f"Unexpected token '{curr_type}' at end of input")
        
        return root, False

    def _current_token(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return (ENDMARKER, ENDMARKER)

    def _match(self, expected):
        """Match a terminal symbol."""
        tok_type, lexeme = self._current_token()
        if tok_type == expected:
            self.pos += 1
            return lexeme
        return None

    def _parse_nonterminal(self, symbol, parent_node):
        """Parse a nonterminal using LL(1) table lookup."""
        
        # If it's a terminal, just match it
        if symbol not in self.grammar:
            lex = self._match(symbol)
            if lex is not None:
                parent_node.add_child(Node(lex))
                return True
            else:
                tok_type, lexeme = self._current_token()
                self.errors.append(f"Expected '{symbol}', found '{tok_type}'")
                return False

        # It's a nonterminal - look up in parsing table
        tok_type, lexeme = self._current_token()
        
        # Check if there's an entry in the parsing table
        if symbol not in self.parsing_table or tok_type not in self.parsing_table[symbol]:
            self.errors.append(f"No production for '{symbol}' with lookahead '{tok_type}'")
            return False
        
        # Get the production from the table
        production = self.parsing_table[symbol][tok_type]
        
        # Create node for this nonterminal
        node = Node(symbol)
        
        # Handle epsilon production
        if production == ['ε'] or production == ['epsilon']:
            node.add_child(Node('ε'))
            parent_node.add_child(node)
            return True
        
        # Parse each symbol in the production
        for sym in production:
            if sym in self.grammar:
                # It's a nonterminal - recurse
                if not self._parse_nonterminal(sym, node):
                    return False
            else:
                # It's a terminal - match it
                lex = self._match(sym)
                if lex is None:
                    tok_type, _ = self._current_token()
                    self.errors.append(f"Expected '{sym}', found '{tok_type}'")
                    return False
                node.add_child(Node(lex))
        
        parent_node.add_child(node)
        return True

    def get_errors(self):
        """Return list of parsing errors."""
        return self.errors


def load_grammar(file_path):
    """Load grammar from file."""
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