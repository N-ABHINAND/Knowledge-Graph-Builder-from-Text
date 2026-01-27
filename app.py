from flask import Flask, request, render_template, jsonify
from nlp_engine import NLPEngine
from graph_db import GraphDB

app = Flask(__name__)

# Initialize singletons
nlp_engine = NLPEngine()
db = GraphDB()

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        text = request.form.get("text")
        if text:
            try:
                # 1. Clear old graph (optional, maybe user wants to append? Let's assume clear for this demo)
                db.clear_database()
                
                # 2. Extract Data
                entities, relationships = nlp_engine.extract_data(text)
                
                # 3. Build Graph
                db.create_graph(entities, relationships)
                
                # 4. Return Data for Visualization
                graph_data = db.get_visualization_data()
                return jsonify({
                    "status": "success", 
                    "nodes": len(entities), 
                    "rels": len(relationships),
                    "graph_data": graph_data
                })
            except Exception as e:
                print(f"ERROR: {e}")
                import traceback
                traceback.print_exc()
                return jsonify({"status": "error", "message": str(e)}), 500
            
    return render_template("index.html")

@app.route("/search", methods=["GET"])
def search():
    query = request.args.get("q")
    results = db.search_graph(query)
    return jsonify({"results": results})

if __name__ == "__main__":
    print("🚀 Knowledge Graph Builder Running...")
    app.run(debug=True, port=5000)
