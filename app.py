from flask import Flask, request, render_template, jsonify
from nlp_engine import NLPEngine
from graph_db import GraphDB

app = Flask(__name__)

# Initialize singletons
nlp_engine = NLPEngine()
db = GraphDB()

@app.route("/", methods=["GET", "POST"])
def index():
    # Check DB status
    db_connected, db_msg = db.is_connected()
    
    if request.method == "POST":
        text = request.form.get("text")
        if text:
            if not db_connected:
                return jsonify({
                    "status": "error", 
                    "message": f"Database Connection Error: {db_msg}. Please check your environment variables."
                }), 500
                
            try:
                # 1. Clear old graph
                success, err = db.clear_database()
                if not success:
                    return jsonify({"status": "error", "message": f"DB Clear Error: {err}"}), 500
                
                # 2. Extract Data
                entities, relationships = nlp_engine.extract_data(text)
                
                # 3. Build Graph
                success, err = db.create_graph(entities, relationships)
                if not success:
                    return jsonify({"status": "error", "message": f"DB Creation Error: {err}"}), 500
                
                # 4. Return Data for Visualization
                graph_data, err = db.get_visualization_data()
                if err:
                    return jsonify({"status": "error", "message": f"Visualization Data Error: {err}"}), 500
                    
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
            
    return render_template("index.html", db_status={"connected": db_connected, "message": db_msg})

@app.route("/search", methods=["GET"])
def search():
    query = request.args.get("q")
    results = db.search_graph(query)
    return jsonify({"results": results})

if __name__ == "__main__":
    print("🚀 Knowledge Graph Builder Running...")
    app.run(debug=True, port=5000)
