"""Simple network graph for map layers (power, pipes, routes).

Research / demo only. Not a power-system study tool and not operational advice.
Does not invent missing impedances or loads — required attributes must be present
for calculations that need them.
"""
from dataclasses import dataclass
from math import isfinite


@dataclass(frozen=True)
class Node:
    id: str
    x: float
    y: float
    kind: str = "bus"  # source | load | bus | transformer | other
    properties: tuple = ()  # sorted (key, value) pairs for hashability

    def __post_init__(self):
        if not self.id.strip():
            raise ValueError("empty node id")
        if not (isfinite(self.x) and isfinite(self.y)):
            raise ValueError("nonfinite node coordinates")


@dataclass(frozen=True)
class Edge:
    id: str
    from_id: str
    to_id: str
    properties: tuple = ()

    def __post_init__(self):
        if not self.id.strip():
            raise ValueError("empty edge id")
        if not self.from_id.strip() or not self.to_id.strip():
            raise ValueError("empty edge endpoint")
        if self.from_id == self.to_id:
            raise ValueError("self-loop not allowed")


@dataclass(frozen=True)
class Network:
    nodes: tuple  # Node
    edges: tuple  # Edge
    source: str = "synthetic"
    license: str = "original"

    def __post_init__(self):
        if not self.nodes:
            raise ValueError("empty network")
        ids = [n.id for n in self.nodes]
        if len(ids) != len(set(ids)):
            raise ValueError("duplicate node id")
        index = {n.id: n for n in self.nodes}
        edge_ids = []
        for e in self.edges:
            if e.from_id not in index or e.to_id not in index:
                raise ValueError(f"edge {e.id} references missing node")
            edge_ids.append(e.id)
        if len(edge_ids) != len(set(edge_ids)):
            raise ValueError("duplicate edge id")
        if not self.source.strip() or not self.license.strip():
            raise ValueError("missing provenance")

    def node_map(self):
        return {n.id: n for n in self.nodes}

    def adjacency(self):
        """Undirected adjacency: id -> frozenset of neighbour ids."""
        adj = {n.id: set() for n in self.nodes}
        for e in self.edges:
            adj[e.from_id].add(e.to_id)
            adj[e.to_id].add(e.from_id)
        return {k: frozenset(v) for k, v in adj.items()}

    def connected_components(self):
        adj = self.adjacency()
        seen = set()
        components = []
        for n in self.nodes:
            if n.id in seen:
                continue
            stack = [n.id]
            comp = []
            while stack:
                u = stack.pop()
                if u in seen:
                    continue
                seen.add(u)
                comp.append(u)
                stack.extend(adj[u] - seen)
            components.append(frozenset(comp))
        return tuple(components)

    def edge_prop(self, edge, key, default=None):
        for k, v in edge.properties:
            if k == key:
                return v
        return default


def props(**kwargs):
    """Build a sorted tuple of property pairs."""
    return tuple(sorted((str(k), kwargs[k]) for k in kwargs))


def proportional_injection_flows(network, injections):
    """Very rough demo allocation on a *tree* component.

    injections: dict node_id -> float (positive = generation, negative = load).
    Sum of injections on each connected component must be ~0.

    For each tree-shaped component, returns edge_id -> flow in the Edge
    from→to direction. Convention: positive flow follows the edge orientation.
    Flow parent→child equals -subtree_injection(child) so a downstream load
    of -10 yields +10 toward the load when the edge points that way.

    Raises if a component has a cycle or unbalanced injections.
    Not Kirchhoff load-flow; synthetic illustration only.
    """
    if not injections:
        raise ValueError("injections required")
    for nid, val in injections.items():
        if nid not in network.node_map():
            raise ValueError(f"unknown node {nid}")
        if not isfinite(val):
            raise ValueError("nonfinite injection")

    adj_edges = {n.id: [] for n in network.nodes}
    for e in network.edges:
        adj_edges[e.from_id].append(e)
        adj_edges[e.to_id].append(e)

    flows = {}
    for comp in network.connected_components():
        if len(comp) == 1 and not any(
            e.from_id in comp and e.to_id in comp for e in network.edges
        ):
            s = sum(injections.get(n, 0.0) for n in comp)
            if abs(s) > 1e-9:
                raise ValueError("unbalanced singleton injection")
            continue

        comp_edges = [e for e in network.edges if e.from_id in comp and e.to_id in comp]
        if len(comp_edges) != len(comp) - 1:
            raise ValueError("proportional_injection_flows requires a tree component")

        total = sum(injections.get(n, 0.0) for n in comp)
        if abs(total) > 1e-6:
            raise ValueError("injections must sum to ~0 on each component")

        children = {n: [] for n in comp}
        parent = {}
        root = next(
            (n.id for n in network.nodes if n.id in comp and n.kind == "source"),
            next(iter(comp)),
        )
        stack = [root]
        parent[root] = None
        order = []
        while stack:
            u = stack.pop()
            order.append(u)
            for e in adj_edges[u]:
                v = e.to_id if e.from_id == u else e.from_id
                if v in comp and v not in parent:
                    parent[v] = u
                    children[u].append(v)
                    stack.append(v)

        subtree = {n: injections.get(n, 0.0) for n in comp}
        for u in reversed(order):
            for c in children[u]:
                subtree[u] += subtree[c]

        for e in comp_edges:
            a, b = e.from_id, e.to_id
            # parent→child physical supply flow = -subtree[child]
            if parent.get(b) == a:
                flows[e.id] = -subtree[b]
            elif parent.get(a) == b:
                flows[e.id] = subtree[a]
            else:
                raise ValueError("internal tree orientation error")

    return flows


def network_to_layer_feature(network, flows=None):
    """Serialize a Network to a nordl.layer.v0-style network feature dict."""
    nodes = []
    for n in network.nodes:
        nodes.append({
            "id": n.id,
            "coordinates": [n.x, n.y],
            "kind": n.kind,
            "properties": dict(n.properties),
        })
    edges = []
    for e in network.edges:
        edge_props = dict(e.properties)
        if flows and e.id in flows:
            edge_props = dict(edge_props)
            edge_props["flow_demo"] = flows[e.id]
            edge_props["flow_note"] = "synthetic tree allocation only"
        edges.append({
            "id": e.id,
            "from": e.from_id,
            "to": e.to_id,
            "properties": edge_props,
        })
    return {
        "id": "network",
        "geometry": {"type": "network", "nodes": nodes, "edges": edges},
        "properties": {"purpose": "demo connectivity / illustration"},
        "source": network.source,
        "license": network.license,
    }
