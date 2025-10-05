# ui.py

import streamlit as st
import random
import time
import matplotlib.pyplot as plt
import networkx as nx
from sorting_visualizer import bubble_sort, insertion_sort, selection_sort, merge_sort, quick_sort
from graph_visualizer import create_sample_graph, dfs, bfs, dijkstra

def render_ui():
    st.set_page_config(layout="wide")
    st.title("📊 Algorithm Visualizer")

    # --- Main Menu Sidebar ---
    st.sidebar.title("Controls")
    app_mode = st.sidebar.selectbox("Choose a visualizer:",
                                    ["Sorting Algorithms", "Graph Algorithms"])

    # --- Sorting Algorithm UI ---
    if app_mode == "Sorting Algorithms":
        st.header("Sorting Algorithm Visualizer")
        
        algo_choice = st.sidebar.selectbox(
            "Select Algorithm",
            ("Bubble Sort", "Insertion Sort", "Selection Sort", "Merge Sort", "Quick Sort")
        )

        array_size = st.sidebar.slider("Array Size", 5, 50, 20) # Reduced max size for better label visibility
        speed_in_ms = st.sidebar.slider("Visualization Speed (ms)", 10, 1000, 50)
        speed_in_s = speed_in_ms / 1000.0

        if 'array' not in st.session_state or len(st.session_state.array) != array_size or st.sidebar.button("Generate New Array"):
            st.session_state.array = [random.randint(1, 100) for _ in range(array_size)]

        st.write(f"**Current Array:** {st.session_state.array}")

        if st.sidebar.button("Sort", key="sort"):
            algo_map = {
                "Bubble Sort": bubble_sort, "Insertion Sort": insertion_sort,
                "Selection Sort": selection_sort, "Merge Sort": merge_sort,
                "Quick Sort": quick_sort,
            }
            
            generator_func = algo_map[algo_choice]
            generator = generator_func(st.session_state.array.copy())

            fig, ax = plt.subplots(figsize=(10, 6))
            plot_placeholder = st.empty()
            
            st.warning("Visualization in progress...")

            for arr_state, colors, highlights in generator:
                ax.clear()
                ax.set_title(algo_choice)
                ax.set_xticks([])
                ax.set_yticks([])

                bars = ax.bar(range(len(arr_state)), arr_state, color='skyblue', width=0.8)
                ax.bar_label(bars) # <-- ADD THIS LINE to show numbers during animation

                for i, bar in enumerate(bars):
                    if i in highlights: bar.set_color(highlights[i])
                    if i in colors: bar.set_color(colors[i])
                
                # Adjust y-limit to make space for labels
                ax.set_xlim(0, len(arr_state))
                ax.set_ylim(0, int(1.2 * max(arr_state)))
                
                plot_placeholder.pyplot(fig)
                time.sleep(speed_in_s)
            
            # Final sorted array plot
            ax.clear()
            ax.set_title(f"{algo_choice} - Complete!")
            ax.set_xticks([])
            ax.set_yticks([])
            bars = ax.bar(range(len(st.session_state.array)), st.session_state.array, color='springgreen', width=0.8)
            ax.bar_label(bars) # <-- ADD THIS LINE to show numbers on the final plot
            ax.set_ylim(0, int(1.2 * max(st.session_state.array)))


            plot_placeholder.pyplot(fig)
            plt.close(fig)
            st.success("Sorting complete!")

    # --- Graph Algorithm UI ---
    elif app_mode == "Graph Algorithms":
        st.header("Graph Traversal Visualizer")
        
        graph_algo_choice = st.sidebar.selectbox("Select Algorithm", ("DFS", "BFS", "Dijkstra"))
        speed_in_ms = st.sidebar.slider("Visualization Speed (ms)", 100, 2000, 1000)
        speed_in_s = speed_in_ms / 1000.0

        G = create_sample_graph()
        pos = nx.spring_layout(G, seed=42)
        
        nodes = list(G.nodes())
        start_node = st.sidebar.selectbox("Start Node", nodes, index=0)
        end_node = None
        if graph_algo_choice == "Dijkstra":
            end_node = st.sidebar.selectbox("End Node", nodes, index=len(nodes)-1)
            
        st.write("This is a sample graph for demonstration.")
        
        if st.sidebar.button("Visualize", key="visualize_graph"):
            graph_algo_map = {"DFS": dfs, "BFS": bfs, "Dijkstra": dijkstra}
            
            generator_func = graph_algo_map[graph_algo_choice]
            generator = generator_func(G, start_node, end_node) if end_node else generator_func(G, start_node)
            
            fig, ax = plt.subplots(figsize=(12, 8))
            plot_placeholder = st.empty()
            st.warning("Visualization in progress...")

            for current_node, data, path_or_visited in generator:
                ax.clear()
                
                node_colors = {node: 'gray' for node in G.nodes()}
                if graph_algo_choice == "Dijkstra":
                    visited = [node for node, dist in data.items() if dist != float('inf')]
                    for node in visited: node_colors[node] = 'lightblue'
                    if path_or_visited:
                        for node in path_or_visited: node_colors[node] = 'springgreen'
                else:
                    for node in data: node_colors[node] = 'lightblue'

                node_colors[current_node] = 'tomato'
                
                colors = [node_colors.get(node) for node in G.nodes()]
                
                nx.draw(G, pos, with_labels=True, node_color=colors, node_size=800, font_size=12, font_weight='bold', ax=ax)
                if graph_algo_choice == "Dijkstra":
                    edge_labels = nx.get_edge_attributes(G, 'weight')
                    nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels, ax=ax)

                ax.set_title(f"{graph_algo_choice} - Current Node: {current_node}")
                plot_placeholder.pyplot(fig)
                time.sleep(speed_in_s)
                
            plt.close(fig)
            st.success("Visualization complete!")
        else:
            fig, ax = plt.subplots(figsize=(12, 8))
            nx.draw(G, pos, with_labels=True, node_color='skyblue', node_size=700, font_weight='bold', ax=ax)
            edge_labels = nx.get_edge_attributes(G, 'weight')
            if edge_labels:
                nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels, ax=ax)
            st.pyplot(fig)