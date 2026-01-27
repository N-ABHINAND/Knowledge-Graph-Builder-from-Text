# InsightGraph: Intelligent Knowledge Graph Builder

InsightGraph is a powerful tool designed to transform unstructured text into interactive, structured knowledge graphs. Using advanced NLP techniques, it identifies entities (People, Organizations, Locations, Roles) and extracts the complex relationships between them.

## 🚀 Features

- **Advanced Entity Recognition**: Automatically detects and categorizes:
  - **PERSON** (e.g., Satya Nadella) - 🔴 Red
  - **ORG** (e.g., Microsoft) - 🔵 Blue
  - **GPE/LOC** (e.g., London, New York) - 🟢 Green
  - **ROLE** (e.g., CEO, Senior Developer) - 🟡 Yellow
- **Intelligent Relationship Extraction**: 
  - Extracts explicit relations (WORKS_AT, LOCATED_IN, OWNS, LEADS).
  - Infers transitive and container relationships (e.g., Linking "Google London" to "London").
- **Pronoun Resolution**: Resolves pronouns like "He", "She", and "They" to maintain context across sentences.
- **Glassmorphic UI**: A premium, modern web interface with real-time graph visualization (powered by vis.js).
- **Neo4j Backend**: Robust graph database storage for persistent knowledge management.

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
2. Open your browser and navigate to `http://127.0.0.1:5000`.
3. Paste any descriptive text into the "Knowledge Source" box and click **Extract Knowledge**.
4. Explore the graph! Click on nodes to see detailed connections in the **Entity Inspector**.

## 🧬 NLP Engine Details

The core extraction logic resides in `nlp_engine.py`, which uses a combination of SpaCy's dependency parsing and custom rule-based heuristics to:
- **Protect GPEs**: Ensures locations aren't lost during entity consolidation.
- **Deduplicate Entities**: Merges "John" into "John Smith" while maintaining label integrity.
- **Identify Roles**: Categorizes professional titles to provide more context to organizational structures.
