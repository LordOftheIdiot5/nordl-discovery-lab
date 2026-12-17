"""Tests for network primitives."""
import unittest
from network import Node, Edge, Network, props, proportional_injection_flows, network_to_layer_feature


def sample_feeder():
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
    return Network(nodes, edges, source="fixture", license="original")


class TestNetwork(unittest.TestCase):
    def test_components(self):
        net = sample_feeder()
        comps = net.connected_components()
        self.assertEqual(len(comps), 1)
        self.assertEqual(len(comps[0]), 4)

    def test_duplicate_node(self):
        with self.assertRaises(ValueError):
            Network(
                (Node("a", 0, 0), Node("a", 1, 1)),
                (),
                source="f",
                license="o",
            )

    def test_missing_endpoint(self):
        with self.assertRaises(ValueError):
            Network(
                (Node("a", 0, 0),),
                (Edge("e", "a", "missing"),),
                source="f",
                license="o",
            )

    def test_tree_flows(self):
        net = sample_feeder()
        injections = {"src": 30.0, "tx1": 0.0, "load_a": -10.0, "load_b": -20.0}
        flows = proportional_injection_flows(net, injections)
        self.assertAlmostEqual(flows["e1"], 30.0)
        self.assertAlmostEqual(flows["e2"], -10.0)  # toward load_a from tx: child subtree -10, direction from parent
        # parent of load_a is tx1; edge e2 is tx1->load_a so flow = subtree[load_a] = -10
        self.assertAlmostEqual(flows["e3"], -20.0)

    def test_cycle_rejected(self):
        nodes = (Node("a", 0, 0), Node("b", 1, 0), Node("c", 0, 1))
        edges = (Edge("e1", "a", "b"), Edge("e2", "b", "c"), Edge("e3", "c", "a"))
        net = Network(nodes, edges, source="f", license="o")
        with self.assertRaises(ValueError):
            proportional_injection_flows(net, {"a": 1, "b": 0, "c": -1})

    def test_unbalanced(self):
        net = sample_feeder()
        with self.assertRaises(ValueError):
            proportional_injection_flows(net, {"src": 10, "load_a": -1, "load_b": -1, "tx1": 0})

    def test_layer_feature(self):
        net = sample_feeder()
        flows = proportional_injection_flows(
            net, {"src": 30.0, "tx1": 0.0, "load_a": -10.0, "load_b": -20.0}
        )
        feat = network_to_layer_feature(net, flows)
        self.assertEqual(feat["geometry"]["type"], "network")
        self.assertEqual(len(feat["geometry"]["nodes"]), 4)
        self.assertIn("flow_demo", feat["geometry"]["edges"][0]["properties"])


if __name__ == "__main__":
    unittest.main()
