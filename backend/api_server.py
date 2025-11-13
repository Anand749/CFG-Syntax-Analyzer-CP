from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import sys

# Add the backend directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from grammar_reader import load_grammar
from parser_engine import Parser

app = Flask(__name__)
CORS(app)

# Global parser instance
parser = None
grammar_info = None

def initialize_parser():
    global parser, grammar_info
    try:
        grammar_file = os.path.join(os.path.dirname(__file__), 'grammar.txt')
        grammar, start_symbol, nonterminals = load_grammar(grammar_file)
        parser = Parser(grammar, start_symbol)
        grammar_info = {
            'grammar': grammar,
            'start_symbol': start_symbol,
            'nonterminals': list(nonterminals)
        }
        return True
    except Exception as e:
        print(f"Error initializing parser: {e}")
        return False

@app.route('/api/parse', methods=['POST'])
def parse_expression():
    if not parser:
        return jsonify({'error': 'Parser not initialized'}), 500
    
    data = request.get_json()
    expression = data.get('expression', '').strip()
    
    if not expression:
        return jsonify({'error': 'Empty expression'}), 400
    
    try:
        success, tree, steps = parser.parse(expression)
        
        # Convert tree to serializable format
        def serialize_tree(node):
            if not node:
                return None
            
            serialized = {
                'symbol': node.symbol,
                'children': []
            }
            
            if hasattr(node, 'children') and node.children:
                serialized['children'] = [serialize_tree(child) for child in node.children if child is not None]
            
            return serialized
        
        return jsonify({
            'success': success,
            'tree': serialize_tree(tree) if tree else None,
            'steps': steps if hasattr(parser, 'steps') else [],
            'expression': expression
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/grammar', methods=['GET'])
def get_grammar():
    if not grammar_info:
        return jsonify({'error': 'Grammar not loaded'}), 500
    
    return jsonify(grammar_info)

@app.route('/api/examples', methods=['GET'])
def get_examples():
    examples = [
        'id + id * id',
        '(id + id) * id',
        'id * (id + id)',
        '((id))',
        'id + id + id',
        'id * id * id',
        '(id + id) + (id * id)',
        'id * (id + (id * id))'
    ]
    return jsonify({'examples': examples})

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'healthy', 'parser_ready': parser is not None})

if __name__ == '__main__':
    if initialize_parser():
        print("✅ Parser initialized successfully")
        print("🚀 Starting API server on http://localhost:5000")
        app.run(debug=True, host='0.0.0.0', port=5000)
    else:
        print("❌ Failed to initialize parser")