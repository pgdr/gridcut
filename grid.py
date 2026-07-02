import matplotlib.pyplot as plt
import networkx as nx
import numpy as np
from noise import pnoise2 as perlin
import sys

def create_graph(rows, columns, frequency=0.3):
    graph = nx.grid_2d_graph(rows, columns)
    pos = {
        node: np.array(
            [frequency * node[0], frequency * node[1]],
            dtype=float,
        )
        for node in graph.nodes
    }

    # Compute and store each edge's center and Perlin-noise weight.
    for u, v in graph.edges:
        center = 0.5 * (pos[u] + pos[v])
        weight = 10 * (1 + perlin(*center))

        graph.edges[u, v]["center"] = center
        graph.edges[u, v]["weight"] = weight

    edge_list = list(graph.edges)
    edge_weights = [graph.edges[edge]["weight"] for edge in edge_list]
    return graph, pos, edge_weights


def plot(graph, pos, edge_weights):
    figure, axis = plt.subplots(figsize=(9, 9))
    nx.draw_networkx_nodes(
        graph,
        pos,
        ax=axis,
        node_size=6,
        node_color="black",
    )

    edge_collection = nx.draw_networkx_edges(
        graph,
        pos,
        ax=axis,
        edgelist=list(graph.edges),
        edge_color=edge_weights,
        edge_cmap=plt.cm.coolwarm,
        edge_vmin=min(edge_weights),
        edge_vmax=max(edge_weights),
        width=2.0,
    )

    colorbar = figure.colorbar(edge_collection, ax=axis, shrink=0.8)
    colorbar.set_label("edge weight")

    axis.set_title(f"{N} x {N} grid")
    axis.set_aspect("equal")
    axis.set_axis_off()

    figure.tight_layout()
    plt.show()


def main(N, freq=None):
    if freq:
        graph, pos, edge_weights = create_graph(N, N, freq)
    else:
        graph, pos, edge_weights = create_graph(N, N)
    return graph, pos, edge_weights

if __name__ == "__main__":
    freq = None
    try:
        N = int(sys.argv[1])
    except:
        exit("usage: python grid.py N [freq]")
    if len(sys.argv) > 2:
        freq = float(sys.argv[2])
    graph, pos, edge_weights = main(N, freq)
    plot(graph, pos, edge_weights)
