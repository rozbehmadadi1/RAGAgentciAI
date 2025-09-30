"""
Document parsing utilities for the Nutrition Disorder Specialist Bot.
"""

import os
import logging
from typing import List, Dict, Any
from pathlib import Path
from llama_parse import LlamaParse
from llama_index.core import Settings, SimpleDirectoryReader

logger = logging.getLogger(__name__)

class DocumentParser:
    """Document parser for processing nutritional documents."""
    
    def __init__(self, api_key: str):
        """
        Initialize the document parser.
        
        Args:
            api_key: LlamaParse API key
        """
        self.api_key = api_key
        self.parser = LlamaParse(
            api_key=api_key,
            result_type="markdown",
            verbose=True,
            language="en"
        )
        Settings.llm = None  # Disable LLM for parsing
    
    def parse_documents(self, documents_dir: str) -> List[Dict[str, Any]]:
        """
        Parse documents from a directory.
        
        Args:
            documents_dir: Path to directory containing documents
            
        Returns:
            List of parsed document objects
        """
        try:
            logger.info(f"Parsing documents from {documents_dir}")
            
            # Read documents
            reader = SimpleDirectoryReader(documents_dir)
            documents = reader.load_data()
            
            # Parse documents
            parsed_documents = []
            for doc in documents:
                try:
                    parsed_content = self.parser.load_data(doc)
                    parsed_documents.extend(parsed_content)
                    logger.info(f"Successfully parsed document: {doc.metadata.get('file_name', 'unknown')}")
                except Exception as e:
                    logger.error(f"Error parsing document {doc.metadata.get('file_name', 'unknown')}: {e}")
                    continue
            
            logger.info(f"Successfully parsed {len(parsed_documents)} documents")
            return parsed_documents
            
        except Exception as e:
            logger.error(f"Error parsing documents: {e}")
            return []
    
    def extract_tables(self, parsed_documents: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Extract tables from parsed documents.
        
        Args:
            parsed_documents: List of parsed document objects
            
        Returns:
            List of extracted tables
        """
        try:
            logger.info("Extracting tables from parsed documents")
            
            tables = []
            for doc in parsed_documents:
                if hasattr(doc, 'metadata') and doc.metadata.get('type') == 'table':
                    table_data = {
                        'content': doc.text,
                        'metadata': doc.metadata,
                        'type': 'table'
                    }
                    tables.append(table_data)
            
            logger.info(f"Extracted {len(tables)} tables")
            return tables
            
        except Exception as e:
            logger.error(f"Error extracting tables: {e}")
            return []
    
    def extract_text_chunks(self, parsed_documents: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Extract text chunks from parsed documents.
        
        Args:
            parsed_documents: List of parsed document objects
            
        Returns:
            List of extracted text chunks
        """
        try:
            logger.info("Extracting text chunks from parsed documents")
            
            text_chunks = []
            for doc in parsed_documents:
                if hasattr(doc, 'metadata') and doc.metadata.get('type') != 'table':
                    chunk_data = {
                        'content': doc.text,
                        'metadata': doc.metadata,
                        'type': 'text'
                    }
                    text_chunks.append(chunk_data)
            
            logger.info(f"Extracted {len(text_chunks)} text chunks")
            return text_chunks
            
        except Exception as e:
            logger.error(f"Error extracting text chunks: {e}")
            return []
    
    def validate_parsed_content(self, parsed_documents: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Validate parsed content quality.
        
        Args:
            parsed_documents: List of parsed document objects
            
        Returns:
            Validation results dictionary
        """
        try:
            logger.info("Validating parsed content")
            
            validation_results = {
                'total_documents': len(parsed_documents),
                'valid_documents': 0,
                'invalid_documents': 0,
                'average_length': 0,
                'has_tables': False,
                'has_text': False
            }
            
            total_length = 0
            for doc in parsed_documents:
                if hasattr(doc, 'text') and doc.text.strip():
                    validation_results['valid_documents'] += 1
                    total_length += len(doc.text)
                    
                    if hasattr(doc, 'metadata'):
                        doc_type = doc.metadata.get('type', 'unknown')
                        if doc_type == 'table':
                            validation_results['has_tables'] = True
                        else:
                            validation_results['has_text'] = True
                else:
                    validation_results['invalid_documents'] += 1
            
            if validation_results['valid_documents'] > 0:
                validation_results['average_length'] = total_length / validation_results['valid_documents']
            
            logger.info(f"Validation complete: {validation_results}")
            return validation_results
            
        except Exception as e:
            logger.error(f"Error validating content: {e}")
            return {'error': str(e)}

def create_document_parser(api_key: str) -> DocumentParser:
    """
    Create a document parser instance.
    
    Args:
        api_key: LlamaParse API key
        
    Returns:
        DocumentParser instance
    """
    return DocumentParser(api_key)

