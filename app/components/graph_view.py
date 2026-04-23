from pyvis.network import Network
import streamlit.components.v1 as components


def render_graph(graph_paths: list[dict]):
    if not graph_paths:
        return

    net = Network(height="420px", width="100%", directed=True, bgcolor="transparent")
    net.set_options("""{"physics": {"stabilization": {"iterations": 100}}}""")

    added_nodes = set()
    for path in graph_paths:
        s, t = path["source"], path["target"]
        if s not in added_nodes:
            net.add_node(s, label=s, color="#7F77DD", font={"color": "#ffffff"})
            added_nodes.add(s)
        if t not in added_nodes:
            net.add_node(t, label=t, color="#1D9E75", font={"color": "#ffffff"})
            added_nodes.add(t)
        label = " > ".join(path.get("predicates", []))
        net.add_edge(s, t, label=label, color="#888780")

    html = net.generate_html()
    components.html(html, height=440)
