# Context-Free Grammar (CFG) Parser

A comprehensive implementation of a Context-Free Grammar parser using recursive descent parsing with rich visualization capabilities.

## Project Structure

```
cfg_parser/
├── backend/
│   ├── main.py              # CLI entry point and user interface
│   ├── api_server.py        # Flask API server for frontend
│   ├── grammar_reader.py    # Grammar file loader and parser
│   ├── first_follow.py      # FIRST and FOLLOW sets computation
│   ├── parsing_table.py     # LL(1) parsing table construction
│   ├── parser_engine.py     # Core recursive descent parser
│   ├── utils.py             # Tokenization utilities
│   ├── visualize.py         # Parse tree visualization
│   ├── grammar.txt          # Sample grammar definition
│   ├── requirements.txt     # Python dependencies
│   └── parse_tree.gv.png    # Generated parse tree visualization
├── frontend/
│   ├── index.html           # Main web interface
│   ├── css/
│   │   └── styles.css       # Modern responsive styling
│   ├── js/
│   │   ├── api.js           # Backend API communication
│   │   ├── visualization.js # D3.js parse tree visualization
│   │   └── app.js           # Main application logic
│   └── assets/              # Static assets
├── start_server.bat         # Windows server startup script
└── README.md               # This file
```

## Grammar Format

The parser accepts grammar files in the following format:

```
E -> T E'
E' -> + T E' | epsilon
T -> F T'
T' -> * F T' | epsilon
F -> ( E ) | id
```

**Rules:**
- Each production rule is on a separate line
- Left-hand side (LHS) and right-hand side (RHS) are separated by `->`
- Multiple alternatives are separated by `|`
- Use `epsilon` for empty productions
- Comments start with `#`
- First production defines the start symbol

## Core Components

### 1. Grammar Reader (`grammar_reader.py`)

**Purpose:** Loads and parses grammar definitions from text files.

**Key Function:**
- `load_grammar(filename)` - Returns grammar dictionary, start symbol, and nonterminals set

**Implementation:**
- Parses each line to extract production rules
- Handles multiple alternatives using `|` separator
- Identifies nonterminals and start symbol
- Validates grammar syntax

### 2. FIRST/FOLLOW Sets (`first_follow.py`)

**Purpose:** Computes FIRST and FOLLOW sets for LL(1) parser construction.

**Key Functions:**
- `compute_first(grammar, nonterminals)` - Computes FIRST sets
- `compute_follow(grammar, start_symbol, nonterminals, FIRST)` - Computes FOLLOW sets

**FIRST Set Algorithm:**
1. For each nonterminal A, initialize FIRST(A) = ∅
2. For each production A → α:
   - If α starts with terminal, add it to FIRST(A)
   - If α starts with nonterminal B, add FIRST(B) - {ε} to FIRST(A)
   - If all symbols in α can derive ε, add ε to FIRST(A)
3. Repeat until no changes occur

**FOLLOW Set Algorithm:**
1. Add $ to FOLLOW(start_symbol)
2. For each production A → αBβ:
   - Add FIRST(β) - {ε} to FOLLOW(B)
   - If ε ∈ FIRST(β), add FOLLOW(A) to FOLLOW(B)
3. For each production A → αB:
   - Add FOLLOW(A) to FOLLOW(B)
4. Repeat until no changes occur

### 3. Parsing Table (`parsing_table.py`)

**Purpose:** Constructs LL(1) parsing table for predictive parsing.

**Key Function:**
- `build_parsing_table(grammar, FIRST, FOLLOW)` - Creates parsing table

**Algorithm:**
1. For each production A → α:
   - For each terminal a ∈ FIRST(α), add A → α to M[A,a]
   - If ε ∈ FIRST(α), for each b ∈ FOLLOW(A), add A → α to M[A,b]

### 4. Parser Engine (`parser_engine.py`)

**Purpose:** Core recursive descent parser implementation.

**Key Classes:**
- `Node` - Parse tree node representation
- `Parser` - Main parser class with recursive descent logic

**Key Methods:**
- `parse(input_expr)` - Main parsing method
- `_parse_nonterminal(symbol, parent_node)` - Recursive parsing for nonterminals
- `_match(expected)` - Terminal matching

**Parsing Algorithm:**
1. Tokenize input expression
2. Create root node for start symbol
3. Recursively expand nonterminals using grammar productions
4. Backtrack on failed productions
5. Match terminals with input tokens
6. Return parse tree and success status

### 5. Tokenizer (`utils.py`)

**Purpose:** Lexical analysis for input expressions.

**Key Function:**
- `tokenize(expr)` - Converts input string to token stream

**Supported Tokens:**
- `ID` - Identifiers (mapped to `id`)
- `NUM` - Numbers (mapped to `num`)
- `PLUS` - Addition operator (`+`)
- `MUL` - Multiplication operator (`*`)
- `LPAREN` - Left parenthesis (`(`)
- `RPAREN` - Right parenthesis (`)`)

### 6. Visualization (`visualize.py`)

**Purpose:** Parse tree visualization using Rich and Graphviz.

**Key Functions:**
- `build_rich_tree(node)` - Creates colored console tree display
- `visualize_graphviz(node, filename)` - Generates PNG parse tree image

**Features:**
- Rich console output with colors
- Graphviz-based tree diagrams
- Automatic file generation

### 7. Main Interface (`main.py`)

**Purpose:** User interface and program orchestration.

**Features:**
- Interactive expression input
- Grammar loading and validation
- Parse result display
- Visual tree generation

## Parsing Steps

### Step 1: Grammar Loading
1. Read grammar file (`grammar.txt`)
2. Parse production rules
3. Extract nonterminals and start symbol
4. Validate grammar syntax

### Step 2: Parser Initialization
1. Load grammar into parser
2. Set start symbol
3. Initialize parsing state

### Step 3: Expression Parsing
1. **Tokenization**: Convert input to token stream
2. **Recursive Descent**: 
   - Start with start symbol
   - For each nonterminal, try productions in order
   - Match terminals with input tokens
   - Backtrack on failures
   - Build parse tree during successful parsing
3. **Validation**: Ensure entire input is consumed

### Step 4: Result Display
1. Show parsing success/failure
2. Display parse tree (console + image)
3. Generate Graphviz visualization

## Usage

### Web Interface (Recommended)

1. **Install Dependencies:**
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

2. **Start Backend Server:**
   ```bash
   python api_server.py
   ```
   Or on Windows:
   ```bash
   start_server.bat
   ```

3. **Open Frontend:**
   Open `frontend/index.html` in your web browser or serve it with a local server:
   ```bash
   cd frontend
   python -m http.server 8080
   ```
   Then visit: http://localhost:8080

### Command Line Interface

```bash
cd backend
python main.py
```

### Input Format
- Space-separated tokens
- Example: `id + id * id`
- Example: `( id + id ) * id`

### Web Interface Features

- **Interactive Expression Input** with real-time validation
- **Animated Parse Tree Visualization** using D3.js
- **Step-by-Step Parsing Display** with detailed output
- **Multiple Themes** (Default, Dark, Neon, Pastel)
- **Responsive Design** for desktop and mobile
- **Example Expressions** dropdown for quick testing
- **Keyboard Shortcuts** (Ctrl+Enter to parse)
- **Animation Controls** (Play, Pause, Reset, Speed adjustment)

### Sample CLI Session
```
Enter expression to parse (blank to exit): id + id * id
✅ Parsing successful!

🌳 Parse Tree:
E
├── T
│   └── F
│       └── id
└── E'
    ├── +
    ├── T
    │   ├── F
    │   │   └── id
    │   └── T'
    │       ├── *
    │       ├── F
    │       │   └── id
    │       └── T'
    │           └── ε
    └── E'
        └── ε

🖼️ Parse tree saved as parse_tree.gv.png
```

## Grammar Analysis

### Current Grammar (Arithmetic Expressions)
```
E -> T E'           # Expression: Term followed by Expression'
E' -> + T E' | ε    # Expression': Addition or empty
T -> F T'           # Term: Factor followed by Term'
T' -> * F T' | ε    # Term': Multiplication or empty  
F -> ( E ) | id     # Factor: Parenthesized expression or identifier
```

**Properties:**
- **Left-recursive elimination**: Original left recursion removed
- **LL(1) compatible**: No conflicts in parsing table
- **Operator precedence**: Multiplication binds tighter than addition
- **Associativity**: Left-associative operators

### FIRST Sets
- FIRST(E) = {(, id}
- FIRST(E') = {+, ε}
- FIRST(T) = {(, id}
- FIRST(T') = {*, ε}
- FIRST(F) = {(, id}

### FOLLOW Sets
- FOLLOW(E) = {$, )}
- FOLLOW(E') = {$, )}
- FOLLOW(T) = {+, $, )}
- FOLLOW(T') = {+, $, )}
- FOLLOW(F) = {*, +, $, )}

## Features

### ✅ Web Interface
- **Modern Responsive UI** with card-based layout
- **Real-time Expression Validation** with visual feedback
- **Animated Parse Tree Visualization** using D3.js
- **Multiple Theme Support** (Default, Dark, Neon, Pastel)
- **Interactive Controls** for animation speed and node size
- **Step-by-Step Parsing Display** with detailed/compact views
- **Example Expressions** dropdown for quick testing
- **Keyboard Shortcuts** and accessibility features
- **Local Storage** for user preferences
- **Responsive Design** for all screen sizes

### ✅ Backend
- **RESTful API** with Flask server
- **Recursive Descent Parsing** with backtracking
- **Parse Tree Construction** and serialization
- **Rich Console Visualization** for CLI usage
- **Graphviz Image Generation** for static trees
- **Grammar File Loading** and validation
- **Error Handling** with detailed feedback
- **CORS Support** for web integration

### 🔄 Extensible
- Support for different grammar formats
- Additional token types and operators
- Enhanced error reporting and recovery
- Parse tree transformations and AST generation
- Real-time collaborative parsing
- Grammar editor interface
- Export functionality (JSON, XML, etc.)

## Dependencies

### Backend
```bash
cd backend
pip install -r requirements.txt
```

**Required:**
- `flask` - Web API server
- `flask-cors` - Cross-origin resource sharing
- `rich` - Console formatting and tree display
- `graphviz` - Parse tree image generation

### Frontend
**Included via CDN:**
- `D3.js` - Interactive data visualization
- `Font Awesome` - Icons
- `Google Fonts` - Typography (Inter, Roboto Mono)

## Error Handling

### Grammar Errors
- Invalid production syntax
- Missing `->` separator
- Empty grammar files

### Parsing Errors
- Unrecognized tokens
- Syntax errors in input
- Incomplete expressions

### Recovery Mechanisms
- Backtracking on failed productions
- Position restoration
- Graceful error reporting

## Performance Characteristics

- **Time Complexity**: O(n) for successful parses, O(n^k) worst case with backtracking
- **Space Complexity**: O(n) for parse tree storage
- **Grammar Restrictions**: Works best with LL(1) grammars

## Customization

### Adding New Tokens
1. Update `utils.py` token specifications
2. Modify grammar file accordingly
3. Test with new expressions

### Grammar Modifications
1. Edit `grammar.txt` with new rules
2. Ensure LL(1) compatibility
3. Verify FIRST/FOLLOW set conflicts

### Frontend Enhancements
1. Modify `frontend/css/styles.css` for custom themes
2. Update `frontend/js/visualization.js` for new animation types
3. Extend `frontend/js/app.js` for additional features

### Backend API Extensions
1. Add new endpoints in `backend/api_server.py`
2. Modify `backend/parser_engine.py` for enhanced parsing
3. Update `frontend/js/api.js` to use new endpoints

### Visualization Enhancements
1. Modify `visualize.py` for custom styling
2. Add new output formats
3. Implement interactive tree exploration
4. Create real-time parsing animations
5. Add grammar rule visualization"# CFG-Syntax-Analyzer-CP"  
