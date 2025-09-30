#!/usr/bin/env python3
"""
Smart Nutrition Disorder Specialist Bot
Main Streamlit application for the nutrition disorder specialist chatbot.
"""

import os
import json
import streamlit as st
from typing import Dict, List, Any
from datetime import datetime

# Import our custom modules
from utils.config import load_config, get_api_keys
from agents.rag_agent import NutritionBot
from agents.workflow import create_workflow

def main():
    """Main function to run the Streamlit application."""
    
    # Set page config
    st.set_page_config(
        page_title="Smart Nutrition Disorder Specialist",
        page_icon="🥗",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Custom CSS for better styling
    st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        color: #2E8B57;
        text-align: center;
        margin-bottom: 2rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .chat-container {
        max-height: 600px;
        overflow-y: auto;
        padding: 1rem;
        border: 1px solid #ddd;
        border-radius: 10px;
        background-color: #f9f9f9;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Header
    st.markdown('<h1 class="main-header">🥗 Smart Nutrition Disorder Specialist</h1>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">AI-powered assistant for healthcare professionals</p>', unsafe_allow_html=True)
    
    # Initialize session state
    if 'chatbot' not in st.session_state:
        try:
            # Load configuration and create workflow
            config = load_config()
            workflow = create_workflow(config)
            st.session_state.chatbot = NutritionBot(workflow, config)
            st.success("✅ Chatbot initialized successfully!")
        except Exception as e:
            st.error(f"❌ Failed to initialize chatbot: {str(e)}")
            st.stop()
    
    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []
    
    if 'user_id' not in st.session_state:
        st.session_state.user_id = None
    
    # Sidebar for user information and settings
    with st.sidebar:
        st.header("👤 User Information")
        
        # User login form
        if st.session_state.user_id is None:
            with st.form("login_form", clear_on_submit=True):
                user_id = st.text_input("Enter your name:", placeholder="Dr. Smith")
                submit_button = st.form_submit_button("Login")
                
                if submit_button and user_id:
                    st.session_state.user_id = user_id
                    st.session_state.chat_history.append({
                        "role": "assistant", 
                        "content": f"Welcome, {user_id}! I'm your AI Nutrition Disorder Specialist. How can I help you today?"
                    })
                    st.rerun()
        else:
            st.success(f"Logged in as: {st.session_state.user_id}")
            
            if st.button("Logout"):
                st.session_state.user_id = None
                st.session_state.chat_history = []
                st.rerun()
        
        # Clear chat history
        if st.button("🗑️ Clear Chat History"):
            st.session_state.chat_history = []
            st.rerun()
        
        # Information section
        st.header("ℹ️ About")
        st.info("""
        This AI specialist can help with:
        - Nutritional disorder diagnosis
        - Treatment recommendations
        - Symptom analysis
        - Dietary guidance
        - Medical references
        """)
        
        st.header("⚠️ Disclaimer")
        st.warning("""
        This tool is for educational purposes only.
        Always consult with qualified healthcare
        professionals for medical decisions.
        """)
    
    # Main chat interface
    if st.session_state.user_id:
        # Display chat history
        if st.session_state.chat_history:
            st.markdown('<div class="chat-container">', unsafe_allow_html=True)
            
            for message in st.session_state.chat_history:
                with st.chat_message(message["role"]):
                    st.write(message["content"])
            
            st.markdown('</div>', unsafe_allow_html=True)
        
        # Chat input
        user_query = st.chat_input("Ask about nutrition disorders, symptoms, or treatments...")
        
        if user_query:
            # Add user message to history
            st.session_state.chat_history.append({"role": "user", "content": user_query})
            
            # Display user message
            with st.chat_message("user"):
                st.write(user_query)
            
            # Process query and display response
            with st.chat_message("assistant"):
                with st.spinner("🤔 Analyzing your question..."):
                    try:
                        response = st.session_state.chatbot.handle_customer_query(
                            st.session_state.user_id, 
                            user_query
                        )
                        st.write(response)
                        st.session_state.chat_history.append({
                            "role": "assistant", 
                            "content": response
                        })
                    except Exception as e:
                        error_msg = f"Sorry, I encountered an error: {str(e)}"
                        st.error(error_msg)
                        st.session_state.chat_history.append({
                            "role": "assistant", 
                            "content": error_msg
                        })
    else:
        # Welcome screen
        st.markdown("""
        <div style="text-align: center; padding: 2rem;">
            <h2>Welcome to the Smart Nutrition Disorder Specialist</h2>
            <p>Please log in using the sidebar to start your consultation.</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Example queries
        st.header("💡 Example Questions")
        example_queries = [
            "What are the symptoms of scurvy?",
            "How is iron deficiency anemia diagnosed?",
            "What are the dietary recommendations for diabetes?",
            "What causes vitamin D deficiency?",
            "How do you treat malnutrition in children?"
        ]
        
        for query in example_queries:
            if st.button(f"❓ {query}", key=f"example_{query}"):
                st.info(f"Example question: {query}")
                st.write("Log in to ask this question!")

if __name__ == "__main__":
    main()

