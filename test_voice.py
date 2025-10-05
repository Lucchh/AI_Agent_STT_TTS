#!/usr/bin/env python3
"""
Test script for voice functionality
Quick test to verify that voice components are working correctly.
"""

import sys
import os
from pathlib import Path

# Add mentor_mcp to path
sys.path.append(str(Path(__file__).parent))

def test_imports():
    """Test if all required modules can be imported."""
    print("🧪 Testing imports...")
    
    try:
        from mentor_mcp.audio_interface import AudioInterface, AUDIO_AVAILABLE
        print("✅ AudioInterface imported successfully")
        
        if AUDIO_AVAILABLE:
            print("✅ Audio dependencies available")
        else:
            print("❌ Audio dependencies not available")
            return False
            
        from mentor_mcp.voice_agent import VoiceAgent
        print("✅ VoiceAgent imported successfully")
        
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False


def test_audio_interface():
    """Test AudioInterface initialization."""
    print("\n🧪 Testing AudioInterface...")
    
    try:
        from mentor_mcp.audio_interface import AudioInterface
        
        # Test with tiny model for faster testing
        interface = AudioInterface(whisper_model="tiny")
        print("✅ AudioInterface initialized successfully")
        
        # Test TTS configuration
        interface.text_to_speech("Hello, this is a test.", blocking=True)
        print("✅ Text-to-speech test completed")
        
        interface.cleanup()
        return True
        
    except Exception as e:
        print(f"❌ AudioInterface test failed: {e}")
        return False


def test_voice_agent():
    """Test VoiceAgent initialization."""
    print("\n🧪 Testing VoiceAgent...")
    
    try:
        from mentor_mcp.voice_agent import VoiceAgent
        
        agent = VoiceAgent(whisper_model="tiny")
        print("✅ VoiceAgent initialized successfully")
        
        # Test intent detection
        is_startup = agent._is_startup_request("I have a startup idea")
        is_topic = not agent._is_startup_request("explain machine learning")
        
        if is_startup and is_topic:
            print("✅ Intent detection working correctly")
        else:
            print("❌ Intent detection not working correctly")
            
        agent.cleanup()
        return True
        
    except Exception as e:
        print(f"❌ VoiceAgent test failed: {e}")
        return False


def test_crewai_integration():
    """Test integration with existing CrewAI agents."""
    print("\n🧪 Testing CrewAI integration...")
    
    try:
        from mentor_mcp.main import explain_topic_plain, startup_brief_plain
        
        # Test topic explanation (with a simple topic)
        print("Testing topic explanation...")
        result = explain_topic_plain("artificial intelligence")
        if result and len(result) > 50:  # Should get a substantial response
            print("✅ Topic explanation working")
        else:
            print("❌ Topic explanation not working properly")
            return False
        
        # Test startup brief (with a simple idea)
        print("Testing startup brief...")
        result = startup_brief_plain("food delivery app")
        if result and len(result) > 100:  # Should get a substantial response
            print("✅ Startup brief working")
        else:
            print("❌ Startup brief not working properly")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ CrewAI integration test failed: {e}")
        return False


def main():
    """Run all tests."""
    print("🎤 VOICE FUNCTIONALITY TEST")
    print("="*40)
    
    # Check API key
    api_key = os.getenv("OPENAI_API_KEY") or os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        print("⚠️  No API key found. Set OPENAI_API_KEY or ANTHROPIC_API_KEY")
        print("Some tests may fail without API access.")
    
    tests = [
        ("Import Test", test_imports),
        ("AudioInterface Test", test_audio_interface),
        ("VoiceAgent Test", test_voice_agent),
        ("CrewAI Integration Test", test_crewai_integration),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n--- {test_name} ---")
        try:
            if test_func():
                passed += 1
                print(f"✅ {test_name} PASSED")
            else:
                print(f"❌ {test_name} FAILED")
        except Exception as e:
            print(f"❌ {test_name} FAILED with exception: {e}")
    
    print(f"\n📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Voice functionality is ready.")
    elif passed >= total - 1:
        print("⚠️  Most tests passed. Check failed tests above.")
    else:
        print("❌ Multiple tests failed. Check dependencies and configuration.")
    
    print("\n💡 Next steps:")
    print("1. Run: python voice_demo.py")
    print("2. Try: python setup_voice.py (if tests failed)")
    print("3. Check: VOICE_EXTENSION_WRITEUP.md for detailed documentation")


if __name__ == "__main__":
    main()
