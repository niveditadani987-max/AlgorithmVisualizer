# graph_visualizer.py

import networkx as nx
import matplotlib.pyplot as plt
import matplotlib.animation as animation
import heapq

# --- Graph Creation ---

def create_sample_graph():
    G = nx.DiGraph()
    edges = [
        ('A', 'B', 7), ('A', 'D', 5), ('B', 'C', 8), ('B', 'D', 9),
        ('B', 'E', 7), ('C', 'E', 5), ('D', 'E', 15), ('D', 'F', 6),
        ('E', 'F', 8), ('E', 'G', 9), ('F', 'G', 11)
    ]
    for u, v, w in edges:
        G.add_edge(u, v, weight=w)
    return G

# --- Graph Algorithms (as Generators) ---

def dfs(graph, start_node):
    visited = set()
    stack = [start_node]
    while stack:
        node = stack.pop()
        if node not in visited:
            visited.add(node)
            yield node, list(visited), [] # Current, visited, path
            for neighbor in reversed(list(graph.neighbors(node))):
                if neighbor not in visited:
                    stack.append(neighbor)

def bfs(graph, start_node):
    visited = set()
    queue = [start_node]
    visited.add(start_node)
    while queue:
        node = queue.pop(0)
        yield node, list(visited), [] # Current, visited, path
        for neighbor in graph.neighbors(node):
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append(neighbor)

def dijkstra(graph, start_node, end_node):
    distances = {node: float('inf') for node in graph.nodes()}
    distances[start_node] = 0
    priority_queue = [(0, start_node)]
    previous_nodes = {node: None for node in graph.nodes()}
    
    while priority_queue:
        current_distance, current_node = heapq.heappop(priority_queue)

        if current_distance > distances[current_node]:
            continue

        yield current_node, distances, previous_nodes # Yield state

        if current_node == end_node:
            break

        for neighbor in graph.neighbors(current_node):
            weight = graph[current_node][neighbor].get('weight', 1)
            distance = current_distance + weight
            if distance < distances[neighbor]:
                distances[neighbor] = distance
                previous_nodes[neighbor] = current_node
                heapq.heappush(priority_queue, (distance, neighbor))

    # Reconstruct path after loop
    path = []
    node = end_node
    while node is not None:
        path.append(node)
        node = previous_nodes.get(node)
    path.reverse()
    yield end_node, distances, path # Final state with path

# Note: A*, Bellman-Ford are more complex. Let's start with these three for simplicity.
# You can add them later following a similar generator pattern.

# --- Visualization Function ---

def visualize_graph_algorithm(graph, algorithm_generator, start_node, end_node=None):
    pos = nx.spring_layout(graph, seed=42)
    fig, ax = plt.subplots(figsize=(12, 8))
    
    frames = list(algorithm_generator(graph, start_node, end_node)) if end_node else list(algorithm_generator(graph, start_node))
    
    def update(frame_data):
        ax.clear()
        
        current_node, data, path_or_visited = frame_data
        
        node_colors = {}
        # Logic for Dijkstra
        if isinstance(data, dict): 
            visited = [node for node, dist in data.items() if dist != float('inf')]
            path = path_or_visited
            for node in graph.nodes():
                if node in visited:
                    node_colors[node] = 'lightblue'
                else:
                    node_colors[node] = 'gray'
            if path:
                for node in path:
                    node_colors[node] = 'springgreen'
            node_colors[current_node] = 'tomato'
            
        # Logic for DFS/BFS
        else:
            visited = data
            for node in graph.nodes():
                if node in visited:
                    node_colors[node] = 'lightblue'
                else:
                    node_colors[node] = 'gray'
            node_colors[current_node] = 'tomato'
            
        colors = [node_colors.get(node, 'gray') for node in graph.nodes()]

        # Draw Graph
        nx.draw(graph, pos, with_labels=True, node_color=colors, node_size=800, font_size=12, font_weight='bold', ax=ax)
        
        # Draw edge weights for weighted graphs
        if isinstance(data, dict):
            edge_labels = nx.get_edge_attributes(graph, 'weight')
            nx.draw_networkx_edge_labels(graph, pos, edge_labels=edge_labels, ax=ax)

        ax.set_title(f"{algorithm_generator.__name__.upper()} - Current: {current_node}")

    ani = animation.FuncAnimation(fig, update, frames=frames, repeat=False, interval=1000)
    return ani