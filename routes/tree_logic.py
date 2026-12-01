import json
import math

from routes.expression_logic import convert_infix_to_postfix


def empty_tree_state():
    return {'bst': None, 'binary': None, 'expression': None, 'general': None, 'next_id': 1}


def read_tree_state(raw_state):
    if raw_state is None or len(raw_state) > 100000:
        raise ValueError("Tree state is missing or too large. Reload the page and try again.")
    try:
        state = json.loads(raw_state)
    except json.JSONDecodeError as error:
        raise ValueError("Tree state is invalid. Reload the page and try again.") from error
    if not isinstance(state, dict):
        raise ValueError("Tree state is invalid. Reload the page and try again.")
    if set(state) == {'bst', 'general', 'next_id'}:
        state.update(binary=None, expression=None)
    if set(state) != {'bst', 'binary', 'expression', 'general', 'next_id'}:
        raise ValueError("Tree state is invalid. Reload the page and try again.")

    node_ids = set()
    node_count = 0

    def check_node(node, tree_type, depth=0, lower=None, upper=None):
        nonlocal node_count
        if node is None:
            return
        node_count += 1
        if node_count > 250 or depth > 20 or not isinstance(node, dict):
            raise ValueError("Tree is too large or invalid. Clear it and try again.")

        keys = {'id', 'value', 'children'} if tree_type == 'general' else {'id', 'value', 'left', 'right'}
        if set(node) != keys:
            raise ValueError("Tree state is invalid. Reload the page and try again.")
        node_id = node['id']
        if not isinstance(node_id, int) or isinstance(node_id, bool) or node_id < 1 or node_id in node_ids:
            raise ValueError("Tree state contains an invalid node. Reload the page and try again.")
        node_ids.add(node_id)

        if tree_type == 'bst':
            value = node['value']
            if not isinstance(value, (int, float)) or isinstance(value, bool):
                raise ValueError("Binary search tree state contains an invalid number.")
            try:
                finite_value = math.isfinite(value)
            except OverflowError as error:
                raise ValueError("Binary search tree state contains an invalid number.") from error
            if not finite_value:
                raise ValueError("Binary search tree state contains an invalid number.")
            if (lower is not None and value <= lower) or (upper is not None and value >= upper):
                raise ValueError("Binary search tree ordering is invalid.")
            check_node(node['left'], tree_type, depth + 1, lower, value)
            check_node(node['right'], tree_type, depth + 1, value, upper)
            return

        if tree_type in ('binary', 'expression'):
            value = node['value']
            if not isinstance(value, str) or not value.strip() or len(value) > 24:
                raise ValueError("Binary tree state contains an invalid node.")
            check_node(node['left'], tree_type, depth + 1)
            check_node(node['right'], tree_type, depth + 1)
            return

        value = node['value']
        children = node['children']
        if not isinstance(value, str) or not value.strip() or len(value) > 24 or not isinstance(children, list):
            raise ValueError("General tree state contains an invalid node.")
        for child in children:
            check_node(child, tree_type, depth + 1)

    check_node(state['bst'], 'bst')
    check_node(state['general'], 'general')
    next_id = state['next_id']
    if (
        not isinstance(next_id, int)
        or isinstance(next_id, bool)
        or next_id < 1
        or (node_ids and next_id <= max(node_ids))
    ):
        raise ValueError("Tree state is invalid. Reload the page and try again.")
    return state


def tree_nodes(node):
    if node is None:
        return []
    children = node['children'] if 'children' in node else [node['left'], node['right']]
    return [node] + [child for child in children if child is not None for child in tree_nodes(child)]


def tree_nodes_with_depth(node, depth=0):
    if node is None:
        return []
    result = [(node, depth)]
    children = node['children'] if 'children' in node else [node['left'], node['right']]
    for child in children:
        if child is not None:
            result.extend(tree_nodes_with_depth(child, depth + 1))
    return result


def binary_tree_open_slots(node, depth=0):
    if node is None:
        return []
    slots = []
    if node['left'] is None:
        slots.append((node, depth, 'left'))
    else:
        slots.extend(binary_tree_open_slots(node['left'], depth + 1))
    if node['right'] is None:
        slots.append((node, depth, 'right'))
    else:
        slots.extend(binary_tree_open_slots(node['right'], depth + 1))
    return slots


def traverse_binary_tree(root, order):
    if order not in ('inorder', 'preorder', 'postorder'):
        raise ValueError("Choose inorder, preorder, or postorder traversal.")

    values = []

    def visit(node):
        if node is None:
            return
        if order == 'preorder':
            values.append(node['value'])
        visit(node['left'])
        if order == 'inorder':
            values.append(node['value'])
        visit(node['right'])
        if order == 'postorder':
            values.append(node['value'])

    visit(root)
    return values


def _new_node(state, value, tree_type):
    node = {'id': state['next_id'], 'value': value}
    if tree_type in ('bst', 'binary', 'expression'):
        node.update(left=None, right=None)
    else:
        node['children'] = []
    state['next_id'] += 1
    return node


def _add_to_bst(state, value):
    try:
        number = float(value)
    except ValueError as error:
        raise ValueError("Binary search tree values must be valid finite numbers.") from error
    if not math.isfinite(number):
        raise ValueError("Binary search tree values must be valid finite numbers.")
    if number.is_integer():
        number = int(number)

    root = state['bst']
    if root is None:
        state['bst'] = _new_node(state, number, 'bst')
        return f"Inserted {number:g} into the binary search tree."

    current = root
    while True:
        if number == current['value']:
            raise ValueError(f"{number:g} is already in this tree. Duplicate values are not added.")
        side = 'left' if number < current['value'] else 'right'
        if current[side] is None:
            current[side] = _new_node(state, number, 'bst')
            return f"Inserted {number:g} into the binary search tree."
        current = current[side]


def _add_to_general_tree(state, value, parent_id):
    root = state['general']
    if root is None:
        state['general'] = _new_node(state, value, 'general')
        return f"Created “{value}” as the root of the general tree."

    try:
        parent_id = int(parent_id)
    except (TypeError, ValueError) as error:
        raise ValueError("Choose a valid parent before adding a child.") from error
    parent = next((node for node in tree_nodes(root) if node['id'] == parent_id), None)
    if parent is None:
        raise ValueError("Choose a valid parent before adding a child.")
    parent['children'].append(_new_node(state, value, 'general'))
    return f"Added “{value}” as a child of “{parent['value']}”."


def _add_to_binary_tree(state, value, parent_id, side):
    root = state['binary']
    if root is None:
        state['binary'] = _new_node(state, value, 'binary')
        return f"Created “{value}” as the binary tree root."
    try:
        parent_id = int(parent_id)
    except (TypeError, ValueError) as error:
        raise ValueError("Choose a valid parent before adding a child.") from error
    if side not in ('left', 'right'):
        raise ValueError("Choose whether the new node goes on the left or right.")
    parent = next((node for node in tree_nodes(root) if node['id'] == parent_id), None)
    if parent is None:
        raise ValueError("Choose a valid parent before adding a child.")
    if parent[side] is not None:
        raise ValueError(f"“{parent['value']}” already has a {side} child.")
    parent[side] = _new_node(state, value, 'binary')
    return f"Added “{value}” as the {side} child of “{parent['value']}”."


def _build_expression_tree(state, expression):
    if not expression.strip() or len(expression) > 200:
        raise ValueError("Enter an expression up to 200 characters long.")
    postfix = convert_infix_to_postfix(expression)
    existing_nodes = sum(
        len(tree_nodes(state[tree_type]))
        for tree_type in state
        if tree_type not in ('expression', 'next_id')
    )
    if existing_nodes + len(postfix) > 250:
        raise ValueError("The expression is too large for this visualizer.")

    next_id = state['next_id']
    nodes = []
    for token in postfix:
        if token in ('POS', 'NEG'):
            if not nodes:
                raise ValueError("The expression is missing an operand.")
            child, child_depth = nodes.pop()
            node = {'id': next_id, 'value': '+' if token == 'POS' else '-', 'left': child, 'right': None}
            depth = child_depth + 1
        elif token in ('+', '-', '*', '/', '^'):
            if len(nodes) < 2:
                raise ValueError("The expression is missing an operand.")
            right, right_depth = nodes.pop()
            left, left_depth = nodes.pop()
            node = {'id': next_id, 'value': token, 'left': left, 'right': right}
            depth = max(left_depth, right_depth) + 1
        else:
            node = {'id': next_id, 'value': token, 'left': None, 'right': None}
            depth = 1
        if depth > 20:
            raise ValueError("The expression creates a tree that is too deep to display.")
        nodes.append((node, depth))
        next_id += 1

    if len(nodes) != 1:
        raise ValueError("The expression could not be converted to a tree.")
    state['expression'] = nodes[0][0]
    state['next_id'] = next_id
    return f"Built an expression tree for “{expression.strip()}”."


def add_node(state, mode, value, parent_id=None, side=None):
    if mode not in ('bst', 'binary', 'general'):
        raise ValueError("Choose a tree mode that accepts individual nodes.")
    if not value or len(value) > 24:
        raise ValueError("Enter a node value up to 24 characters long.")
    existing_nodes = sum(len(tree_nodes(state[tree_type])) for tree_type in state if tree_type != 'next_id')
    if existing_nodes >= 250:
        raise ValueError("This visualizer is limited to 250 nodes.")
    if mode == 'bst':
        return _add_to_bst(state, value)
    if mode == 'binary':
        return _add_to_binary_tree(state, value, parent_id, side)
    return _add_to_general_tree(state, value, parent_id)


def _search_bst(root, value):
    try:
        target = float(value)
    except ValueError as error:
        raise ValueError("Enter a valid finite number to search this binary search tree.") from error
    if not math.isfinite(target):
        raise ValueError("Enter a valid finite number to search this binary search tree.")

    path = []
    current = root
    while current is not None:
        path.append(current)
        if target == current['value']:
            return current, path
        current = current['left'] if target < current['value'] else current['right']
    return None, path


def _search_general_tree(root, value):
    def visit(node, path):
        if node is None:
            return None, []
        current_path = path + [node]
        if node['value'] == value:
            return node, current_path
        children = node['children'] if 'children' in node else [node['left'], node['right']]
        for child in children:
            if child is None:
                continue
            found, found_path = visit(child, current_path)
            if found is not None:
                return found, found_path
        return None, []

    return visit(root, [])


def search_tree(state, mode, value):
    if not value:
        raise ValueError("Enter a value to search for.")
    root = state[mode]
    if mode == 'bst':
        found, path = _search_bst(root, value)
    else:
        found, path = _search_general_tree(root, value)

    if found is None:
        status = f"Could not find “{value}” in this tree."
        if path:
            status += f" Checked: {' → '.join(str(node['value']) for node in path)}."
        return status, None

    path_text = ' → '.join(str(node['value']) for node in path)
    return f"Found {value}. Search path: {path_text}.", found['id']


def perform_tree_action(state, action, mode, value='', parent_id=None, new_mode=None, side=None):
    if mode not in ('bst', 'binary', 'expression', 'general'):
        raise ValueError("Choose a valid tree mode.")
    if action == 'mode':
        if new_mode not in ('bst', 'binary', 'expression', 'general'):
            raise ValueError("Choose a valid tree mode.")
        label = {
            'bst': 'binary search tree',
            'binary': 'binary tree',
            'expression': 'expression tree',
            'general': 'general tree',
        }[new_mode]
        return state, new_mode, f"Switched to {label} mode.", None
    if action == 'clear':
        state[mode] = None
        label = mode.replace('_', ' ').title()
        return state, mode, f"{label} cleared.", None
    if action == 'add':
        status = add_node(state, mode, value, parent_id, side)
        return state, mode, status, None
    if action == 'build_expression' and mode == 'expression':
        status = _build_expression_tree(state, value)
        return state, mode, status, None
    if action == 'search':
        status, highlighted_id = search_tree(state, mode, value)
        return state, mode, status, highlighted_id
    if action in ('traverse_inorder', 'traverse_preorder', 'traverse_postorder'):
        if mode not in ('bst', 'binary', 'expression'):
            raise ValueError("Binary tree traversals are not available for the general tree.")
        order = action.removeprefix('traverse_')
        values = traverse_binary_tree(state[mode], order)
        sequence = ' → '.join(f'{number:g}' if isinstance(number, (int, float)) else str(number) for number in values) or '(empty tree)'
        return state, mode, f"{order.title()} traversal: {sequence}.", None
    raise ValueError("Choose a tree operation.")
