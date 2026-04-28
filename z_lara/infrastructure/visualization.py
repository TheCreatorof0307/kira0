"""
Enhanced Visualization Engine Component
"""
import io
import base64
import networkx as nx
import matplotlib.pyplot as plt
import matplotlib
from typing import List, Dict, Any, Optional

# Use Agg backend for non-interactive server environments
matplotlib.use('Agg')

from z_lara.core.base import BaseEngine

class EnhancedVisualizationEngine(BaseEngine):
    """
    Generates visualizations (static images or data structures) for system data.
    """

    def __init__(self):
        super().__init__("EnhancedVisualizationEngine")

    def start(self) -> None:
        self.is_running = True
        self.log("INFO", "Vis Engine Ready.")

    def stop(self) -> None:
        self.is_running = False

    def get_status(self) -> dict:
        return {"backend": matplotlib.get_backend()}

    def generate_time_series(self, data: List[Dict[str, Any]], x_key: str, y_key: str, title: str) -> str:
        """
        Generate a line chart and return as base64 png.
        """
        if not data:
            return ""

        x = [d.get(x_key) for d in data]
        y = [d.get(y_key) for d in data]

        plt.figure(figsize=(10, 6))
        plt.plot(x, y, marker='o')
        plt.title(title)
        plt.xlabel(x_key)
        plt.ylabel(y_key)
        plt.grid(True)

        buf = io.BytesIO()
        plt.savefig(buf, format='png')
        plt.close()

        buf.seek(0)
        return base64.b64encode(buf.getvalue()).decode('utf-8')

    def generate_network_graph(self, nodes: List[str], edges: List[tuple]) -> str:
        """
        Visualize a network topology.
        """
        G = nx.Graph()
        G.add_nodes_from(nodes)
        G.add_edges_from(edges)

        plt.figure(figsize=(8, 8))
        pos = nx.spring_layout(G)
        nx.draw(G, pos, with_labels=True, node_color='skyblue', node_size=1500, edge_color='gray')

        buf = io.BytesIO()
        plt.savefig(buf, format='png')
        plt.close()

        buf.seek(0)
        return base64.b64encode(buf.getvalue()).decode('utf-8')

    def generate_dashboard_config(self, modality: str) -> Dict[str, Any]:
        """
        Return a JSON configuration for the frontend dashboard based on modality.
        """
        if modality == 'Business Intelligence':
            return {
                "layout": "grid",
                "widgets": [
                    {"type": "chart", "title": "Revenue", "size": "large"},
                    {"type": "kpi", "title": "Active Users", "size": "small"},
                    {"type": "table", "title": "Recent Transactions", "size": "medium"}
                ]
            }
        elif modality == 'Physics':
             return {
                "layout": "free",
                "widgets": [
                    {"type": "3d_viewer", "title": "Simulation", "size": "xlarge"},
                    {"type": "graph", "title": "Energy Output", "size": "medium"}
                ]
            }
        else:
            return {"layout": "default", "widgets": []}

if __name__ == "__main__":
    import unittest

    class TestVis(unittest.TestCase):
        def setUp(self):
            self.vis = EnhancedVisualizationEngine()

        def test_chart_generation(self):
            data = [{'t': 1, 'v': 10}, {'t': 2, 'v': 20}]
            b64 = self.vis.generate_time_series(data, 't', 'v', 'Test')
            self.assertTrue(len(b64) > 100)
            self.assertTrue(isinstance(b64, str))

        def test_dashboard_config(self):
            cfg = self.vis.generate_dashboard_config("Business Intelligence")
            self.assertEqual(cfg['layout'], 'grid')

    unittest.main()
