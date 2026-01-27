import streamlit as st
import streamlit.components.v1 as components
import json
from nlp_engine import NLPEngine
from graph_db import GraphDB

# --- Page Config ---
st.set_page_config(page_title="InsightGraph | Knowledge Builder", layout="wide", initial_sidebar_state="expanded")

# --- Styling ---
st.markdown("""
<style>
    .main {
        background-color: #0f172a;
        color: #f8fafc;
    }
    .stTextArea textarea {
        background-color: #1e293b !important;
        color: #f8fafc !important;
        border: 1px solid #334155 !important;
    }
    .stButton button {
        background: linear-gradient(90deg, #6366f1, #0ea5e9);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.5rem 1rem;
        font-weight: 600;
        width: 100%;
    }
    .stButton button:hover {
        filter: brightness(1.1);
        transform: translateY(-1px);
    }
    .css-1d391kg {
        background-color: #0f172a;
    }
    h1, h2, h3 {
        color: #60a5fa !important;
    }
</style>
""", unsafe_allow_html=True)

# --- Initialize Singletons ---
@st.cache_resource
def get_nlp_engine():
    return NLPEngine()

@st.cache_resource
def get_db():
    return GraphDB()

nlp_engine = get_nlp_engine()
db = get_db()

# --- Sidebar ---
with st.sidebar:
    st.title("🚀 InsightGraph")
    st.markdown("### Knowledge Source")
    input_text = st.text_area("Enter text to analyze...", height=200, placeholder="Paste your text here...")
    
    col1, col2 = st.columns(2)
    extract_btn = st.button("Extract Knowledge", type="primary")
    clear_btn = st.button("Clear Graph")

    st.divider()
    st.markdown("### Visual Search")
    search_query = st.text_input("Find entity...", placeholder="Search...")
    if search_query:
        results = db.search_graph(search_query)
        for res in results:
            st.caption(f"🔍 {res}")

# --- Logic ---
if clear_btn:
    db.clear_database()
    st.success("Graph cleared!")
    st.rerun()

graph_data = {"nodes": [], "edges": []}
stats = {"nodes": 0, "rels": 0}

if extract_btn and input_text:
    with st.spinner("Processing Knowledge Graph..."):
        try:
            # 1. Clear and Extract
            db.clear_database()
            entities, relationships = nlp_engine.extract_data(input_text)
            
            # 2. Build Graph
            db.create_graph(entities, relationships)
            
            # 3. Get Preview Data
            graph_data = db.get_visualization_data()
            stats["nodes"] = len(entities)
            stats["rels"] = len(relationships)
            
            st.session_state.graph_data = graph_data
            st.session_state.stats = stats
        except Exception as e:
            st.error(f"Extraction Error: {e}")

# Use session state to persist graph between interactions
if 'graph_data' not in st.session_state:
    st.session_state.graph_data = {"nodes": [], "edges": []}
if 'stats' not in st.session_state:
    st.session_state.stats = {"nodes": 0, "rels": 0}

# --- Main Layout ---
col_stats1, col_stats2 = st.columns(2)
with col_stats1:
    st.metric("Entities", st.session_state.stats["nodes"])
with col_stats2:
    st.metric("Relations", st.session_state.stats["rels"])

# --- Graph Visualization (Embedded HTML) ---
html_template = f"""
<!DOCTYPE html>
<html>
<head>
    <script type="text/javascript" src="https://unpkg.com/vis-network/standalone/umd/vis-network.min.js"></script>
    <style>
        #mynetwork {{
            width: 100%;
            height: 600px;
            background-color: #0f172a;
            border-radius: 12px;
            border: 1px solid #334155;
        }}
    </style>
</head>
<body>
    <div id="mynetwork"></div>
    <script type="text/javascript">
        var data = {json.dumps(st.session_state.graph_data)};
        
        var nodes = new vis.DataSet(data.nodes.map(n => {{
            const colors = {{ person: '#f87171', org: '#60a5fa', gpe: '#4ade80', loc: '#4ade80', location: '#4ade80', role: '#fbbf24' }};
            const g = (n.group || 'unknown').toLowerCase();
            return {{ 
                ...n, 
                color: {{ background: colors[g] || '#94a3b8', border: '#fff' }},
                shape: 'dot',
                size: 22,
                font: {{ color: '#fff', size: 13 }}
            }};
        }}));
        
        var edges = new vis.DataSet(data.edges.map(e => {{
            return {{
                ...e,
                width: 1.5,
                color: {{ color: 'rgba(255,255,255,0.15)', highlight: '#6366f1' }},
                arrows: {{ to: {{ enabled: true, scaleFactor: 0.5 }} }},
                smooth: {{ type: 'continuous' }},
                font: {{ size: 9, color: '#94a3b8', strokeWidth: 0, align: 'top' }}
            }};
        }}));

        var container = document.getElementById('mynetwork');
        var visData = {{ nodes: nodes, edges: edges }};
        var options = {{
            physics: {{ stabilization: true, barnesHut: {{ gravitationalConstant: -2000, centralGravity: 0.3, springLength: 95 }} }},
            interaction: {{ hover: true }}
        }};
        var network = new vis.Network(container, visData, options);
    </script>
</body>
</html>
"""

components.html(html_template, height=650)

st.markdown("---")
st.caption("Powered by SpaCy & Neo4j | Knowledge Graph Builder")
