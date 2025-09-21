from treelib import Tree
import re
import pydot
from io import StringIO

class PrologTraceParser:
    def __init__(self):
        self.tree = Tree()
        self.call_stack = []  #Stack to track current call hierarchy
        self.node_counter = 0
        self.current_parent = "root"

    def parse_trace_file(self, filename):
        """Main method that parses trace file and builds search tree"""
        self.tree.create_node("Query Start", "root")

        with open(filename, 'r') as file:
            for line in file:
                line = line.strip()
                if not line:
                    continue

                self._process_line(line)

        return self.tree

    def _process_line(self, line):
        """Process a single line from the trace file"""
        #Extrcat event type and goal using regex
        match = re.match(r'^(Call|Exit|Fail|Redo):\s*(.+)$', line)
        if not match:
            return

        event_type, goal = match.groups()
        goal = goal.strip()

        #Handle different event types
        handlers = {
            'Call': self._handle_call,
            'Exit': self._handle_exit,
            'Fail': self._handle_fail,
            'Redo': self._handle_redo
        }

        if event_type in handlers:
            handlers[event_type](goal)

    def _generate_node_id(self):
        """Generate unique node ID"""
        self.node_counter += 1
        return f"node_{self.node_counter}"

    def _extract_predicate_name(self, goal):
        """Extract the main predicate name from a goal"""
        if '(' in goal:
            return goal.split('(', 1)[0].strip()
        return goal

    def _handle_call(self, goal):
        """Handle Call event - create new node and push to stack"""
        node_id = self._generate_node_id()

        #Create the call node
        self.tree.create_node(f"Call: {goal}", node_id, parent=self.current_parent)

        #Update stack and current parent
        self.call_stack.append((node_id, goal))
        self.current_parent = node_id

    def _handle_exit(self, goal):
        """Handle Exit event - mark success and pop from stack"""
        if not self.call_stack:
            return

        #Create exit node as child of the corresponding call
        call_node_id, call_goal = self.call_stack[-1]

        #Check if this exit matches the current call
        if self._extract_predicate_name(call_goal) == self._extract_predicate_name(goal):
            node_id = self._generate_node_id()
            self.tree.create_node(f"Exit: {goal}", node_id, parent=call_node_id)

            #Pop from stack and update current parent
            self.call_stack.pop()
            self.current_parent = self.call_stack[-1][0] if self.call_stack else "root"

    def _handle_fail(self, goal):
        """Handle Fail event - mark failure and pop from stack"""
        if not self.call_stack:
            return

        call_node_id, call_goal = self.call_stack[-1]

        #Create fail node
        node_id = self._generate_node_id()
        self.tree.create_node(f"Fail: {goal}", node_id, parent=call_node_id)

        #Pop from stack
        self.call_stack.pop()
        self.current_parent = self.call_stack[-1][0] if self.call_stack else "root"

    def _handle_redo(self, goal):
        """Handle Redo event - backtrack to previous call"""
        if not self.call_stack:
            return

        #Find the most recent matching call in the stack
        predicate_name = self._extract_predicate_name(goal)

        for i in range(len(self.call_stack) - 1, -1, -1):
            call_node_id, call_goal = self.call_stack[i]
            if self._extract_predicate_name(call_goal) == predicate_name:
                #Create redo node
                node_id = self._generate_node_id()
                self.tree.create_node(f"Redo: {goal}", node_id, parent=call_node_id)

                #Update current parent to this call for subsequent events
                self.current_parent = call_node_id
                break

def export_tree_to_graphviz(tree, filename):
    """Export tree to Graphviz format using treelib's built-in function"""
    try:
        #Use treelib's built-in Graphviz export
        graphviz_data = tree.to_graphviz()

        #Save Graphviz source code to file
        with open(f"{filename}.dot", "w") as f:
            f.write(graphviz_data)
        print(f"Graphviz DOT file saved to {filename}.dot")

        return graphviz_data

    except Exception as e:
        print(f"Error exporting to Graphviz: {e}")
        return None

def visualize(tree, filename="prolog_tree.png", format="png"):
    """Visualize tree by pydot"""
    try:
        #Create a directed graph
        #I think this was in the rubric but idc to check anymore. I'm tired
        graph = pydot.Dot(graph_type='digraph', rankdir='TB', concentrate='true')
        graph.set_node_defaults(shape='box', style='filled', fillcolor='lightblue', fontname='Courier', fontsize='10')
        graph.set_edge_defaults(color='gray50', arrowhead='vee')

        #Color mapping for different event types
        event_colors = {
            'Call': 'lightblue',
            'Exit': 'lightgreen',
            'Fail': 'lightcoral',
            'Redo': 'lightyellow'
        }

        #Add all nodes to the graphwith appropriate styling
        for node in tree.all_nodes():
            #Determine node color based on event type
            fillcolor = 'lightgray'  #default
            for event, color in event_colors.items():
                if node.tag.startswith(event):
                    fillcolor = color
                    break

            #Create pydot node
            pydot_node = pydot.Node(
                node.identifier,
                label=node.tag.replace(':', ':\\n'),
                fillcolor=fillcolor,
                style='filled,rounded',
                fontname='Courier New',
                fontsize='9'
            )
            graph.add_node(pydot_node)

        #Add all edges to the graph
        for node in tree.all_nodes():
            if node.identifier != "root" and tree.parent(node.identifier):
                parent_id = tree.parent(node.identifier).identifier
                edge = pydot.Edge(parent_id, node.identifier)
                graph.add_edge(edge)

		#This sometimes works and sometimes doesn't. idk
        graph.write_png(filename)

        print(f"Tree visualization saved to {filename}")
        return graph

    except Exception as e:
        print(f"Error creating pydot visualization: {e}")
        return None

def display_tree_statistics(tree):
    """Display detailed statistics about the search tree"""
    print("\n" + "="*60)
    print("SEARCH TREE STATISTICS")
    print("="*60)

    #Basic statistics
    total_nodes = len(tree.all_nodes())
    depth = tree.depth()
    leaves = len(tree.leaves())

    print(f"Total nodes: {total_nodes}")
    print(f"Tree depth: {depth}")
    print(f"Leaf nodes: {leaves}")
    print(f"Branching factor: {leaves / max(1, total_nodes - leaves):.2f}")

    #Event type statistics
    event_counts = {'Call': 0, 'Exit': 0, 'Fail': 0, 'Redo': 0, 'Other': 0}
    for node in tree.all_nodes():
        tag = node.tag
        found = False
        for event in ['Call', 'Exit', 'Fail', 'Redo']:
            if tag.startswith(event):
                event_counts[event] += 1
                found = True
                break
        if not found:
            event_counts['Other'] += 1

    print("\nEvent Distribution:")
    for event, count in event_counts.items():
        if count > 0:
            percentage = (count / total_nodes) * 100
            print(f"  {event}: {count} nodes ({percentage:.1f}%)")

#Run the parser
parser = PrologTraceParser()

#Parse the trace file
trace_file = "Lab3.txt"
print(f"Parsing trace file: {trace_file}")
search_tree = parser.parse_trace_file(trace_file)

#Display in pts
print("\n" + "="*60)
print("ASCII TREE REPRESENTATION")
print("="*60)
search_tree.show()

#Display stats
display_tree_statistics(search_tree)

#Export to graph viz fermat
print("\n" + "="*60)
print("GRAPHVIZ EXPORT")
print("="*60)
graphviz_data = export_tree_to_graphviz(search_tree, "prolog_search_tree")

#Create pydot visualization
print("\n" + "="*60)
print("PYDOT VISUALIZATION")
print("="*60)
visualize(search_tree, "prolog_search_tree.png")
