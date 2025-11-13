# main.py
# --------------------------------------------
# CFG Syntax Analyzer (Recursive Descent Parser)
# --------------------------------------------

from parser_engine import Parser, load_grammar
from visualize import build_rich_tree
from rich.console import Console
from visualize import build_rich_tree, visualize_graphviz


console = Console()

def main():
    console.print(">>\n", style="bold cyan")

    grammar_file = "grammar.txt"
    grammar = load_grammar(grammar_file)
    start_symbol = list(grammar.keys())[0]

    console.print(f"\nLoaded grammar from [bold green]{grammar_file}[/bold green]")
    console.print(f"Start symbol: [bold yellow]{start_symbol}[/bold yellow]\n")

    parser = Parser(grammar, start_symbol)

    while True:
        expr = input("Enter expression to parse (blank to exit): ").strip()
        if not expr:
            break

        tree, success = parser.parse(expr)

        # if success:
        #     console.print("\n✅ [bold green]Parsing successful![/bold green]")
        # else:
        #     console.print("\n❌ [bold red]Parsing failed.[/bold red]")

        # console.print("\n🌳 [bold cyan]Parse Tree:[/bold cyan]")
        # console.print(build_rich_tree(tree))
        # visualize_graphviz(tree)
        if success:
            console.print("\n✅ [bold green]Parsing successful![/bold green]")
            console.print("\n🌳 [bold cyan]Parse Tree:[/bold cyan]")
            console.print(build_rich_tree(tree))
            visualize_graphviz(tree)  # Only generate image on success
        else:
            console.print("\n❌ [bold red]Parsing failed.[/bold red]")



if __name__ == "__main__":
    main()
