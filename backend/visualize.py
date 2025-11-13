# visualize.py
from rich.tree import Tree
from rich.console import Console
from graphviz import Digraph

console = Console()

def build_rich_tree(node):
    """Build a colored Rich tree."""
    branch = Tree(f"[bold blue]{node.symbol}[/bold blue]")
    for child in node.children:
        branch.add(build_rich_tree(child))
    return branch


def visualize_graphviz(node, filename="parse_tree.gv"):
    """Render the parse tree using Graphviz."""
    dot = Digraph(comment="Parse Tree", format="png")

    def add_nodes_edges(node, parent_id=None):
        node_id = str(id(node))
        dot.node(node_id, label=node.symbol)
        if parent_id:
            dot.edge(parent_id, node_id)
        for child in node.children:
            add_nodes_edges(child, node_id)

    add_nodes_edges(node)
    dot.render(filename, cleanup=True)
    console.print(f"\n🖼️ Parse tree saved as [bold cyan]{filename}.png[/bold cyan]")
