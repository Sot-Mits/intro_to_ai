from treelib import Tree
import re
import pydot
from io import StringIO

"""Main method that parses trace file and builds search tree"""
def parse_trace_file(tree, filename):
    tree.create_node("Query Start", "root")

    with open(filename, 'r') as file:
        for line in file:
            line = line.strip()
            if not line:
                continue

           process_line(line)

    return tree

"""Process a single line from the trace file"""
def process_line(line):
    match = re.match(r'^(Call|Exit|Fail|Redo):\s*(.+)$', line)
    if not match:
        return

    event_type, goal = match.groups()
    goal = goal.strip()

    handlers = {
        'Call': handle_call,
        'Exit': handle_exit,
        'Fail': handle_fail,
        'Redo': handle_redo
    }

    if event_type in handlers:
        handlers[event_type](goal)

"""Generate unique node ID"""
def generate_node_id(node_counter):
    node_counter += 1
    return f"node{node_counter}"

"""Extract the main predicate name from a goal"""
def extract_predicate_name(goal):
    if '(' in goal:
        return goal.split('(', 1)[0].strip()
    return goal

"""Handle Call event - create new node and push to stack"""
def handle_call(goal):
    node_id = generate_node_id()

    tree.create_node(f"Call: {goal}", node_id, parent=current_parent)

    call_stack.append((node_id, goal))
    current_parent = node_id

"""Handle Exit event - mark success and pop from stack"""
def handle_exit(goal):
    if not call_stack:
        return

    call_node_id, call_goal = call_stack[-1]

    if extract_predicate_name(call_goal) == extract_predicate_name(goal):
        node_id = generate_node_id()
        tree.create_node(f"Exit: {goal}", node_id, parent=call_node_id)

        call_stack.pop()
        current_parent = call_stack[-1][0] if call_stack else "root"

"""Handle Fail event - mark failure and pop from stack"""
def handle_fail(goal):
    if not call_stack:
        return

    call_node_id, call_goal = call_stack[-1]

    node_id = generate_node_id()
    tree.create_node(f"Fail: {goal}", node_id, parent=call_node_id)

    call_stack.pop()
    .current_parent = call_stack[-1][0] if call_stack else "root"

"""Handle Redo event - backtrack to previous call"""
def handle_redo(goal):
    if not call_stack:
        return

    predicate_name = extract_predicate_name(goal)

    for i in range(len(call_stack) - 1, -1, -1):
        call_node_id, call_goal = call_stack[i]
        if extract_predicate_name(call_goal) == predicate_name:
            node_id = generate_node_id()
            tree.create_node(f"Redo: {goal}", node_id, parent=call_node_id)

            current_parent = call_node_id
            break



tree = Tree()
call_stack = [] 
node_counter = 0
current_parent = "root"

#Parse the trace file
trace_file = "Lab3.txt"
print(f"Parsing trace file: {trace_file}")
search_tree = parse_trace_file(trace_file)
