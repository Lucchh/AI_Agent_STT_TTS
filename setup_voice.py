#!/usr/bin/env python3
"""
Setup script for Voice Agent dependencies
Installs and configures required audio libraries for the voice-enabled Mentor MCP agent.
"""

import subprocess
import sys
import os
import platform


def run_command(command, description):
    """Run a command and handle errors."""
    print(f"🔧 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed:")
        print(f"   Error: {e.stderr}")
        return False


def check_python_version():
    """Check if Python version is compatible."""
    print("🐍 Checking Python version...")
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print(f"❌ Python {version.major}.{version.minor} is not supported. Please use Python 3.8 or higher.")
        return False
    print(f"✅ Python {version.major}.{version.minor}.{version.micro} is compatible")
    return True


def install_system_dependencies():
    """Install system-level dependencies."""
    system = platform.system().lower()
    
    print(f"🖥️  Detected system: {system}")
    
    if system == "darwin":  # macOS
        print("🍎 Installing macOS dependencies...")
        # Check if Homebrew is installed
        if not run_command("which brew", "Checking Homebrew"):
            print("📦 Installing Homebrew...")
            run_command(
                '/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"',
                "Installing Homebrew"
            )
        
        # Install system dependencies
        run_command("brew install portaudio", "Installing PortAudio")
        run_command("brew install ffmpeg", "Installing FFmpeg")
        
    elif system == "linux":
        print("🐧 Installing Linux dependencies...")
        # Try different package managers
        if run_command("which apt", "Checking apt"):
            run_command("sudo apt update", "Updating package list")
            run_command("sudo apt install -y portaudio19-dev python3-pyaudio ffmpeg", "Installing audio dependencies")
        elif run_command("which yum", "Checking yum"):
            run_command("sudo yum install -y portaudio-devel python3-pyaudio ffmpeg", "Installing audio dependencies")
        elif run_command("which pacman", "Checking pacman"):
            run_command("sudo pacman -S --noconfirm portaudio python-pyaudio ffmpeg", "Installing audio dependencies")
        else:
            print("⚠️  Could not detect package manager. Please install PortAudio and FFmpeg manually.")
            
    elif system == "windows":
        print("🪟 Windows detected. Please install dependencies manually:")
        print("   1. Install Microsoft Visual C++ Build Tools")
        print("   2. Install PortAudio and FFmpeg")
        print("   3. Or use conda: conda install portaudio ffmpeg")
    else:
        print(f"⚠️  Unsupported system: {system}")


def install_python_dependencies():
    """Install Python dependencies."""
    print("📦 Installing Python dependencies...")
    
    # Upgrade pip first
    run_command(f"{sys.executable} -m pip install --upgrade pip", "Upgrading pip")
    
    # Install core dependencies
    dependencies = [
        "openai-whisper>=20231117",
        "pyttsx3>=2.90", 
        "pyaudio>=0.2.11",
        "numpy>=1.21.0",
        "scipy>=1.7.0",
        "crewai>=0.30.0",
        "mcp>=1.0.0",
        "requests",
        "nanda-adapter"
    ]
    
    for dep in dependencies:
        run_command(f"{sys.executable} -m pip install {dep}", f"Installing {dep}")


def test_installation():
    """Test if the installation works."""
    print("🧪 Testing installation...")
    
    test_code = """
try:
    import whisper
    import pyttsx3
    import pyaudio
    import numpy
    import scipy
    print("✅ All audio dependencies imported successfully!")
    
    # Test Whisper
    model = whisper.load_model("tiny")
    print("✅ Whisper model loaded successfully!")
    
    # Test TTS
    engine = pyttsx3.init()
    print("✅ TTS engine initialized successfully!")
    
    print("🎉 Installation test passed!")
    
except ImportError as e:
    print(f"❌ Import error: {e}")
except Exception as e:
    print(f"❌ Test error: {e}")
"""
    
    try:
        exec(test_code)
        return True
    except Exception as e:
        print(f"❌ Installation test failed: {e}")
        return False


def create_env_template():
    """Create a template .env file."""
    env_file = ".env"
    if os.path.exists(env_file):
        print(f"📄 {env_file} already exists, skipping creation")
        return
    
    print(f"📄 Creating {env_file} template...")
    
    env_content = """# Voice Agent Configuration
# Add your API keys here

# OpenAI API Key (for CrewAI agents)
OPENAI_API_KEY=your_openai_api_key_here

# Anthropic API Key (alternative to OpenAI)
# ANTHROPIC_API_KEY=your_anthropic_api_key_here

# Optional: Set a specific model
# MENTOR_MODEL=gpt-4o-mini
# MENTOR_MODEL_FALLBACK=gpt-4o

# Optional: Set domain for NANDA server
# DOMAIN_NAME=your_domain.example.com
"""
    
    try:
        with open(env_file, 'w') as f:
            f.write(env_content)
        print(f"✅ Created {env_file} template")
        print("📝 Please edit .env and add your API keys")
    except Exception as e:
        print(f"❌ Failed to create {env_file}: {e}")


def main():
    """Main setup function."""
    print("🎤 VOICE AGENT SETUP")
    print("="*40)
    print("Setting up speech capabilities for your Mentor MCP agent...")
    
    # Check Python version
    if not check_python_version():
        return
    
    print("\n🔧 Installing dependencies...")
    
    # Install system dependencies
    install_system_dependencies()
    
    # Install Python dependencies
    install_python_dependencies()
    
    # Create .env template
    create_env_template()
    
    # Test installation
    if test_installation():
        print("\n🎉 Setup completed successfully!")
        print("\n📋 Next steps:")
        print("1. Edit .env file and add your API keys")
        print("2. Run: python voice_demo.py")
        print("3. Choose your preferred demo mode")
        
        print("\n🎯 Available demos:")
        print("• Quick Demo: Shows how the system works (no microphone)")
        print("• Interactive Demo: Real voice interaction")
        print("• File Demo: Process pre-recorded audio files")
        
    else:
        print("\n❌ Setup completed with errors.")
        print("Please check the error messages above and try again.")
        print("\n💡 Troubleshooting tips:")
        print("• On macOS: Make sure Xcode command line tools are installed")
        print("• On Linux: Make sure you have sudo access for system packages")
        print("• On Windows: Consider using conda instead of pip")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⏹️  Setup interrupted by user")
    except Exception as e:
        print(f"\n❌ Unexpected error during setup: {e}")
