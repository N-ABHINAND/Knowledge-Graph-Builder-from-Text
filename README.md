# InsightGraph: Intelligent Knowledge Graph Builder

InsightGraph is a powerful tool designed to transform unstructured text into interactive, structured knowledge graphs. Using advanced NLP techniques, it identifies entities (People, Organizations, Locations, Roles) and extracts the complex relationships between them.

## 📁 Project Structure

```
CLAYSYS PRO/
├── app.py                  # Flask web application server
├── nlp_engine.py          # NLP extraction engine with SpaCy
├── graph_db.py            # Neo4j database interface
├── requirements.txt       # Python dependencies
├── .env                   # Environment configuration
├── .gitignore            # Git ignore rules
├── README.md             # Project documentation
└── templates/
    └── index.html        # Frontend UI with 2D/3D visualization
```

## 🚀 Features & Advantages

### Advanced Entity Recognition
- **PERSON** (e.g., Satya Nadella) - 🔴 Red
- **ORG** (e.g., Microsoft) - 🔵 Blue
- **GPE/LOC** (e.g., London, New York) - 🟢 Green
- **ROLE** (e.g., CEO, Senior Developer) - 🟡 Yellow

### Intelligent Relationship Extraction
- Extracts explicit relations (WORKS_AT, LOCATED_IN, OWNS, LEADS, FOUNDED)
- Infers transitive and container relationships (e.g., Linking "Google London" to "London")
- Context-aware relationship mapping based on sentence structure

### Pronoun Resolution
- Resolves pronouns like "He", "She", and "They" to maintain context across sentences
- Tracks entity references throughout the document for accurate relationship mapping

### Modern Interactive UI
- **Glassmorphic Design**: Premium, modern web interface with smooth animations
- **2D/3D Visualization**: Toggle between 2D network graphs and immersive 3D force-directed graphs
- **Entity Inspector**: Click nodes to explore detailed connections and relationships
- **Provenance Tracking**: Click edges to view the source sentence from the original text
- **Real-time Search**: Find and focus on specific entities instantly

### Robust Backend
- **Neo4j Graph Database**: Persistent storage for knowledge graphs
- **RESTful API**: Clean separation between frontend and backend
- **Error Handling**: Comprehensive error management and user feedback

## 🛠️ Technologies & Tools

### NLP Model
- **SpaCy** (`en_core_web_sm`): Statistical NLP model for English
  - Named Entity Recognition (NER)
  - Dependency Parsing
  - Part-of-Speech Tagging
  - Lemmatization

### Backend Stack
- **Flask**: Lightweight Python web framework
- **Neo4j Python Driver**: Official driver for Neo4j graph database
- **SpaCy**: Industrial-strength NLP library

### Frontend Stack
- **vis-network**: 2D network visualization library
- **3d-force-graph**: WebGL-based 3D graph visualization
- **Vanilla JavaScript**: No framework dependencies for maximum performance
- **CSS3**: Modern styling with glassmorphism effects
- **Google Fonts (Outfit)**: Clean, modern typography

### Database
- **Neo4j**: Leading graph database for storing entities and relationships
- Supports complex queries with Cypher query language
- Optimized for relationship traversal

## 🎯 Key Advantages

1. **No Training Required**: Uses pre-trained SpaCy models - works out of the box
2. **Scalable Architecture**: Graph database handles complex relationship networks efficiently
3. **Visual Insights**: Interactive visualization makes complex data easy to understand
4. **Flexible Extraction**: Custom rules combined with ML for accurate entity detection
5. **Persistent Storage**: Neo4j ensures your knowledge graphs are saved and queryable
6. **Real-time Processing**: Instant graph generation from text input
7. **Open Source**: Built with open-source technologies, fully customizable

## 🧬 NLP Engine Details

The core extraction logic resides in `nlp_engine.py`, which uses a combination of SpaCy's dependency parsing and custom rule-based heuristics to:

- **Protect GPEs**: Ensures locations aren't lost during entity consolidation
- **Deduplicate Entities**: Merges "John" into "John Smith" while maintaining label integrity
- **Identify Roles**: Categorizes professional titles to provide more context to organizational structures
- **Resolve References**: Links pronouns to their antecedents for complete relationship mapping
- **Infer Relationships**: Discovers implicit connections based on entity containment and context

## 🛠️ Setup & Installation

### Prerequisites
- Python 3.8+
- Neo4j Database (Local or AuraDB)

### Configuration
Create a `.env` file in the root directory:
```env
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=your_password
```

### Installation
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Download the SpaCy model:
   ```bash
   python -m spacy download en_core_web_sm
   ```

## 🖥️ Usage

1. Start the application:
   ```bash
   python app.py
   ```
2. Open your browser and navigate to `http://127.0.0.1:5000`
3. Paste any descriptive text into the "Knowledge Source" box and click **Extract Knowledge**
4. Explore the graph! Click on nodes to see detailed connections in the **Entity Inspector**

## 📊 Example Use Cases

- **Resume Analysis**: Extract skills, companies, and roles from resumes
- **News Article Processing**: Identify key people, organizations, and locations
- **Research Paper Mining**: Map relationships between researchers, institutions, and topics
- **Business Intelligence**: Analyze corporate structures and relationships
- **Document Summarization**: Visual overview of key entities and their connections

## 🔧 Technical Architecture

```
User Input (Text)
    ↓
Flask Server (app.py)
    ↓
NLP Engine (nlp_engine.py)
    ├── SpaCy NER
    ├── Dependency Parsing
    ├── Custom Rules
    └── Pronoun Resolution
    ↓
Graph Database (graph_db.py)
    ├── Neo4j Storage
    ├── Cypher Queries
    └── Relationship Mapping
    ↓
Visualization (index.html)
    ├── vis-network (2D)
    ├── 3d-force-graph (3D)
    └── Interactive UI
```

## 📝 License

This project is open source and available for educational and commercial use.

## 🤝 Contributing

Contributions, issues, and feature requests are welcome! Feel free to check the issues page.

---

**Built with ❤️ using SpaCy, Neo4j, and Flask**
