"""Build a synthetic energy overlay from Network primitives.

Usage (from repo root):
    python shared/geoengine/demo_energy.py /tmp/nordl-energy-demo

Writes layer.json (nordl.layer.v0). Research demo only — not operational advice.
"""
from __future__ import annotations

import json
from pathlib import Path

from network import (
    Edge,
    Network,
    Node,
    network_to_layer_feature,
    props,
    proportional_injection_flows,
)


def build_feeder():
    nodes = (
        Node("src", 0.0, 0.0, "source", props()),
        Node("tx1", 50.0, 0.0, "transformer", props(rating_kva=500)),
        Node("load_a", 100.0, 20.0, "load", props()),
        Node("load_b", 100.0, -20.0, "load", props()),
    )
    edges = (
        Edge("e1", "src", "tx1", props(voltage_kv=11)),
        Edge("e2", "tx1", "load_a", props(voltage_kv=11)),
        Edge("e3", "tx1", "load_b", props(voltage_kv=11)),
    )
    return Network(nodes, edges, source="synthetic demo", license="original")


def build_document(network, flows):
    node_map = network.node_map()
    line_features = []
    for e in network.edges:
        a, b = node_map[e.from_id], node_map[e.to_id]
        line_features.append({
            "id": e.id,
            "geometry": {
                "type": "line",
                "coordinates": [[a.x, a.y], [b.x, b.y]],
            },
            "properties": {
                **dict(e.properties),
                "flow_demo": flows.get(e.id),
                "flow_note": "synthetic tree allocation only",
            },
            "source": network.source,
            "license": network.license,
        })

    point_features = []
    for n in network.nodes:
        point_features.append({
            "id": n.id,
            "geometry": {"type": "point", "coordinates": [n.x, n.y]},
            "properties": {
                "label": n.id,
                "kind": n.kind,
                **dict(n.properties),
            },
            "source": network.source,
            "license": network.license,
        })

    return {
        "schema": "nordl.layer.v0",
        "id": "demo-energy-v0",
        "title": "Synthetic distribution feeder demo",
        "domain": {
            "kind": "local_metric",
            "unit": "m",
            "axis": "x_east_y_north",
            "crs": None,
            "origin_note": "Synthetic local domain from demo_energy.py",
        },
        "source": network.source,
        "license": network.license,
        "layers": [
            {
                "id": "feeders",
                "title": "11 kV feeders",
                "type": "line",
                "source": network.source,
                "license": network.license,
                "style_hint": {"color": "#e67e22", "width": 3},
                "features": line_features,
            },
            {
                "id": "equipment",
                "title": "Transformers and loads",
                "type": "point",
                "source": network.source,
                "license": network.license,
                "style_hint": {"color": "#2980b9"},
                "features": point_features,
            },
            {
                "id": "connectivity",
                "title": "Demo network graph",
                "type": "network",
                "source": network.source,
                "license": network.license,
                "features": [network_to_layer_feature(network, flows)],
            },
        ],
    }


def run(destination: str):
    out = Path(destination)
    out.mkdir(parents=True, exist_ok=True)
    network = build_feeder()
    injections = {"src": 30.0, "tx1": 0.0, "load_a": -10.0, "load_b": -20.0}
    flows = proportional_injection_flows(network, injections)
    doc = build_document(network, flows)
    path = out / "layer.json"
    path.write_text(json.dumps(doc, indent=2), encoding="utf-8")
    summary = {
        "nodes": len(network.nodes),
        "edges": len(network.edges),
        "flows": flows,
        "layer": str(path),
    }
    (out / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


if __name__ == "__main__":
    import sys

    dest = sys.argv[1] if len(sys.argv) > 1 else "/tmp/nordl-energy-demo"
    print(json.dumps(run(dest), indent=2))
