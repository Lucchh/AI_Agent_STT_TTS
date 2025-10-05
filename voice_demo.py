#!/usr/bin/env python3
"""
Voice Agent Demo Script
Demonstrates the voice-enabled Mentor MCP agent with speech-to-text and text-to-speech capabilities.
"""

import os
import sys
import time
from pathlib import Path

# Add mentor_mcp to path
sys.path.append(str(Path(__file__).parent))

from mentor_mcp.voice_agent import VoiceAgent
from mentor_mcp.audio_interface import AUDIO_AVAILABLE


def check_dependencies():
    """Check if all required dependencies are available."""
    print("🔍 Checking dependencies...")
    
    if not AUDIO_AVAILABLE:
        print("❌ Audio dependencies not available!")
        print("Please install: pip install openai-whisper pyttsx3 pyaudio")
        return False
    
    # Check for API keys
    api_key = os.getenv("OPENAI_API_KEY") or os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        print("❌ No API key found!")
        print("Please set OPENAI_API_KEY or ANTHROPIC_API_KEY in your environment")
        return False
    
    print("✅ All dependencies available!")
    return True


def run_quick_demo():
    """Run a quick demonstration without requiring microphone input."""
    print("\n" + "="*60)
    print("🎬 QUICK DEMONSTRATION MODE")
    print("="*60)
    print("This demo shows how the voice agent would work with example inputs.")
    
    try:
        agent = VoiceAgent(whisper_model="base")
        
        # Demo scenarios
        demo_cases = [
            {
                "name": "Topic Explanation",
                "transcript": "Explain neural networks",
                "description": "User asks about a technical topic"
            },
            {
                "name": "Startup Brief",
                "transcript": "I want to create a startup that helps people learn languages through AI",
                "description": "User requests a startup analysis"
            }
        ]
        
        for i, case in enumerate(demo_cases, 1):
            print(f"\n--- Demo Case {i}: {case['name']} ---")
            print(f"📝 Simulated transcript: '{case['transcript']}'")
            print(f"📋 Description: {case['description']}")
            
            # Simulate the CrewAI processing (without actual API calls for demo)
            print("🤖 Processing with CrewAI agents...")
            time.sleep(2)  # Simulate processing time
            
            if "startup" in case['transcript'].lower():
                print("🚀 Using startup brief agents (Market Analyst, Technical Lead, etc.)")
                print("📊 Would generate: Market analysis, MVP design, GTM strategy, etc.")
            else:
                print("📚 Using topic explanation agents (Student researcher + Mentor)")
                print("📖 Would generate: Clear explanation with examples and applications")
            
            print("🗣️  Converting response to speech...")
            time.sleep(1)  # Simulate TTS time
            
            print("✅ Demo case complete!")
            
            if i < len(demo_cases):
                input("\nPress Enter to continue to next demo case...")
        
        agent.cleanup()
        print("\n🎉 Quick demonstration complete!")
        
    except Exception as e:
        print(f"❌ Error in demo: {e}")


def run_interactive_demo():
    """Run an interactive demo with actual voice input."""
    print("\n" + "="*60)
    print("🎤 INTERACTIVE VOICE DEMO")
    print("="*60)
    print("This demo uses your microphone and speakers for real voice interaction.")
    
    try:
        agent = VoiceAgent(
            whisper_model="base",  # Faster for demo
            voice_rate=180,
            voice_volume=0.8
        )
        
        print("\n🎯 Voice Agent Ready!")
        print("You can:")
        print("• Ask about any technical topic (e.g., 'Explain machine learning')")
        print("• Request a startup brief (e.g., 'I have an idea for a food delivery app')")
        print("• Say 'quit' to exit")
        
        choice = input("\nStart interactive demo? (y/n): ").strip().lower()
        
        if choice == 'y':
            agent.interactive_conversation(max_turns=3)
        else:
            print("Demo cancelled.")
        
        agent.cleanup()
        
    except Exception as e:
        print(f"❌ Error in interactive demo: {e}")


def run_file_demo():
    """Run demo with pre-recorded audio file."""
    print("\n" + "="*60)
    print("📁 FILE DEMO MODE")
    print("="*60)
    print("This demo processes a pre-recorded audio file.")
    
    # Look for audio files in the current directory
    audio_extensions = ['.wav', '.mp3', '.m4a', '.flac']
    audio_files = []
    
    for ext in audio_extensions:
        audio_files.extend(Path('.').glob(f'*{ext}'))
    
    if not audio_files:
        print("❌ No audio files found in current directory.")
        print(f"Please add an audio file with one of these extensions: {audio_extensions}")
        return
    
    print(f"Found audio files: {[f.name for f in audio_files]}")
    
    try:
        agent = VoiceAgent(whisper_model="base")
        
        for audio_file in audio_files[:1]:  # Process first audio file
            print(f"\n🎵 Processing: {audio_file.name}")
            
            result = agent.process_voice_input(
                audio_file=str(audio_file),
                auto_respond=True,
                show_transcript=True
            )
            
            if result["success"]:
                print(f"\n✅ Successfully processed audio file!")
                print(f"📊 Total time: {result['total_time']:.2f}s")
            else:
                print("❌ Failed to process audio file")
        
        agent.cleanup()
        
    except Exception as e:
        print(f"❌ Error in file demo: {e}")


def main():
    """Main demo interface."""
    print("🎤 VOICE AGENT DEMONSTRATION")
    print("="*40)
    print("Extending your Mentor MCP agent with speech capabilities!")
    
    # Check dependencies
    if not check_dependencies():
        print("\n💡 Quick Demo Mode (no audio required):")
        run_quick_demo()
        return
    
    print("\n🎯 Choose demo mode:")
    print("1. Quick Demo (no microphone required)")
    print("2. Interactive Demo (uses microphone and speakers)")
    print("3. File Demo (process pre-recorded audio)")
    print("4. All demos")
    
    choice = input("\nEnter choice (1-4): ").strip()
    
    try:
        if choice == "1":
            run_quick_demo()
        elif choice == "2":
            run_interactive_demo()
        elif choice == "3":
            run_file_demo()
        elif choice == "4":
            print("\n🎬 Running all demo modes...")
            run_quick_demo()
            input("\nPress Enter to continue to interactive demo...")
            run_interactive_demo()
            input("\nPress Enter to continue to file demo...")
            run_file_demo()
        else:
            print("Invalid choice. Running quick demo...")
            run_quick_demo()
            
    except KeyboardInterrupt:
        print("\n\n👋 Demo interrupted by user. Goodbye!")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
    
    print("\n🎉 Demo complete! Check out the documentation for more details.")


if __name__ == "__main__":
    main()
