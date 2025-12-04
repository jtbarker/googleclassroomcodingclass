import json
import os
import uuid
from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

DATA_FILE = 'data.json'

def load_todos():
    if not os.path.exists(DATA_FILE):
        return []
    try:
        with open(DATA_FILE, 'r') as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return []

def save_todos(todos):
    with open(DATA_FILE, 'w') as f:
        json.dump(todos, f, indent=2)

@app.route('/todos', methods=['GET'])
def get_todos():
    todos = load_todos()
    return jsonify(todos)

@app.route('/todos', methods=['POST'])
def add_todo():
    data = request.json
    if not data or 'text' not in data:
        return jsonify({'error': 'Text is required'}), 400

    todos = load_todos()
    new_todo = {
        'id': str(uuid.uuid4()),
        'text': data['text'],
        'completed': False
    }
    todos.append(new_todo)
    save_todos(todos)
    return jsonify(new_todo), 201

@app.route('/todos/<todo_id>', methods=['PUT'])
def update_todo(todo_id):
    data = request.json
    todos = load_todos()

    for todo in todos:
        if todo['id'] == todo_id:
            if 'text' in data:
                todo['text'] = data['text']
            if 'completed' in data:
                todo['completed'] = data['completed']
            save_todos(todos)
            return jsonify(todo)

    return jsonify({'error': 'Todo not found'}), 404

@app.route('/todos/reorder', methods=['POST'])
def reorder_todos():
    data = request.json
    if not data or 'order' not in data:
        return jsonify({'error': 'Order list is required'}), 400

    order_ids = data['order']
    todos = load_todos()

    # Create a dict for easy lookup
    todo_map = {todo['id']: todo for todo in todos}

    # Reconstruct list based on order_ids
    new_todos = []
    for todo_id in order_ids:
        if todo_id in todo_map:
            new_todos.append(todo_map[todo_id])
            del todo_map[todo_id] # Remove so we know what's left

    # Append any remaining todos that weren't in the order list (just in case)
    # This handles cases where maybe the client list was stale.
    # We iterate through remaining items in todo_map which were not added yet.
    for todo in todo_map.values():
        new_todos.append(todo)

    save_todos(new_todos)
    return jsonify(new_todos)

@app.route('/todos/<todo_id>', methods=['DELETE'])
def delete_todo(todo_id):
    todos = load_todos()
    initial_len = len(todos)
    todos = [t for t in todos if t['id'] != todo_id]

    if len(todos) < initial_len:
        save_todos(todos)
        return jsonify({'message': 'Deleted'})
    else:
        return jsonify({'error': 'Todo not found'}), 404

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
