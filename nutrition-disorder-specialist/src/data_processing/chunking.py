"""
Text chunking utilities for the Nutrition Disorder Specialist Bot.
"""

import logging
from typing import List, Dict, Any
from langchain_experimental.text_splitter import SemanticChunker
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_core.documents import Document

logger = logging.getLogger(__name__)

class TextChunker:
    """Text chunking system for processing documents."""
    
    def __init__(self, embedding_model: OpenAIEmbeddings, chunk_size: int = 1000, chunk_overlap: int = 200):
        """
        Initialize the text chunker.
        
        Args:
            embedding_model: Embedding model for semantic chunking
            chunk_size: Size of each chunk
            chunk_overlap: Overlap between chunks
        """
        self.embedding_model = embedding_model
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        
        # Initialize chunkers
        self.semantic_chunker = SemanticChunker(
            embedding=embedding_model,
            breakpoint_threshold_type="percentile",
            breakpoint_threshold_amount=95
        )
        
        self.recursive_chunker = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", " ", ""]
        )
    
    def chunk_documents(self, documents: List[Dict[str, Any]], method: str = "semantic") -> List[Document]:
        """
        Chunk documents using specified method.
        
        Args:
            documents: List of document dictionaries
            method: Chunking method ("semantic" or "recursive")
            
        Returns:
            List of chunked documents
        """
        try:
            logger.info(f"Chunking {len(documents)} documents using {method} method")
            
            chunked_docs = []
            
            for doc_data in documents:
                content = doc_data.get('content', '')
                metadata = doc_data.get('metadata', {})
                
                if not content.strip():
                    continue
                
                # Create LangChain document
                langchain_doc = Document(page_content=content, metadata=metadata)
                
                # Chunk based on method
                if method == "semantic":
                    chunks = self.semantic_chunker.split_documents([langchain_doc])
                else:
                    chunks = self.recursive_chunker.split_documents([langchain_doc])
                
                # Add chunk metadata
                for i, chunk in enumerate(chunks):
                    chunk.metadata.update({
                        'chunk_index': i,
                        'chunk_method': method,
                        'original_doc_type': doc_data.get('type', 'unknown')
                    })
                
                chunked_docs.extend(chunks)
            
            logger.info(f"Successfully chunked documents into {len(chunked_docs)} chunks")
            return chunked_docs
            
        except Exception as e:
            logger.error(f"Error chunking documents: {e}")
            return []
    
    def chunk_text_content(self, text: str, metadata: Dict[str, Any] = None, method: str = "recursive") -> List[Document]:
        """
        Chunk a single text content.
        
        Args:
            text: Text content to chunk
            metadata: Metadata for the chunks
            method: Chunking method
            
        Returns:
            List of chunked documents
        """
        try:
            if metadata is None:
                metadata = {}
            
            langchain_doc = Document(page_content=text, metadata=metadata)
            
            if method == "semantic":
                chunks = self.semantic_chunker.split_documents([langchain_doc])
            else:
                chunks = self.recursive_chunker.split_documents([langchain_doc])
            
            # Add chunk metadata
            for i, chunk in enumerate(chunks):
                chunk.metadata.update({
                    'chunk_index': i,
                    'chunk_method': method
                })
            
            return chunks
            
        except Exception as e:
            logger.error(f"Error chunking text content: {e}")
            return []
    
    def validate_chunks(self, chunks: List[Document]) -> Dict[str, Any]:
        """
        Validate chunk quality.
        
        Args:
            chunks: List of chunked documents
            
        Returns:
            Validation results dictionary
        """
        try:
            logger.info("Validating chunks")
            
            validation_results = {
                'total_chunks': len(chunks),
                'average_length': 0,
                'min_length': float('inf'),
                'max_length': 0,
                'empty_chunks': 0,
                'over_sized_chunks': 0,
                'chunk_methods': {}
            }
            
            total_length = 0
            for chunk in chunks:
                length = len(chunk.page_content)
                total_length += length
                
                # Update min/max
                validation_results['min_length'] = min(validation_results['min_length'], length)
                validation_results['max_length'] = max(validation_results['max_length'], length)
                
                # Count empty chunks
                if not chunk.page_content.strip():
                    validation_results['empty_chunks'] += 1
                
                # Count oversized chunks
                if length > self.chunk_size * 1.5:  # 50% tolerance
                    validation_results['over_sized_chunks'] += 1
                
                # Count chunk methods
                method = chunk.metadata.get('chunk_method', 'unknown')
                validation_results['chunk_methods'][method] = validation_results['chunk_methods'].get(method, 0) + 1
            
            if validation_results['total_chunks'] > 0:
                validation_results['average_length'] = total_length / validation_results['total_chunks']
            
            if validation_results['min_length'] == float('inf'):
                validation_results['min_length'] = 0
            
            logger.info(f"Chunk validation complete: {validation_results}")
            return validation_results
            
        except Exception as e:
            logger.error(f"Error validating chunks: {e}")
            return {'error': str(e)}
    
    def filter_chunks(self, chunks: List[Document], min_length: int = 50, max_length: int = 2000) -> List[Document]:
        """
        Filter chunks based on length criteria.
        
        Args:
            chunks: List of chunked documents
            min_length: Minimum chunk length
            max_length: Maximum chunk length
            
        Returns:
            Filtered list of chunks
        """
        try:
            logger.info(f"Filtering chunks (min: {min_length}, max: {max_length})")
            
            filtered_chunks = []
            for chunk in chunks:
                length = len(chunk.page_content)
                if min_length <= length <= max_length:
                    filtered_chunks.append(chunk)
            
            logger.info(f"Filtered {len(chunks)} chunks down to {len(filtered_chunks)}")
            return filtered_chunks
            
        except Exception as e:
            logger.error(f"Error filtering chunks: {e}")
            return chunks  # Return original chunks on error

def create_text_chunker(embedding_model: OpenAIEmbeddings, chunk_size: int = 1000, chunk_overlap: int = 200) -> TextChunker:
    """
    Create a text chunker instance.
    
    Args:
        embedding_model: Embedding model for semantic chunking
        chunk_size: Size of each chunk
        chunk_overlap: Overlap between chunks
        
    Returns:
        TextChunker instance
    """
    return TextChunker(embedding_model, chunk_size, chunk_overlap)

