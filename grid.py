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

    graph.add_nodes_from(["S", "T"])

    middle_y = frequency * (columns - 1) / 2
    pos["S"] = np.array([-frequency, middle_y])
    pos["T"] = np.array([frequency * rows, middle_y])

    left_vertices = [(0, j) for j in range(columns)]
    right_vertices = [(rows - 1, j) for j in range(columns)]

    graph.add_edges_from(("S", vertex) for vertex in left_vertices)
    graph.add_edges_from((vertex, "T") for vertex in right_vertices)

    for u, v in graph.edges:
        center = 0.5 * (pos[u] + pos[v])
        weight = 10 * (1 + perlin(*center))

        graph.edges[u, v]["center"] = center
        graph.edges[u, v]["weight"] = weight

    edge_weights = [
        graph.edges[u, v]["weight"] for u, v in graph.edges
    ]

    return graph, pos, edge_weights


def plot(graph, pos, edge_weights, cut):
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

    # Centers c_e of the cut edges.
    cut_centers = np.array(
        [graph.edges[u, v]["center"] for u, v in cut]
    )

    if len(cut_centers) > 0:
        axis.scatter(
            cut_centers[:, 0],
            cut_centers[:, 1],
            s=80,
            facecolors="none",
            edgecolors="lime",
            linewidths=2.5,
            zorder=10,
            label="minimum cut",
        )

        axis.legend()

    colorbar = figure.colorbar(edge_collection, ax=axis, shrink=0.8)
    colorbar.set_label("edge weight")

    axis.set_title(f"{N} x {N} grid")
    axis.set_aspect("equal")
    axis.set_axis_off()

    figure.tight_layout()
    plt.show()


def main(N, freq=None):
    if freq is not None:
        graph, pos, edge_weights = create_graph(N, N, freq)
    else:
        graph, pos, edge_weights = create_graph(N, N)
    cut_value, partition = nx.minimum_cut(
        graph,
        "S",
        "T",
        capacity="weight",
    )
    source_side, target_side = partition
    cut_edges = [
        (u, v)
        for u in source_side
        for v in graph.neighbors(u)
        if v in target_side
    ]
    return graph, pos, edge_weights, cut_edges


if __name__ == "__main__":
    freq = None
    try:
        N = int(sys.argv[1])
    except:
        exit("usage: python grid.py N [freq]")
    if len(sys.argv) > 2:
        freq = float(sys.argv[2])
    graph, pos, edge_weights, cut = main(N, freq)
    plot(graph, pos, edge_weights, cut)
