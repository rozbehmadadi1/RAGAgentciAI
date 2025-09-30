# Smart Nutrition Disorder Specialist Bot

A comprehensive AI-powered chatbot designed to assist healthcare professionals in diagnosing and managing nutritional disorders. This project implements an advanced Retrieval-Augmented Generation (RAG) system with self-correction mechanisms, memory integration, and safety guardrails.

## 🚀 Features

- **Advanced RAG System**: Retrieval-Augmented Generation with query expansion and context retrieval
- **Self-Correction Workflow**: Automated response validation and refinement using groundedness and precision checks
- **Memory Integration**: Persistent conversation memory using Mem0 API
- **Safety Guardrails**: Input filtering using Llama Guard for safe interactions
- **Streamlit UI**: User-friendly web interface for easy interaction
- **Docker Deployment**: Ready for deployment on Hugging Face Spaces

## 📋 Project Structure

```
nutrition-disorder-specialist/
├── README.md
├── requirements.txt
├── Dockerfile
├── .gitignore
├── config/
│   ├── config_template.json
│   └── .env.template
├── src/
│   ├── __init__.py
│   ├── data_processing/
│   │   ├── __init__.py
│   │   ├── document_parser.py
│   │   ├── vector_store.py
│   │   └── chunking.py
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── rag_agent.py
│   │   ├── workflow.py
│   │   └── memory.py
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── guardrails.py
│   │   └── config.py
│   └── app.py
├── data/
│   ├── documents/
│   └── vector_db/
├── notebooks/
│   └── original_notebook.ipynb
└── tests/
    ├── __init__.py
    └── test_agent.py
```

## 🛠️ Installation

### Prerequisites

- Python 3.11+
- OpenAI API key
- Groq API key
- Mem0 API key

### Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd nutrition-disorder-specialist
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment**
   ```bash
   cp config/.env.template .env
   # Edit .env with your API keys
   ```

4. **Set up configuration**
   ```bash
   cp config/config_template.json config/config.json
   # Edit config.json with your settings
   ```

## 🚀 Usage

### Local Development

1. **Run the Streamlit app**
   ```bash
   streamlit run src/app.py
   ```

2. **Access the application**
   - Open your browser to `http://localhost:8501`
   - Enter your name to begin chatting

### Docker Deployment

1. **Build the Docker image**
   ```bash
   docker build -t nutrition-disorder-specialist .
   ```

2. **Run the container**
   ```bash
   docker run -p 7860:7860 nutrition-disorder-specialist
   ```

## 🔧 Configuration

### Environment Variables

Create a `.env` file with the following variables:

```env
OPENAI_API_KEY=your_openai_api_key
OPENAI_API_BASE=your_openai_base_url
GROQ_API_KEY=your_groq_api_key
MEM0_API_KEY=your_mem0_api_key
```

### Configuration File

The `config/config.json` file should contain:

```json
{
  "API_KEY": "your_openai_api_key",
  "OPENAI_API_BASE": "your_openai_base_url",
  "MODEL": "gpt-4o-mini",
  "TEMPERATURE": 0,
  "EMBEDDING_MODEL": "text-embedding-ada-002"
}
```

## 📊 Data Processing

The system processes nutritional documents through several stages:

1. **Document Parsing**: Uses LlamaParse to extract text and tables from PDFs
2. **Semantic Chunking**: Splits documents into meaningful chunks
3. **Vector Storage**: Stores embeddings in ChromaDB for efficient retrieval
4. **Hypothetical Questions**: Generates questions for better retrieval

## 🤖 AI Agent Workflow

The RAG agent follows this workflow:

1. **Query Expansion**: Enhances user queries for better retrieval
2. **Context Retrieval**: Fetches relevant documents from vector store
3. **Response Generation**: Creates responses based on retrieved context
4. **Groundedness Check**: Validates response against source material
5. **Precision Check**: Ensures response addresses the user's query
6. **Refinement**: Improves response if needed

## 🛡️ Safety Features

- **Input Filtering**: Uses Llama Guard to filter inappropriate inputs
- **Memory Management**: Secure storage of conversation history
- **Error Handling**: Comprehensive error handling and logging

## 📈 Performance

- **Response Time**: Optimized for quick responses (< 5 seconds)
- **Accuracy**: High accuracy through self-correction mechanisms
- **Scalability**: Designed to handle multiple concurrent users

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- OpenAI for GPT models
- LangChain for the framework
- ChromaDB for vector storage
- Streamlit for the UI framework
- Hugging Face for deployment platform

## 📞 Support

For support and questions:
- Create an issue in the repository
- Contact the development team

---

**Note**: This application is designed for educational and research purposes. Always consult with healthcare professionals for medical advice.

