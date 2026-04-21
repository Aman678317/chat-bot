"""
AutoStream AI Agent - LangGraph Implementation
A conversational agent that detects intent, retrieves product information via RAG,
and captures leads for high-intent users.
"""

import json
import os
from typing import Any, Dict, List
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from langgraph.graph import StateGraph
from typing_extensions import TypedDict


# Load environment variables
load_dotenv()

# ============================================================================
# 1. LOAD KNOWLEDGE BASE
# ============================================================================
def load_knowledge_base():
    """Load product data from JSON file."""
    with open("data.json", "r") as f:
        return json.load(f)


# ============================================================================
# 2. CREATE RAG SYSTEM
# ============================================================================
def create_rag_system():
    """Initialize FAISS vector store with product information."""
    
    knowledge_base = load_knowledge_base()
    
    # Convert knowledge base to documents
    documents = []
    
    # Add pricing information
    basic_pricing = knowledge_base["pricing"]["basic"]
    pro_pricing = knowledge_base["pricing"]["pro"]
    
    documents.append(Document(
        page_content=f"AutoStream Basic Plan: {basic_pricing['price']} per month. "
                     f"Includes {basic_pricing['videos_per_month']} videos per month at {basic_pricing['resolution']} resolution. "
                     f"Features: {', '.join(basic_pricing['features'])}",
        metadata={"type": "pricing", "plan": "basic"}
    ))
    
    documents.append(Document(
        page_content=f"AutoStream Pro Plan: {pro_pricing['price']} per month. "
                     f"Includes {pro_pricing['videos_per_month']} videos per month at {pro_pricing['resolution']} resolution. "
                     f"Features: {', '.join(pro_pricing['features'])}",
        metadata={"type": "pricing", "plan": "pro"}
    ))
    
    # Add policies
    policies = knowledge_base["policies"]
    documents.append(Document(
        page_content=f"Refund policy: {policies['refund_policy']}. Support: {policies['support']}. "
                     f"Cancellation: {policies['cancellation']}. Trial: {policies['trial']}",
        metadata={"type": "policy"}
    ))
    
    # Add FAQs
    for faq in knowledge_base["faq"]:
        documents.append(Document(
            page_content=f"Q: {faq['question']} A: {faq['answer']}",
            metadata={"type": "faq"}
        ))
    
    # Create embeddings and vector store
    try:
        embeddings = GoogleGenerativeAIEmbeddings(model="models/embedding-001")
        vector_store = FAISS.from_documents(documents, embeddings)
        return vector_store
    except Exception as e:
        print(f"Error creating RAG system: {e}")
        print("Make sure GOOGLE_API_KEY is set in .env file")
        raise


# ============================================================================
# 3. DEFINE STATE STRUCTURE
# ============================================================================
class AgentState(TypedDict):
    """Conversation state with memory."""
    messages: List[Dict[str, str]]  # Conversation history
    user_input: str
    intent: str
    response: str
    context: str  # Retrieved knowledge base context
    lead_data: Dict[str, str]  # Captured lead information


# ============================================================================
# 4. INTENT DETECTION NODE
# ============================================================================
def detect_intent_node(state: AgentState, llm: ChatGoogleGenerativeAI) -> AgentState:
    """Detect user intent using LLM."""
    
    user_input = state["user_input"].lower()
    messages = state["messages"]
    
    # Check if we are currently in the middle of capturing lead details
    is_lead_flow = False
    for msg in reversed(messages):
        if msg["role"] == "bot":
            last_bot_msg = msg["content"].lower()
            if any(phrase in last_bot_msg for phrase in ["provide your", "need your", "name", "email", "platform"]):
                is_lead_flow = True
            break
    
    # Rule-based quick intent detection
    if is_lead_flow or any(word in user_input for word in ["buy", "subscribe", "sign up", "pro", "upgrade", "youtube", "instagram"]):
        state["intent"] = "high_intent_lead"
    elif any(word in user_input for word in ["hi", "hello", "hey", "greetings"]):
        state["intent"] = "greeting"
    elif any(word in user_input for word in ["price", "cost", "plan", "pricing", "how much"]):
        state["intent"] = "pricing_inquiry"
    elif any(word in user_input for word in ["policy", "refund", "support", "cancel"]):
        state["intent"] = "policy_inquiry"
    else:
        state["intent"] = "general_inquiry"
    
    return state


# ============================================================================
# 5. RAG RETRIEVAL NODE
# ============================================================================
def retrieve_context_node(state: AgentState, vector_store: FAISS) -> AgentState:
    """Retrieve relevant context from knowledge base."""
    user_input = state["user_input"]
    intent = state["intent"]

    if intent in ["pricing_inquiry", "high_intent_lead", "policy_inquiry"]:
        # For specific inquiries, get more context
        docs = vector_store.similarity_search(user_input, k=2)
        state["context"] = "\n".join([doc.page_content for doc in docs])
    elif intent == "general_inquiry":
        # For general inquiries, get the most relevant doc
        docs = vector_store.similarity_search(user_input, k=1)
        state["context"] = docs[0].page_content if docs else "No relevant information found."
    else:
        # For greetings or other intents where RAG is not needed
        state["context"] = ""
    return state


# ============================================================================
# 6. RESPONSE GENERATION NODE
# ============================================================================
def generate_response_node(state: AgentState, llm: ChatGoogleGenerativeAI) -> AgentState:
    """Generate response based on intent and context."""
    
    # Build prompt based on intent
    if state["intent"] == "greeting":
        state["response"] = "Hello! 👋 Welcome to AutoStream AI Agent. How can I help you today? I can answer questions about our pricing plans, features, and policies."
    
    elif state["intent"] == "pricing_inquiry":
        prompt = f"""Based on the following context about AutoStream pricing, answer the user's question concisely and helpfully.
        
Context: {state['context']}

User question: {state['user_input']}

Provide a helpful response about pricing and features."""
        
        response = llm.invoke(prompt)
        state["response"] = str(response.content)
    
    elif state["intent"] == "high_intent_lead":
        prompt = f"""The user is showing interest in subscribing to AutoStream. Based on the context, 
suggest the appropriate plan and ask for their details (name, email, creator platform).

Context: {state['context']}

User: {state['user_input']}

Generate an engaging response that helps them choose a plan and transition to lead capture."""
        
        response = llm.invoke(prompt)
        state["response"] = str(response.content)
    
    elif state["intent"] == "policy_inquiry":
        prompt = f"""Answer the user's policy question based on the following information:

Context: {state['context']}

User question: {state['user_input']}

Provide a clear and accurate answer."""
        
        response = llm.invoke(prompt)
        state["response"] = str(response.content)
    
    else:
        state["response"] = "I can help you with information about AutoStream pricing, features, and policies. What would you like to know?"
    
    return state


# ============================================================================
# 7. LEAD CAPTURE TOOL
# ============================================================================
def mock_lead_capture(name: str, email: str, platform: str) -> Dict[str, str]:
    """Mock API call to capture lead information."""
    print(f"\n✅ Lead captured successfully!")
    print(f"   Name: {name}")
    print(f"   Email: {email}")
    print(f"   Platform: {platform}")
    return {"status": "success", "message": "Lead captured!"}


def collect_lead_info_node(state: AgentState, llm: ChatGoogleGenerativeAI) -> AgentState:
    """Collect user details for lead capture."""
    # This node only runs if the intent is high_intent_lead
    if state["intent"] != "high_intent_lead":
        return state

    # Extract info from conversation history using LLM
    history = "\n".join([f"{m['role']}: {m['content']}" for m in state["messages"]])
    
    prompt = f"""Extract the user's name, email, and creator platform (like YouTube, Instagram) from the conversation.
    Return ONLY a valid JSON object with keys "name", "email", and "platform". If a value is missing, use null.
    
    Conversation:
    {history}
    """
    
    try:
        result = str(llm.invoke(prompt).content)
        clean_json = result.replace("```json", "").replace("```", "").strip()
        data = json.loads(clean_json)
        
        name = data.get("name")
        email = data.get("email")
        platform = data.get("platform")
        
        if isinstance(name, str) and isinstance(email, str) and isinstance(platform, str) and name and email and platform:
            state["lead_data"] = {"name": name, "email": email, "platform": platform}
            mock_lead_capture(name, email, platform)
            state["response"] = f"🎉 Great! We've captured your information, {name}. A team member will contact you shortly on {email}."
        else:
            missing = []
            if not isinstance(name, str) or not name: missing.append("name")
            if not isinstance(email, str) or not email: missing.append("email")
            if not isinstance(platform, str) or not platform: missing.append("creator platform")
            
            if len(missing) < 3:
                state["response"] = f"Got it! Now I just need your {', '.join(missing)}."
            else:
                state["response"] += f"\n\nTo proceed, please provide your {', '.join(missing)}."
                
    except Exception as e:
        print(f"Extraction error: {e}")
        state["response"] = "I'm sorry, I had trouble extracting your details. Could you please provide your name, email, and creator platform again?"
    return state


# ============================================================================
# 8. BUILD LANGGRAPH WORKFLOW
# ============================================================================
def build_agent_graph(vector_store: FAISS, llm: ChatGoogleGenerativeAI) -> StateGraph:
    """Construct the LangGraph state machine."""
    
    workflow = StateGraph(AgentState)
    
    # Wrapper functions to provide explicit typing and avoid lambda type inference issues
    def call_detect_intent(state: AgentState) -> AgentState:
        return detect_intent_node(state, llm)
        
    def call_retrieve_context(state: AgentState) -> AgentState:
        return retrieve_context_node(state, vector_store)
        
    def call_generate_response(state: AgentState) -> AgentState:
        return generate_response_node(state, llm)
        
    def call_collect_lead(state: AgentState) -> AgentState:
        return collect_lead_info_node(state, llm)

    # Add nodes
    workflow.add_node("detect_intent", call_detect_intent)
    workflow.add_node("retrieve_context", call_retrieve_context)
    workflow.add_node("generate_response", call_generate_response)
    workflow.add_node("collect_lead", call_collect_lead)
    
    # Define edges
    workflow.set_entry_point("detect_intent")
    workflow.add_edge("detect_intent", "retrieve_context")
    workflow.add_edge("retrieve_context", "generate_response")
    
    # Conditional edge: if high-intent lead, collect info, otherwise finish.
    def should_collect_lead(state: AgentState) -> str:
        """Determine whether to proceed to lead capture or end the conversation turn."""
        if state["intent"] == "high_intent_lead":
            return "collect_lead"
        return "__end__"  # End the graph execution for this turn

    workflow.add_conditional_edges(
        "generate_response",
        should_collect_lead,
        {"collect_lead": "collect_lead", "__end__": "__end__"}
    )
    workflow.add_edge("collect_lead", "__end__") # Explicitly end the graph after lead capture
    return workflow


# ============================================================================
# 9. MAIN CHAT LOOP
# ============================================================================
def main():
    """Run the AutoStream AI Agent."""
    
    print("\n" + "="*70)
    print("🤖 AutoStream AI Agent - Initialized")
    print("="*70)
    print("Welcome! I'm the AutoStream AI Agent. I can help you with:")
    print("  • Pricing and feature information")
    print("  • Product questions and policies")
    print("  • Lead capture for ready-to-buy customers")
    print("\nType 'exit' to quit.\n")
    
    # Initialize components
    try:
        vector_store = create_rag_system()
        llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash", temperature=0.7)
        graph = build_agent_graph(vector_store, llm)
        app = graph.compile()
    except Exception as e:
        print(f"❌ Error initializing agent: {e}")
        print("Ensure GOOGLE_API_KEY is set in .env file")
        return
    
    # Conversation state
    conversation_history: List[Dict[str, str]] = []
    
    # Main conversation loop
    while True:
        try:
            user_input = input("\n👤 You: ").strip()
            
            if user_input.lower() == "exit":
                print("\n🤖 Bot: Thank you for using AutoStream AI Agent. Goodbye! 👋")
                break
            
            if not user_input:
                continue
            
            # Add to history
            conversation_history.append({"role": "user", "content": user_input})
            
            # Initialize state
            state = AgentState(
                messages=conversation_history,
                user_input=user_input,
                intent="",
                response="",
                context="",
                lead_data={}
            )
            
            # Run agent
            result = app.invoke(state)
            bot_response = result["response"]
            
            # Display response
            print(f"\n🤖 Bot: {bot_response}")
            
            # Add bot response to history
            conversation_history.append({"role": "bot", "content": bot_response})
            
        except KeyboardInterrupt:
            print("\n\n🤖 Bot: Session ended. Goodbye! 👋")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}")
            print("Please try again.")


if __name__ == "__main__":
    main()
