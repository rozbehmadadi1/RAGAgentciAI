# Data Directory

This directory contains the data files for the Nutrition Disorder Specialist Bot.

## Structure

- `documents/` - Original PDF documents and source materials
- `vector_db/` - Vector database storage for embeddings
- `processed/` - Processed and chunked documents

## Usage

1. Place your PDF documents in the `documents/` directory
2. Run the data processing pipeline to create embeddings
3. The vector database will be stored in `vector_db/`

## File Types

- **PDF Documents**: Nutritional disorder references, medical literature
- **Vector Database**: ChromaDB collections for semantic search
- **Processed Data**: JSON files with parsed and chunked content

