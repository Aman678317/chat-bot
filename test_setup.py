"""
Quick Test Script for AutoStream AI Agent
Validates all components before running the main agent.
"""

import sys
import os

def check_python_version():
    """Verify Python 3.9+"""
    version = sys.version_info
    if version.major >= 3 and version.minor >= 9:
        print("✅ Python version:", f"{version.major}.{version.minor}.{version.micro}")
        return True
    else:
        print("❌ Python 3.9+ required. Current:", f"{version.major}.{version.minor}")
        return False

def check_dependencies():
    """Check if all required packages are installed."""
    required = ["langchain", "langgraph", "openai", "python-dotenv", "pydantic"]
    missing = []
    
    for package in required:
        try:
            __import__(package)
            print(f"✅ {package} installed")
        except ImportError:
            print(f"❌ {package} NOT installed")
            missing.append(package)
    
    return len(missing) == 0, missing

def check_env_file():
    """Check if .env file exists and has API key."""
    if os.path.exists(".env"):
        print("✅ .env file found")
        
        # Check for API key
        with open(".env", "r") as f:
            content = f.read()
            if "GOOGLE_API_KEY" in content and len(content.split("=")) > 1:
                key_value = content.split("=")[1].strip()
                if key_value and key_value != "your_google_api_key_here":
                    print("✅ GOOGLE_API_KEY configured")
                    return True
            print("⚠️  GOOGLE_API_KEY not properly configured in .env")
            return False
    else:
        print("⚠️  .env file not found. Run: cp .env.example .env")
        return False

def check_data_json():
    """Verify data.json exists and is valid JSON."""
    try:
        import json
        with open("data.json", "r") as f:
            data = json.load(f)
            if "pricing" in data and "policies" in data:
                print("✅ data.json is valid and contains required fields")
                return True
    except FileNotFoundError:
        print("❌ data.json not found")
    except json.JSONDecodeError:
        print("❌ data.json is not valid JSON")
    
    return False

def test_rag_system():
    """Test RAG system initialization."""
    try:
        from dotenv import load_dotenv
        load_dotenv()
        
        print("\n🔍 Testing RAG System...")
        print("   Initializing embeddings (this may take 10-15 seconds)...")
        
        from langchain_google_genai import GoogleGenerativeAIEmbeddings
        embeddings = GoogleGenerativeAIEmbeddings(model="models/embedding-001")
        
        # Test embedding a sample text
        test_embedding = embeddings.embed_query("AutoStream pricing")
        print(f"✅ RAG system working. Embedding dimension: {len(test_embedding)}")
        return True
    except Exception as e:
        print(f"❌ RAG test failed: {e}")
        print("   Ensure GOOGLE_API_KEY is valid in .env")
        return False

def test_llm():
    """Test LLM connectivity."""
    try:
        from dotenv import load_dotenv
        from langchain_google_genai import ChatGoogleGenerativeAI
        
        load_dotenv()
        
        print("\n🤖 Testing LLM Connection...")
        llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash", temperature=0.7)
        response = llm.invoke("Say 'Hello from AutoStream'")
        print(f"✅ LLM working: {response.content[:50]}...")
        return True
    except Exception as e:
        print(f"❌ LLM test failed: {e}")
        return False

def main():
    """Run all checks."""
    print("\n" + "="*60)
    print("🔧 AutoStream AI Agent - Setup Validation")
    print("="*60)
    
    checks = [
        ("Python Version", check_python_version),
        ("Dependencies", lambda: check_dependencies()[0]),
        ("Environment File", check_env_file),
        ("Data/Knowledge Base", check_data_json),
        # Uncomment after setting OPENAI_API_KEY
        # ("RAG System", test_rag_system),
        # ("LLM Connection", test_llm),
    ]
    
    results = []
    for check_name, check_func in checks:
        print(f"\n📋 {check_name}...")
        try:
            result = check_func()
            results.append(result)
        except Exception as e:
            print(f"❌ Error: {e}")
            results.append(False)
    
    # Summary
    print("\n" + "="*60)
    passed = sum(results)
    total = len(results)
    print(f"📊 Results: {passed}/{total} checks passed")
    
    if all(results):
        print("\n✅ All checks passed! Ready to run: python main.py")
    else:
        print("\n⚠️  Please fix the issues above before running main.py")
    
    print("="*60 + "\n")

if __name__ == "__main__":
    main()
