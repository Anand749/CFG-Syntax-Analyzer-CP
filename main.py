from parser_engine import Parser, load_grammar
from grammar_reader import load_grammar as load_grammar_full
from first_follow import compute_first, compute_follow
from parsing_table import build_parsing_table
from visualize import build_rich_tree, visualize_graphviz
from rich.console import Console
from rich.table import Table

console = Console()

def display_first_follow(FIRST, FOLLOW, nonterminals):
    """Display FIRST and FOLLOW sets in a nice table."""
    table = Table(title="FIRST and FOLLOW Sets", show_header=True, header_style="bold magenta")
    table.add_column("Non-Terminal", style="cyan", width=15)
    table.add_column("FIRST", style="green")
    table.add_column("FOLLOW", style="yellow")
    
    for nt in sorted(nonterminals):
        first_str = ", ".join(sorted(FIRST[nt]))
        follow_str = ", ".join(sorted(FOLLOW[nt]))
        table.add_row(nt, first_str, follow_str)
    
    console.print(table)

def display_parsing_table(parsing_table, nonterminals):
    """Display the LL(1) parsing table."""
    # Get all terminals that appear in the table
    terminals = set()
    for nt_dict in parsing_table.values():
        terminals.update(nt_dict.keys())
    
    table = Table(title="LL(1) Parsing Table", show_header=True, header_style="bold magenta")
    table.add_column("Non-Terminal", style="cyan", width=15)
    
    for terminal in sorted(terminals):
        table.add_column(terminal, style="green", width=20)
    
    for nt in sorted(nonterminals):
        row = [nt]
        for terminal in sorted(terminals):
            if terminal in parsing_table[nt]:
                prod = " ".join(parsing_table[nt][terminal])
                row.append(f"{nt} → {prod}")
            else:
                row.append("—")
        table.add_row(*row)
    
    console.print(table)

def main():
    console.print("\n[bold cyan]══════════════════════════════════════[/bold cyan]")
    console.print("[bold cyan]    LL(1) Parser - CFG Syntax Analyzer[/bold cyan]")
    console.print("[bold cyan]══════════════════════════════════════[/bold cyan]\n")

    grammar_file = "grammar.txt"
    
    # Load grammar with full information
    grammar, start_symbol, nonterminals = load_grammar_full(grammar_file)
    
    console.print(f"✓ Loaded grammar from [bold green]{grammar_file}[/bold green]")
    console.print(f"✓ Start symbol: [bold yellow]{start_symbol}[/bold yellow]\n")

    # Compute FIRST and FOLLOW sets
    console.print("[bold blue]Computing FIRST and FOLLOW sets...[/bold blue]")
    FIRST = compute_first(grammar, nonterminals)
    FOLLOW = compute_follow(grammar, start_symbol, nonterminals, FIRST)
    
    display_first_follow(FIRST, FOLLOW, nonterminals)
    console.print()

    # Build parsing table
    console.print("[bold blue]Building LL(1) parsing table...[/bold blue]")
    parsing_table = build_parsing_table(grammar, FIRST, FOLLOW)
    
    display_parsing_table(parsing_table, nonterminals)
    console.print()

    # Create parser with the parsing table
    parser = Parser(grammar, start_symbol, parsing_table)

    console.print("[bold green]Ready to parse! Enter expressions below.[/bold green]\n")

    while True:
        expr = input("Enter expression to parse (blank to exit): ").strip()
        if not expr:
            break

        tree, success = parser.parse(expr)

        if success:
            console.print("\n✅ [bold green]Parsing successful![/bold green]")
            console.print("\n🌳 [bold cyan]Parse Tree:[/bold cyan]")
            console.print(build_rich_tree(tree))
            visualize_graphviz(tree)
        else:
            console.print("\n❌ [bold red]Parsing failed.[/bold red]")
            errors = parser.get_errors()
            if errors:
                console.print("[bold red]Errors:[/bold red]")
                for error in errors:
                    console.print(f"  • {error}")
        
        console.print()

if __name__ == "__main__":
    main()