from __future__ import annotations

import json

from flask import Blueprint, render_template, request
from routes.tree_logic import (
    empty_tree_state,
    binary_tree_open_slots,
    perform_tree_action,
    read_tree_state,
    tree_nodes_with_depth,
)

structures = Blueprint('structures', __name__)

# In-memory linked list storage
linked_list = []


def _read_queue_state():
    raw_state = request.form.get('state')
    if raw_state is None or len(raw_state) > 5000:
        raise ValueError("Queue state is missing or too large. Reload the page and try again.")
    try:
        values = json.loads(raw_state)
    except json.JSONDecodeError as error:
        raise ValueError("Queue state is invalid. Reload the page and try again.") from error
    if (
        not isinstance(values, list)
        or len(values) > 100
        or any(not isinstance(value, str) or not value.strip() or len(value) > 32 for value in values)
    ):
        raise ValueError("Queue state is invalid. Reload the page and try again.")
    return values


@structures.route('/works/linkedlist', methods=['GET', 'POST'])
def linkedlist():
    global linked_list

    if request.method == 'POST':
        action = request.form.get('action', '')

        if action == 'add':
            value = request.form.get('value', '').strip()
            if value:
                linked_list.append(value)
        elif action == 'remove':
            index = int(request.form.get('index', '-1'))
            if 0 <= index < len(linked_list):
                linked_list.pop(index)
        elif action == 'clear':
            linked_list = []

    return render_template('linkedlist.html', items=linked_list)


@structures.route('/works/queue-deque', methods=['GET', 'POST'])
def queue_deque():
    mode = 'queue'
    values = []
    status = "Queue is empty. Add a value to begin."
    if request.method == 'POST':
        try:
            values = _read_queue_state()
            mode = request.form.get('mode', 'queue')
            if mode not in ('queue', 'deque'):
                raise ValueError("Choose either queue or deque mode.")
            action = request.form.get('action')
            value = request.form.get('value', '').strip()
            if action == 'mode':
                mode = request.form.get('new_mode', '')
                if mode not in ('queue', 'deque'):
                    raise ValueError("Choose either queue or deque mode.")
                status = f"Switched to {mode} mode."
            elif action == 'clear':
                values = []
                status = f"{mode.title()} cleared."
            elif action in ('enqueue', 'add_back', 'add_front'):
                if len(value) > 32 or not value:
                    raise ValueError("Enter a value up to 32 characters long.")
                if action == 'add_front' and mode != 'deque':
                    raise ValueError("Adding to the front is available in deque mode.")
                if len(values) >= 100:
                    raise ValueError("This visualizer is limited to 100 values.")
                if action == 'add_front':
                    values.insert(0, value)
                    status = f"Added “{value}” to the front."
                else:
                    values.append(value)
                    status = f"Added “{value}” to the back."
            elif action in ('remove_front', 'remove_back'):
                if action == 'remove_back' and mode != 'deque':
                    raise ValueError("Removing from the back is available in deque mode.")
                if not values:
                    status = "Nothing to remove. Add a value first."
                else:
                    removed = values.pop(0 if action == 'remove_front' else -1)
                    side = 'front' if action == 'remove_front' else 'back'
                    status = f"Removed “{removed}” from the {side}."
            else:
                raise ValueError("Choose a queue or deque operation.")
        except ValueError as error:
            status = str(error)
    return render_template(
        'queue_deque.html',
        mode=mode,
        items=values,
        state_json=json.dumps(values),
        status=status,
    )


@structures.route('/works/tree-visualizer', methods=['GET', 'POST'])
def tree_visualizer():
    state = empty_tree_state()
    mode = 'bst'
    status = "Binary search tree is empty. Add a number to create the root."
    highlighted_id = None
    traversal_result = False
    if request.method == 'POST':
        traversal_result = request.form.get('action') in (
            'traverse_inorder',
            'traverse_preorder',
            'traverse_postorder',
        )
        try:
            state = read_tree_state(request.form.get('state'))
            mode = request.form.get('mode', 'bst')
            if mode not in ('bst', 'binary', 'expression', 'general'):
                raise ValueError("Choose a valid tree mode.")
            action = request.form.get('action')
            parent_id = request.form.get('parent_id')
            side = request.form.get('side')
            if mode == 'binary' and action == 'add' and state['binary'] is not None:
                parent_id, separator, side = request.form.get('position', '').partition(':')
                if not separator:
                    raise ValueError("Choose an open parent position before adding a child.")
            state, mode, status, highlighted_id = perform_tree_action(
                state,
                action,
                mode,
                request.form.get('value', '').strip(),
                parent_id,
                request.form.get('new_mode'),
                side,
            )
        except ValueError as error:
            status = str(error)

    general_nodes = tree_nodes_with_depth(state['general'])
    binary_slots = binary_tree_open_slots(state['binary'])
    return render_template(
        'tree_visualizer.html',
        mode=mode,
        state=state,
        state_json=json.dumps(state),
        status=status,
        highlighted_id=highlighted_id,
        general_nodes=general_nodes,
        binary_slots=binary_slots,
        traversal_result=traversal_result,
    )
