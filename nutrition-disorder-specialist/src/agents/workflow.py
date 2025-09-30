"""
LangGraph workflow definition for the Nutrition Disorder Specialist Bot.
"""

import logging
from typing import Dict, List, Any, TypedDict
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.messages import AIMessage
from langgraph.graph import StateGraph, END

logger = logging.getLogger(__name__)

class AgentState(TypedDict):
    """State definition for the agent workflow."""
    query: str
    chat_history: str
    expanded_query: str
    context: List[Dict[str, Any]]
    response: AIMessage
    precision_score: float
    groundedness_score: float
    groundedness_loop_count: int
    precision_loop_count: int
    feedback: str
    query_feedback: str
    loop_max_iter: int

class NutritionWorkflow:
    """Main workflow class for the nutrition disorder specialist."""
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize the workflow.
        
        Args:
            config: Configuration dictionary
        """
        self.config = config
        self.llm = self._create_llm()
        self.embedding_model = self._create_embedding_model()
        self.vector_store = self._create_vector_store()
        self.workflow = self._create_workflow()
    
    def _create_llm(self) -> ChatOpenAI:
        """Create the language model."""
        return ChatOpenAI(
            api_key=self.config["API_KEY"],
            base_url=self.config["OPENAI_API_BASE"],
            model=self.config.get("MODEL", "gpt-4o-mini"),
            temperature=self.config.get("TEMPERATURE", 0)
        )
    
    def _create_embedding_model(self) -> OpenAIEmbeddings:
        """Create the embedding model."""
        return OpenAIEmbeddings(
            openai_api_key=self.config["API_KEY"],
            openai_api_base=self.config["OPENAI_API_BASE"],
            model=self.config.get("EMBEDDING_MODEL", "text-embedding-ada-002")
        )
    
    def _create_vector_store(self) -> Chroma:
        """Create the vector store."""
        # This would be configured based on your data storage
        # For now, using a placeholder
        return Chroma(
            collection_name="nutritional_hypotheticals",
            persist_directory="./data/vector_db",
            embedding_function=self.embedding_model
        )
    
    def _create_workflow(self) -> StateGraph:
        """Create the LangGraph workflow."""
        
        def expand_query(state: Dict) -> Dict:
            """Expand the user query for better retrieval."""
            logger.info("---NODE: Expanding Query---")
            
            # Use LLM to expand query based on chat history
            system_message = """You are an expert at expanding medical queries. 
            Expand the user's query to include relevant medical terms and context 
            while maintaining the original intent."""
            
            prompt = ChatPromptTemplate.from_messages([
                ("system", system_message),
                ("user", "Original Query: {query}\nChat History: {chat_history}\nExpanded Query:")
            ])
            
            chain = prompt | self.llm | StrOutputParser()
            expanded_query = chain.invoke({
                "query": state["query"],
                "chat_history": state.get("chat_history", "")
            })
            
            state["expanded_query"] = expanded_query
            return state
        
        def retrieve_context(state: Dict) -> Dict:
            """Retrieve relevant context from vector store."""
            logger.info("---NODE: Retrieving Context---")
            
            query = state["expanded_query"]
            retriever = self.vector_store.as_retriever(search_kwargs={"k": 5})
            docs = retriever.invoke(query)
            
            context = [
                {"content": doc.page_content, "metadata": doc.metadata}
                for doc in docs
            ]
            
            state["context"] = context
            return state
        
        def craft_response(state: Dict) -> Dict:
            """Generate response using retrieved context."""
            logger.info("---NODE: Crafting Response---")
            
            system_message = """You are an expert on nutritional disorders. 
            Provide a clear, helpful, and accurate response to the user's query 
            based ONLY on the provided context. If the context is insufficient, 
            state that. Cite sources if available."""
            
            prompt = ChatPromptTemplate.from_messages([
                ("system", system_message),
                ("user", "Query: {query}\nContext: {context}\nFeedback: {feedback}")
            ])
            
            chain = prompt | self.llm
            response = chain.invoke({
                "query": state["query"],
                "context": "\n".join([doc["content"] for doc in state["context"]]),
                "feedback": state.get("feedback", "N/A")
            })
            
            state["response"] = response
            return state
        
        def score_groundedness(state: Dict) -> Dict:
            """Check if response is grounded in context."""
            logger.info("---NODE: Checking Groundedness---")
            
            system_message = """You are a grader. Evaluate if the response is grounded 
            in the context. Respond with '1' for yes or '0' for no. Only provide the number."""
            
            prompt = ChatPromptTemplate.from_messages([
                ("system", system_message),
                ("user", "Context: {context}\nResponse: {response}\nScore:")
            ])
            
            chain = prompt | self.llm | StrOutputParser()
            score_str = chain.invoke({
                "context": "\n".join([doc["content"] for doc in state["context"]]),
                "response": state["response"].content
            })
            
            try:
                score = float(score_str.strip())
            except ValueError:
                score = 0.0
            
            state["groundedness_score"] = score
            state["groundedness_loop_count"] = state.get("groundedness_loop_count", 0) + 1
            return state
        
        def check_precision(state: Dict) -> Dict:
            """Check if response addresses the query precisely."""
            logger.info("---NODE: Checking Precision---")
            
            system_message = """You are a grader. Evaluate if the response precisely 
            answers the query. Respond with '1' for yes or '0' for no. Only provide the number."""
            
            prompt = ChatPromptTemplate.from_messages([
                ("system", system_message),
                ("user", "Query: {query}\nResponse: {response}\nScore:")
            ])
            
            chain = prompt | self.llm | StrOutputParser()
            score_str = chain.invoke({
                "query": state["query"],
                "response": state["response"].content
            })
            
            try:
                score = float(score_str.strip())
            except ValueError:
                score = 0.0
            
            state["precision_score"] = score
            state["precision_loop_count"] = state.get("precision_loop_count", 0) + 1
            return state
        
        def refine_response(state: Dict) -> Dict:
            """Refine response based on feedback."""
            logger.info("---NODE: Refining Response---")
            
            system_message = """You are an expert evaluator. The previous response was 
            not grounded in the provided context. Provide a bulleted list of suggestions 
            for how to improve the response to be more faithful to the context."""
            
            prompt = ChatPromptTemplate.from_messages([
                ("system", system_message),
                ("user", "Query: {query}\nContext: {context}\nResponse to Fix: {response}\nSuggestions:")
            ])
            
            chain = prompt | self.llm | StrOutputParser()
            suggestions = chain.invoke({
                "query": state["query"],
                "context": "\n".join([doc["content"] for doc in state["context"]]),
                "response": state["response"].content
            })
            
            state["feedback"] = suggestions
            return state
        
        def refine_query(state: Dict) -> Dict:
            """Refine query based on feedback."""
            logger.info("---NODE: Refining Query---")
            
            system_message = """You are a query optimization expert for RAG systems. 
            The previous query did not yield precise results. Provide a bulleted list 
            of keywords or phrases that could be added to improve retrieval."""
            
            prompt = ChatPromptTemplate.from_messages([
                ("system", system_message),
                ("user", "Original Query: {query}\nExpanded Query Used: {expanded_query}\nSuggestions:")
            ])
            
            chain = prompt | self.llm | StrOutputParser()
            suggestions = chain.invoke({
                "query": state["query"],
                "expanded_query": state["expanded_query"]
            })
            
            state["query_feedback"] = suggestions
            return state
        
        def should_continue_groundedness(state: Dict) -> str:
            """Decide whether to continue groundedness checking."""
            if state["groundedness_score"] >= 1.0:
                return "check_precision"
            if state.get("groundedness_loop_count", 0) >= state.get("loop_max_iter", 2):
                return "max_iterations_reached"
            return "refine_response"
        
        def should_continue_precision(state: Dict) -> str:
            """Decide whether to continue precision checking."""
            if state["precision_score"] >= 1.0:
                return "pass"
            if state.get("precision_loop_count", 0) >= state.get("loop_max_iter", 2):
                return "max_iterations_reached"
            return "refine_query"
        
        def max_iterations_reached(state: Dict) -> Dict:
            """Handle case when max iterations reached."""
            logger.info("---NODE: Max Iterations Reached---")
            state["response"] = AIMessage(content="I'm unable to refine the response further. Please try rephrasing your question.")
            return state
        
        # Create the workflow graph
        workflow = StateGraph(AgentState)
        
        # Add nodes
        workflow.add_node("expand_query", expand_query)
        workflow.add_node("retrieve_context", retrieve_context)
        workflow.add_node("craft_response", craft_response)
        workflow.add_node("score_groundedness", score_groundedness)
        workflow.add_node("check_precision", check_precision)
        workflow.add_node("refine_response", refine_response)
        workflow.add_node("refine_query", refine_query)
        workflow.add_node("max_iterations_reached", max_iterations_reached)
        
        # Define edges
        workflow.set_entry_point("expand_query")
        workflow.add_edge("expand_query", "retrieve_context")
        workflow.add_edge("retrieve_context", "craft_response")
        workflow.add_edge("craft_response", "score_groundedness")
        workflow.add_edge("refine_response", "craft_response")
        workflow.add_edge("refine_query", "expand_query")
        workflow.add_edge("max_iterations_reached", END)
        
        # Add conditional edges
        workflow.add_conditional_edges(
            "score_groundedness",
            should_continue_groundedness,
            {
                "check_precision": "check_precision",
                "refine_response": "refine_response",
                "max_iterations_reached": "max_iterations_reached"
            }
        )
        
        workflow.add_conditional_edges(
            "check_precision",
            should_continue_precision,
            {
                "pass": END,
                "refine_query": "refine_query",
                "max_iterations_reached": "max_iterations_reached"
            }
        )
        
        return workflow.compile()
    
    def invoke(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Invoke the workflow with given inputs."""
        return self.workflow.invoke(inputs)

def create_workflow(config: Dict[str, Any]) -> NutritionWorkflow:
    """
    Create a nutrition workflow instance.
    
    Args:
        config: Configuration dictionary
        
    Returns:
        NutritionWorkflow instance
    """
    return NutritionWorkflow(config)

