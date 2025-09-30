"""
Vector store management for the Nutrition Disorder Specialist Bot.
"""

import os
import logging
from typing import List, Dict, Any, Optional
from langchain_community.vectorstores import Chroma
from langchain_openai import OpenAIEmbeddings
from langchain_core.documents import Document

logger = logging.getLogger(__name__)

class VectorStoreManager:
    """Vector store management system for storing and retrieving document embeddings."""
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize the vector store manager.
        
        Args:
            config: Configuration dictionary
        """
        self.config = config
        self.embedding_model = self._create_embedding_model()
        self.vector_stores = {}
        
        # Create data directory if it doesn't exist
        self.data_dir = config.get("DATA_DIR", "./data")
        self.vector_db_dir = os.path.join(self.data_dir, "vector_db")
        os.makedirs(self.vector_db_dir, exist_ok=True)
    
    def _create_embedding_model(self) -> OpenAIEmbeddings:
        """Create the embedding model."""
        return OpenAIEmbeddings(
            openai_api_key=self.config["API_KEY"],
            openai_api_base=self.config["OPENAI_API_BASE"],
            model=self.config.get("EMBEDDING_MODEL", "text-embedding-ada-002")
        )
    
    def create_collection(self, collection_name: str, persist_directory: Optional[str] = None) -> Chroma:
        """
        Create a new vector store collection.
        
        Args:
            collection_name: Name of the collection
            persist_directory: Directory to persist the collection
            
        Returns:
            Chroma vector store instance
        """
        try:
            if persist_directory is None:
                persist_directory = os.path.join(self.vector_db_dir, collection_name)
            
            logger.info(f"Creating collection: {collection_name}")
            
            vector_store = Chroma(
                collection_name=collection_name,
                persist_directory=persist_directory,
                embedding_function=self.embedding_model
            )
            
            self.vector_stores[collection_name] = vector_store
            logger.info(f"Successfully created collection: {collection_name}")
            return vector_store
            
        except Exception as e:
            logger.error(f"Error creating collection {collection_name}: {e}")
            raise
    
    def get_collection(self, collection_name: str) -> Optional[Chroma]:
        """
        Get an existing collection.
        
        Args:
            collection_name: Name of the collection
            
        Returns:
            Chroma vector store instance or None
        """
        try:
            if collection_name in self.vector_stores:
                return self.vector_stores[collection_name]
            
            # Try to load existing collection
            persist_directory = os.path.join(self.vector_db_dir, collection_name)
            if os.path.exists(persist_directory):
                logger.info(f"Loading existing collection: {collection_name}")
                vector_store = Chroma(
                    collection_name=collection_name,
                    persist_directory=persist_directory,
                    embedding_function=self.embedding_model
                )
                self.vector_stores[collection_name] = vector_store
                return vector_store
            
            return None
            
        except Exception as e:
            logger.error(f"Error getting collection {collection_name}: {e}")
            return None
    
    def add_documents(self, collection_name: str, documents: List[Document]) -> bool:
        """
        Add documents to a collection.
        
        Args:
            collection_name: Name of the collection
            documents: List of documents to add
            
        Returns:
            True if successful, False otherwise
        """
        try:
            vector_store = self.get_collection(collection_name)
            if not vector_store:
                vector_store = self.create_collection(collection_name)
            
            logger.info(f"Adding {len(documents)} documents to collection {collection_name}")
            vector_store.add_documents(documents)
            vector_store.persist()
            
            logger.info(f"Successfully added documents to collection {collection_name}")
            return True
            
        except Exception as e:
            logger.error(f"Error adding documents to collection {collection_name}: {e}")
            return False
    
    def search_documents(self, collection_name: str, query: str, k: int = 5, **kwargs) -> List[Document]:
        """
        Search for documents in a collection.
        
        Args:
            collection_name: Name of the collection
            query: Search query
            k: Number of documents to return
            **kwargs: Additional search parameters
            
        Returns:
            List of relevant documents
        """
        try:
            vector_store = self.get_collection(collection_name)
            if not vector_store:
                logger.error(f"Collection {collection_name} not found")
                return []
            
            logger.info(f"Searching collection {collection_name} for: {query}")
            results = vector_store.similarity_search(query, k=k, **kwargs)
            
            logger.info(f"Found {len(results)} relevant documents")
            return results
            
        except Exception as e:
            logger.error(f"Error searching collection {collection_name}: {e}")
            return []
    
    def create_retriever(self, collection_name: str, search_kwargs: Optional[Dict[str, Any]] = None) -> Optional[Any]:
        """
        Create a retriever for a collection.
        
        Args:
            collection_name: Name of the collection
            search_kwargs: Search parameters for the retriever
            
        Returns:
            Retriever instance or None
        """
        try:
            vector_store = self.get_collection(collection_name)
            if not vector_store:
                logger.error(f"Collection {collection_name} not found")
                return None
            
            if search_kwargs is None:
                search_kwargs = {"k": 5}
            
            retriever = vector_store.as_retriever(search_kwargs=search_kwargs)
            logger.info(f"Created retriever for collection {collection_name}")
            return retriever
            
        except Exception as e:
            logger.error(f"Error creating retriever for collection {collection_name}: {e}")
            return None
    
    def delete_collection(self, collection_name: str) -> bool:
        """
        Delete a collection.
        
        Args:
            collection_name: Name of the collection
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Remove from memory
            if collection_name in self.vector_stores:
                del self.vector_stores[collection_name]
            
            # Remove from disk
            persist_directory = os.path.join(self.vector_db_dir, collection_name)
            if os.path.exists(persist_directory):
                import shutil
                shutil.rmtree(persist_directory)
            
            logger.info(f"Successfully deleted collection {collection_name}")
            return True
            
        except Exception as e:
            logger.error(f"Error deleting collection {collection_name}: {e}")
            return False
    
    def list_collections(self) -> List[str]:
        """
        List all available collections.
        
        Returns:
            List of collection names
        """
        try:
            collections = []
            
            # Get collections from memory
            collections.extend(self.vector_stores.keys())
            
            # Get collections from disk
            if os.path.exists(self.vector_db_dir):
                for item in os.listdir(self.vector_db_dir):
                    item_path = os.path.join(self.vector_db_dir, item)
                    if os.path.isdir(item_path) and item not in collections:
                        collections.append(item)
            
            logger.info(f"Found {len(collections)} collections: {collections}")
            return collections
            
        except Exception as e:
            logger.error(f"Error listing collections: {e}")
            return []
    
    def get_collection_info(self, collection_name: str) -> Dict[str, Any]:
        """
        Get information about a collection.
        
        Args:
            collection_name: Name of the collection
            
        Returns:
            Collection information dictionary
        """
        try:
            vector_store = self.get_collection(collection_name)
            if not vector_store:
                return {"error": f"Collection {collection_name} not found"}
            
            # Get collection count
            count = vector_store._collection.count()
            
            info = {
                "name": collection_name,
                "document_count": count,
                "embedding_model": self.config.get("EMBEDDING_MODEL", "text-embedding-ada-002"),
                "persist_directory": os.path.join(self.vector_db_dir, collection_name)
            }
            
            return info
            
        except Exception as e:
            logger.error(f"Error getting collection info for {collection_name}: {e}")
            return {"error": str(e)}

def create_vector_store_manager(config: Dict[str, Any]) -> VectorStoreManager:
    """
    Create a vector store manager instance.
    
    Args:
        config: Configuration dictionary
        
    Returns:
        VectorStoreManager instance
    """
    return VectorStoreManager(config)

