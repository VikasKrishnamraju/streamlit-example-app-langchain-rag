# RAG System Architecture Documentation

## System Overview

This repository implements a comprehensive **Retrieval-Augmented Generation (RAG)** system using LangChain with multiple retrieval strategies and evaluation capabilities. The architecture follows a modular design with clear separation of concerns, enabling flexible deployment and maintenance.

## Architecture Diagram

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│  Data Sources   │    │   Processing    │    │    Storage      │
│                 │    │                 │    │                 │
│ • PDFs          │───▶│ • Text Loader   │───▶│ • Vector Store  │
│ • TXT files     │    │ • Splitter      │    │ • Chroma DB     │
│ • CSV files     │    │ • Embeddings    │    │ • SQLite        │
│ • Web pages     │    │                 │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                 │
                                 ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Evaluation    │    │   Retrieval     │    │   LLM Layer     │
│                 │    │                 │    │                 │
│ • DeepEval      │◀───│ • Vector Search │◀───│ • OpenAI        │
│ • G-Eval        │    │ • BM25 Search   │    │ • HuggingFace   │
│ • Custom        │    │ • Ensemble      │    │ • LiteLLM       │
│                 │    │                 │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                 │
                                 ▼
                       ┌─────────────────┐
                       │  User Interface │
                       │                 │
                       │ • Streamlit     │
                       │ • Chat History  │
                       │ • Memory        │
                       │                 │
                       └─────────────────┘
```

## Core Components

### 1. Data Ingestion Layer

#### Local Document Loader (`local_loader.py`)
- **Purpose**: Handle various local file formats
- **Supported Formats**: PDF, TXT, CSV
- **Key Functions**:
  - `load_txt_files()`: Batch load text files from directory
  - `get_document_text()`: Extract text from PDF/text files
  - `load_csv_files()`: Load structured CSV data

```python
# Example: Loading text documents
def load_txt_files(data_dir="./data"):
    docs = []
    paths = list_txt_files(data_dir)
    for path in paths:
        loader = TextLoader(path)
        docs.extend(loader.load())
    return docs
```

#### Remote Document Loader (`remote_loader.py`)
- **Purpose**: Fetch content from web sources
- **Capabilities**: Wikipedia, web pages, file downloads
- **Integration**: Used for dynamic content retrieval

#### Document Splitter (`splitter.py`)
- **Strategy**: RecursiveCharacterTextSplitter
- **Configuration**:
  - Chunk Size: 1000 characters
  - Overlap: 0 characters
  - Length Function: Character count
- **Purpose**: Balance context preservation with retrieval precision

### 2. Vector Storage & Retrieval

#### Vector Store (`vector_store.py`)
- **Database**: Chroma with SQLite backend
- **Embeddings**: OpenAI `text-embedding-3-small` or LiteLLM equivalents
- **Persistence**: Local file system (`store/chroma/`)
- **Optimization**: EmbeddingProxy with 20ms delay for CPU management

```python
# Vector database creation
def create_vector_db(texts, embeddings=None, collection_name="chroma"):
    embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
    proxy_embeddings = EmbeddingProxy(embeddings)
    db = Chroma(
        collection_name=collection_name,
        embedding_function=proxy_embeddings,
        persist_directory=os.path.join("store/", collection_name)
    )
    db.add_documents(texts)
    return db
```

#### Ensemble Retrieval (`ensemble.py`)
- **Strategy**: Hybrid approach combining multiple retrieval methods
- **Components**:
  - BM25Retriever: Keyword-based search
  - Vector Retriever: Semantic similarity search
- **Weighting**: Equal weights (0.5/0.5) for balanced results
- **Algorithm**: Reciprocal Rank Fusion for result merging

```python
# Ensemble retriever setup
ensemble_retriever = EnsembleRetriever(
    retrievers=[bm25_retriever, vs_retriever],
    weights=[0.5, 0.5]
)
```

### 3. LLM Integration Layer

#### Model Abstraction (`basic_chain.py`)
- **Multi-Provider Support**:
  - OpenAI: ChatGPT models
  - HuggingFace: Mistral, Zephyr models
  - LiteLLM: Enterprise proxy solution

```python
# Model selection logic
def get_model(repo_id=ZEPHYR_ID, **kwargs):
    if repo_id == "ChatGPT":
        chat_model = ChatOpenAI(temperature=0, **kwargs)
    else:
        llm = HuggingFaceHub(repo_id=repo_id, task="text-generation")
        chat_model = ChatHuggingFace(llm=llm)
    return chat_model
```

#### RAG Chain Construction (`rag_chain.py`)
- **Pipeline**: Question processing → Context retrieval → LLM generation
- **Context Formatting**: Concatenated document chunks
- **Prompt**: LangChain Hub template (`rlm/rag-prompt`)

```python
# RAG chain pipeline
rag_chain = (
    {
        "context": RunnableLambda(get_question) | retriever | format_docs,
        "question": RunnablePassthrough()
    }
    | rag_prompt
    | model
)
```

#### Memory Integration (`memory.py`, `full_chain.py`)
- **Chat History**: Persistent conversation memory
- **Session Management**: User-specific context retention
- **Integration**: Streamlit session state management

### 4. User Interface Layer

#### Streamlit Application (`streamlit_app.py`)
- **Chat Interface**: Real-time conversational UI
- **Session Management**: Persistent chat history
- **Caching**: `@st.cache_resource` for expensive operations
- **Configuration**: Secrets management for API keys

### 5. Evaluation Framework

#### DeepEval Integration
- **Metrics**:
  - Answer Relevancy: Measures response relevance to query
  - Hallucination: Detects factual inconsistencies
- **Test Cases**: Automated evaluation with context

#### Custom G-Eval (`g_eval.py`)
- **Purpose**: Custom evaluation criteria
- **LLM-as-Judge**: Uses separate LLM for response quality assessment

## Data Flow

1. **Document Ingestion**: Files loaded and processed through appropriate loaders
2. **Text Splitting**: Documents chunked into optimal sizes for embedding
3. **Embedding Generation**: Text converted to vector representations
4. **Vector Storage**: Embeddings stored in Chroma database with metadata
5. **Query Processing**: User queries processed and embedded
6. **Retrieval**: Ensemble method retrieves relevant document chunks
7. **Context Assembly**: Retrieved chunks formatted as context
8. **Generation**: LLM generates response using context and query
9. **Evaluation**: Response quality assessed using multiple metrics

## Configuration Management

### Environment Variables
```bash
OPENAI_API_KEY="your-openai-key"
HUGGINGFACEHUB_API_TOKEN="your-hf-token"
ANTHROPIC_API_KEY="your-anthropic-key"
```

### Streamlit Secrets (`secrets.toml`)
```toml
OPENAI_API_KEY="your-openai-key"
HUGGINGFACEHUB_API_TOKEN="your-hf-token"
```

## Performance Considerations

### Embedding Optimization
- **Batch Processing**: Process multiple documents simultaneously
- **Rate Limiting**: EmbeddingProxy prevents API rate limit violations
- **Caching**: Vector embeddings persisted to avoid recomputation

### Memory Management
- **Streamlit Caching**: Expensive operations cached across sessions
- **Vector Database**: Persistent storage reduces initialization time
- **Session Isolation**: User conversations maintained separately

## Security Architecture

### API Key Management
- Environment variable configuration
- Streamlit secrets integration
- No hardcoded credentials in source code

### Data Privacy
- Local vector storage option
- No data transmitted to external services (when using local models)
- User session isolation

## Extensibility Points

### Custom Document Loaders
```python
# Add new document type support
def load_custom_format(file_path):
    # Custom loading logic
    return documents
```

### Custom Retrievers
```python
# Implement domain-specific retrieval
class CustomRetriever(BaseRetriever):
    def _get_relevant_documents(self, query):
        # Custom retrieval logic
        return documents
```

### Custom Evaluation Metrics
```python
# Add domain-specific evaluation
class CustomMetric(BaseMetric):
    def measure(self, test_case):
        # Custom evaluation logic
        return score
```

## Dependencies

### Core Libraries
- `langchain`: RAG pipeline framework
- `chromadb`: Vector database
- `streamlit`: Web UI framework
- `openai`: LLM and embeddings API
- `transformers`: HuggingFace model integration

### Evaluation Libraries
- `deepeval`: Automated evaluation framework
- `rank-bm25`: BM25 implementation for keyword search

## Deployment Architecture

### Local Development
- SQLite-based Chroma storage
- Local file system for document persistence
- Environment variable configuration

### Production Considerations
- External vector database (Pinecone, Weaviate)
- Cloud storage for document management
- Load balancing for concurrent users
- Monitoring and logging integration

## Monitoring & Observability

### Metrics to Track
- Query response time
- Retrieval accuracy
- Token usage and costs
- User satisfaction scores
- System resource utilization

### Logging Strategy
- Query and response logging
- Error tracking and alerting
- Performance metrics collection
- User interaction analytics