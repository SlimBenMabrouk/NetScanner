#!/bin/bash
# NetScanner Installation Script for Linux/macOS

set -e

echo "╔═══════════════════════════════════════════════════════════╗"
echo "║         NetScanner Installation Script                    ║"
echo "╚═══════════════════════════════════════════════════════════╝"
echo ""

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if running as root for certain operations
check_root() {
    if [ "$EUID" -ne 0 ]; then 
        echo -e "${YELLOW}Note: Some features require root privileges${NC}"
        echo "You can run 'sudo ./install.sh' for full installation"
    fi
}

# Detect OS
detect_os() {
    if [[ "$OSTYPE" == "linux-gnu"* ]]; then
        OS="linux"
        if [ -f /etc/debian_version ]; then
            DISTRO="debian"
        elif [ -f /etc/redhat-release ]; then
            DISTRO="redhat"
        elif [ -f /etc/arch-release ]; then
            DISTRO="arch"
        fi
    elif [[ "$OSTYPE" == "darwin"* ]]; then
        OS="macos"
    else
        OS="unknown"
    fi
    
    echo -e "${GREEN}✓${NC} Detected OS: $OS"
}

# Check Python version
check_python() {
    echo -n "Checking Python version... "
    
    if command -v python3 &> /dev/null; then
        PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
        PYTHON_MAJOR=$(echo $PYTHON_VERSION | cut -d'.' -f1)
        PYTHON_MINOR=$(echo $PYTHON_VERSION | cut -d'.' -f2)
        
        if [ "$PYTHON_MAJOR" -ge 3 ] && [ "$PYTHON_MINOR" -ge 9 ]; then
            echo -e "${GREEN}✓${NC} Python $PYTHON_VERSION"
            PYTHON_CMD="python3"
        else
            echo -e "${RED}✗${NC} Python 3.9+ required (found $PYTHON_VERSION)"
            exit 1
        fi
    else
        echo -e "${RED}✗${NC} Python 3 not found"
        exit 1
    fi
}

# Install system dependencies
install_system_deps() {
    echo ""
    echo "Installing system dependencies..."
    
    if [ "$OS" == "linux" ]; then
        if [ "$DISTRO" == "debian" ]; then
            sudo apt-get update
            sudo apt-get install -y python3-pip libpcap-dev tcpdump
        elif [ "$DISTRO" == "redhat" ]; then
            sudo dnf install -y python3-pip libpcap-devel tcpdump
        elif [ "$DISTRO" == "arch" ]; then
            sudo pacman -S --noconfirm python-pip libpcap tcpdump
        fi
    elif [ "$OS" == "macos" ]; then
        if command -v brew &> /dev/null; then
            brew install libpcap
        else
            echo -e "${YELLOW}Warning: Homebrew not found. Install from https://brew.sh${NC}"
        fi
    fi
    
    echo -e "${GREEN}✓${NC} System dependencies installed"
}

# Create virtual environment
create_venv() {
    echo ""
    echo "Creating virtual environment..."
    
    if [ -d "venv" ]; then
        echo -e "${YELLOW}Virtual environment already exists${NC}"
        read -p "Remove and recreate? (y/n) " -n 1 -r
        echo
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            rm -rf venv
        else
            return
        fi
    fi
    
    $PYTHON_CMD -m venv venv
    echo -e "${GREEN}✓${NC} Virtual environment created"
}

# Install Python dependencies
install_python_deps() {
    echo ""
    echo "Installing Python dependencies..."
    
    source venv/bin/activate
    pip install --upgrade pip
    pip install -r requirements.txt
    
    echo -e "${GREEN}✓${NC} Python dependencies installed"
}

# Set up capabilities (Linux only)
setup_capabilities() {
    if [ "$OS" == "linux" ] && [ "$EUID" -eq 0 ]; then
        echo ""
        echo "Setting up capabilities for non-root scanning..."
        
        PYTHON_BIN=$(which python3)
        setcap cap_net_raw,cap_net_admin=eip $PYTHON_BIN
        
        echo -e "${GREEN}✓${NC} Capabilities set"
    fi
}

# Create directories
create_directories() {
    echo ""
    echo "Creating directories..."
    
    mkdir -p results
    mkdir -p logs
    mkdir -p scripts
    
    echo -e "${GREEN}✓${NC} Directories created"
}

# Verify installation
verify_installation() {
    echo ""
    echo "Verifying installation..."
    
    source venv/bin/activate
    
    if $PYTHON_CMD netscanner.py --version &> /dev/null; then
        echo -e "${GREEN}✓${NC} NetScanner installed successfully"
    else
        echo -e "${RED}✗${NC} Installation verification failed"
        exit 1
    fi
}

# Print usage instructions
print_usage() {
    echo ""
    echo "╔═══════════════════════════════════════════════════════════╗"
    echo "║              Installation Complete!                        ║"
    echo "╚═══════════════════════════════════════════════════════════╝"
    echo ""
    echo "To use NetScanner:"
    echo ""
    echo "  1. Activate virtual environment:"
    echo "     source venv/bin/activate"
    echo ""
    echo "  2. Run scanner:"
    echo "     python netscanner.py --help"
    echo ""
    echo "  3. Example scan:"
    echo "     python netscanner.py -sT -p 80,443 scanme.nmap.org"
    echo ""
    echo "For more information, see:"
    echo "  - README.md (full documentation)"
    echo "  - QUICKSTART.md (quick start guide)"
    echo "  - EXAMPLES.md (usage examples)"
    echo ""
    echo -e "${YELLOW}⚠️  Remember: Only scan networks you own or have permission to test!${NC}"
    echo ""
}

# Main installation flow
main() {
    check_root
    detect_os
    check_python
    install_system_deps
    create_venv
    install_python_deps
    setup_capabilities
    create_directories
    verify_installation
    print_usage
}

# Run installation
main
