#!/usr/bin/env python3
"""
NetScanner - Desktop GUI Application
Standalone graphical interface using tkinter
"""

import sys
import asyncio
import threading
from pathlib import Path
from datetime import datetime
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog
from tkinter.font import Font

sys.path.insert(0, str(Path(__file__).parent / "backend"))

from backend.scanner import NetworkScanner
from backend.config import ScanConfig, TimingTemplate
from backend.utils import parse_targets
from backend.output import OutputManager


class NetScannerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("NetScanner v1 - Network Scanning Tool")
        self.root.geometry("1200x800")
        self.root.minsize(1000, 600)
        
        # Variables
        self.scanning = False
        self.current_scan = None
        self.stop_requested = False
        
        # Configure style
        self.setup_styles()
        
        # Create UI
        self.create_menu()
        self.create_header()
        self.create_main_content()
        self.create_status_bar()
        
        # Show welcome message
        self.show_welcome_message()
        
    def setup_styles(self):
        """Configure UI styles"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Modern color palette - Scanning theme
        self.bg_color = "#f5f6fa"
        self.header_color = "#1e3a5f"  # Dark blue for scanning theme
        self.accent_color = "#3498db"
        self.success_color = "#27ae60"
        self.error_color = "#e74c3c"
        self.warning_color = "#f39c12"
        self.info_color = "#9b59b6"
        
        # Configure styles
        style.configure('Header.TFrame', background=self.header_color)
        style.configure('Header.TLabel', background=self.header_color, 
                       foreground='white', font=('Arial', 16, 'bold'))
        style.configure('Accent.TButton', font=('Arial', 10, 'bold'))
        
        # Set main window background
        self.root.configure(bg=self.bg_color)
        
    def create_menu(self):
        """Create menu bar"""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Save Results", command=self.save_results)
        file_menu.add_command(label="Load Config", command=self.load_config)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit)
        
        # Scan menu
        scan_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Scan", menu=scan_menu)
        scan_menu.add_command(label="Start Scan", command=self.start_scan)
        scan_menu.add_command(label="Discover Network", command=self.discover_network)
        scan_menu.add_command(label="Quick Discover (ARP Cache)", command=self.quick_discover_network)
        scan_menu.add_command(label="Stop Scan", command=self.stop_scan)
        scan_menu.add_separator()
        scan_menu.add_command(label="Test Scan (localhost)", command=self.test_scan)
        scan_menu.add_separator()
        scan_menu.add_command(label="Clear Results", command=self.clear_results)
        
        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="Documentation", command=self.show_help)
        help_menu.add_command(label="About", command=self.show_about)
        
    def create_header(self):
        """Create header section"""
        header_frame = tk.Frame(self.root, bg=self.header_color, height=100)
        header_frame.pack(fill=tk.X, padx=0, pady=0)
        header_frame.pack_propagate(False)
        
        # Left side - Logo and title
        left_frame = tk.Frame(header_frame, bg=self.header_color)
        left_frame.pack(side=tk.LEFT, padx=30, pady=20)
        
        # Title with icon
        title_label = tk.Label(left_frame, text="🔍 NetScanner v1", 
                              bg=self.header_color, fg='white',
                              font=('Arial', 24, 'bold'))
        title_label.pack(anchor=tk.W)
        
        # Subtitle
        subtitle = tk.Label(left_frame, 
                           text="Network Scanning & Port Analysis Tool",
                           bg=self.header_color, fg='#ecf0f1',
                           font=('Arial', 11))
        subtitle.pack(anchor=tk.W, pady=(5, 0))
        
        # Right side - Quick stats
        right_frame = tk.Frame(header_frame, bg=self.header_color)
        right_frame.pack(side=tk.RIGHT, padx=30, pady=20)
        
        version_label = tk.Label(right_frame, text="v1.0.0", 
                                bg=self.header_color, fg='#95a5a6',
                                font=('Arial', 10))
        version_label.pack(anchor=tk.E)
        
    def create_main_content(self):
        """Create main content area"""
        # Main container
        main_frame = tk.Frame(self.root, bg=self.bg_color)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Left panel - Configuration (wider to show buttons)
        left_panel = tk.LabelFrame(main_frame, text="", 
                                   bg='white',
                                   relief=tk.FLAT,
                                   bd=2,
                                   padx=15, pady=15)
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, padx=(0, 5))
        left_panel.config(width=400)  # Make it wider
        
        # Make sure it doesn't shrink
        left_panel.pack_propagate(False)
        
        self.create_config_panel(left_panel)
        
        # Right panel - Results
        right_panel = tk.Frame(main_frame, bg=self.bg_color)
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(5, 0))
        
        self.create_results_panel(right_panel)
        
    def create_config_panel(self, parent):
        """Create configuration panel"""
        # Create a canvas with scrollbar for scrolling
        canvas = tk.Canvas(parent, bg='white', highlightthickness=0)
        scrollbar = tk.Scrollbar(parent, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg='white')
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Pack scrollbar and canvas
        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)
        
        # Now add all content to scrollable_frame instead of parent
        content_frame = scrollable_frame
        
        # Add some padding and background
        content_frame.configure(relief=tk.FLAT, borderwidth=0, bg='white')
        
        # Title for the panel
        panel_title = tk.Label(content_frame, text="⚙️ Scan Configuration", 
                              font=('Arial', 12, 'bold'),
                              fg='#2c3e50',
                              bg='white')
        panel_title.pack(anchor=tk.W, pady=(0, 15), padx=10)
        
        # Target
        target_label = tk.Label(content_frame, text="🎯 Target:", 
                               font=('Arial', 10, 'bold'),
                               fg='#34495e',
                               bg='white')
        target_label.pack(anchor=tk.W, pady=(5, 2), padx=10)
        
        tk.Label(content_frame, text="(IP, domain, or CIDR - no http://)", 
                font=('Arial', 8), 
                fg='#7f8c8d',
                bg='white').pack(anchor=tk.W, pady=(0, 5), padx=10)
        
        # Create a frame for better visibility
        target_frame = tk.Frame(content_frame, bg='white', relief=tk.SOLID, bd=1)
        target_frame.pack(fill=tk.X, pady=(0, 15), padx=10)
        
        self.target_entry = tk.Entry(target_frame, width=35, 
                                     font=('Arial', 11),
                                     bg='white', 
                                     fg='#2c3e50',
                                     relief=tk.FLAT,
                                     bd=0)
        self.target_entry.pack(fill=tk.X, padx=8, pady=8)
        self.target_entry.insert(0, "scanme.nmap.org")
        
        # Ports
        ports_label = tk.Label(content_frame, text="🔌 Ports:", 
                              font=('Arial', 10, 'bold'),
                              fg='#34495e',
                              bg='white')
        ports_label.pack(anchor=tk.W, pady=(5, 2), padx=10)
        
        tk.Label(content_frame, text="(e.g., 22,80,443 or 1-1000 - leave empty for top 1000)", 
                font=('Arial', 8), 
                fg='#7f8c8d',
                bg='white').pack(anchor=tk.W, pady=(0, 5), padx=10)
        
        # Create a frame for better visibility
        ports_frame = tk.Frame(content_frame, bg='white', relief=tk.SOLID, bd=1)
        ports_frame.pack(fill=tk.X, pady=(0, 15), padx=10)
        
        self.ports_entry = tk.Entry(ports_frame, width=35, 
                                    font=('Arial', 11),
                                    bg='white', 
                                    fg='#2c3e50',
                                    relief=tk.FLAT,
                                    bd=0)
        self.ports_entry.pack(fill=tk.X, padx=8, pady=8)
        # Leave empty by default to use top 1000 ports (like Nmap)
        
        # Quick port selection buttons
        quick_ports_frame = tk.Frame(content_frame, bg='white')
        quick_ports_frame.pack(fill=tk.X, pady=(5, 15), padx=10)
        
        tk.Label(quick_ports_frame, text="Quick Select:", 
                font=('Arial', 8, 'bold'), 
                fg='#7f8c8d',
                bg='white').pack(side=tk.LEFT, padx=(0, 5))
        
        # Quick port buttons
        quick_port_configs = [
            ("Top 10", "21,22,80,443,3389,8080,3306,445,23,25"),
            ("Top 30", "21,22,23,25,53,80,110,135,139,143,443,445,993,995,1433,3306,3389,5432,5900,6379,8080,8443,8888,9090,27017,5000,5001,8000,9000"),
            ("Web", "80,443,8080,8443,8000,8888,3000,9090"),
            ("DB", "3306,5432,1433,27017,6379,1521,5984,9042"),
            ("Clear", "")
        ]
        
        for label, ports in quick_port_configs:
            btn = tk.Button(quick_ports_frame, 
                           text=label,
                           command=lambda p=ports: self.set_ports(p),
                           bg='#ecf0f1',
                           fg='#2c3e50',
                           font=('Arial', 7),
                           relief=tk.FLAT,
                           bd=0,
                           cursor='hand2',
                           padx=5,
                           pady=2)
            btn.pack(side=tk.LEFT, padx=2)
            
            # Hover effect
            btn.bind('<Enter>', lambda e, b=btn: b.config(bg='#bdc3c7'))
            btn.bind('<Leave>', lambda e, b=btn: b.config(bg='#ecf0f1'))
        
        # Scan Type
        scan_type_label = tk.Label(content_frame, text="📡 Scan Type:", 
                                   font=('Arial', 10, 'bold'),
                                   fg='#34495e',
                                   bg='white')
        scan_type_label.pack(anchor=tk.W, pady=(10, 5), padx=10)
        
        self.scan_type_var = tk.StringVar(value="connect")
        scan_types = [
            ("TCP Connect (No Admin) ⭐", "connect"),
            ("TCP SYN (Requires Admin)", "syn"),
            ("UDP Scan", "udp"),
            ("Ping Scan Only", "ping")
        ]
        
        for text, value in scan_types:
            rb = tk.Radiobutton(content_frame, text=text, 
                               variable=self.scan_type_var, 
                               value=value,
                               font=('Arial', 9),
                               fg='#2c3e50',
                               bg='white',
                               selectcolor='#3498db',
                               activeforeground='#3498db',
                               activebackground='white',
                               cursor='hand2')
            rb.pack(anchor=tk.W, pady=2, padx=15)
        
        # Separator
        sep1 = tk.Frame(content_frame, height=2, bg='#ecf0f1')
        sep1.pack(fill=tk.X, pady=15, padx=10)
        
        # Detection Options
        detect_label = tk.Label(content_frame, text="🔍 Detection Options:", 
                               font=('Arial', 10, 'bold'),
                               fg='#34495e',
                               bg='white')
        detect_label.pack(anchor=tk.W, pady=(5, 5), padx=10)
        
        self.version_detect_var = tk.BooleanVar(value=True)
        cb1 = tk.Checkbutton(content_frame, text="Service Version Detection", 
                            variable=self.version_detect_var,
                            font=('Arial', 9),
                            fg='#2c3e50',
                            bg='white',
                            selectcolor='#27ae60',
                            activeforeground='#27ae60',
                            activebackground='white',
                            cursor='hand2')
        cb1.pack(anchor=tk.W, pady=2, padx=15)
        
        self.os_detect_var = tk.BooleanVar(value=True)
        cb2 = tk.Checkbutton(content_frame, text="OS Detection", 
                            variable=self.os_detect_var,
                            font=('Arial', 9),
                            fg='#2c3e50',
                            bg='white',
                            selectcolor='#27ae60',
                            activeforeground='#27ae60',
                            activebackground='white',
                            cursor='hand2')
        cb2.pack(anchor=tk.W, pady=2, padx=15)
        
        self.scripts_var = tk.BooleanVar(value=False)
        cb3 = tk.Checkbutton(content_frame, text="Run Security Scripts", 
                            variable=self.scripts_var,
                            font=('Arial', 9),
                            fg='#2c3e50',
                            bg='white',
                            selectcolor='#27ae60',
                            activeforeground='#27ae60',
                            activebackground='white',
                            cursor='hand2')
        cb3.pack(anchor=tk.W, pady=2, padx=15)
        
        # Separator
        sep2 = tk.Frame(content_frame, height=2, bg='#ecf0f1')
        sep2.pack(fill=tk.X, pady=15, padx=10)
        
        # Timing
        timing_label = tk.Label(content_frame, text="⏱️ Timing Template:", 
                               font=('Arial', 10, 'bold'),
                               fg='#34495e',
                               bg='white')
        timing_label.pack(anchor=tk.W, pady=(5, 5), padx=10)
        
        self.timing_var = tk.StringVar(value="3")
        timing_frame = tk.Frame(content_frame, bg='white')
        timing_frame.pack(fill=tk.X, pady=(0, 10))
        
        timings = [
            ("T0 (Paranoid)", "0"),
            ("T1 (Sneaky)", "1"),
            ("T2 (Polite)", "2"),
            ("T3 (Normal) ⭐", "3"),
            ("T4 (Aggressive)", "4"),
            ("T5 (Insane)", "5")
        ]
        
        for text, value in timings:
            rb = tk.Radiobutton(timing_frame, text=text, 
                               variable=self.timing_var, 
                               value=value,
                               font=('Arial', 9),
                               fg='#2c3e50',
                               bg='white',
                               selectcolor='#f39c12',
                               activeforeground='#f39c12',
                               activebackground='white',
                               cursor='hand2')
            rb.pack(anchor=tk.W, pady=1, padx=15)
        
        # Separator
        sep3 = tk.Frame(content_frame, height=2, bg='#ecf0f1')
        sep3.pack(fill=tk.X, pady=15, padx=10)
        
        # Ping Timeout for Network Discovery
        ping_timeout_label = tk.Label(content_frame, text="📡 Ping Timeout (Network Discovery):", 
                                     font=('Arial', 10, 'bold'),
                                     fg='#34495e',
                                     bg='white')
        ping_timeout_label.pack(anchor=tk.W, pady=(5, 5), padx=10)
        
        tk.Label(content_frame, text="Higher timeout finds more devices but slower", 
                font=('Arial', 8), 
                fg='#7f8c8d',
                bg='white').pack(anchor=tk.W, pady=(0, 5), padx=10)
        
        self.ping_timeout_var = tk.StringVar(value="600")
        ping_timeout_frame = tk.Frame(content_frame, bg='white')
        ping_timeout_frame.pack(fill=tk.X, pady=(0, 10))
        
        ping_timeouts = [
            ("Very Fast (300ms) ⚡", "300"),
            ("Fast (600ms) ⭐", "600"),
            ("Normal (1000ms)", "1000"),
            ("Slow (2000ms)", "2000")
        ]
        
        for text, value in ping_timeouts:
            rb = tk.Radiobutton(ping_timeout_frame, text=text, 
                               variable=self.ping_timeout_var, 
                               value=value,
                               font=('Arial', 9),
                               fg='#2c3e50',
                               bg='white',
                               selectcolor='#3498db',
                               activeforeground='#3498db',
                               activebackground='white',
                               cursor='hand2')
            rb.pack(anchor=tk.W, pady=1, padx=15)
        
        # Separator
        sep4 = tk.Frame(content_frame, height=2, bg='#ecf0f1')
        sep4.pack(fill=tk.X, pady=15, padx=10)
        
        # Buttons with beautiful styling
        button_frame = tk.Frame(content_frame, bg='white')
        button_frame.pack(fill=tk.X, pady=15, padx=10)
        
        # Start Scan Button - Large and prominent
        self.scan_button = tk.Button(button_frame, 
                                     text="🔍  START SCAN", 
                                     command=self.start_scan,
                                     bg='#3498db', 
                                     fg='white',
                                     font=('Arial', 13, 'bold'),
                                     relief=tk.FLAT,
                                     bd=0,
                                     cursor='hand2',
                                     activebackground='#2980b9',
                                     activeforeground='white',
                                     padx=20,
                                     pady=15)
        self.scan_button.pack(fill=tk.X, pady=(0, 10))
        
        # Add hover effect
        self.scan_button.bind('<Enter>', lambda e: self.scan_button.config(bg='#2980b9'))
        self.scan_button.bind('<Leave>', lambda e: self.scan_button.config(bg='#3498db'))
        
        # Discover Network Button - Green and inviting
        self.discover_button = tk.Button(button_frame, 
                                        text="🌐  DISCOVER NETWORK", 
                                        command=self.discover_network,
                                        bg='#27ae60', 
                                        fg='white',
                                        font=('Arial', 11, 'bold'),
                                        relief=tk.FLAT,
                                        bd=0,
                                        cursor='hand2',
                                        activebackground='#229954',
                                        activeforeground='white',
                                        padx=15,
                                        pady=12)
        self.discover_button.pack(fill=tk.X, pady=(0, 10))
        
        # Add hover effect
        self.discover_button.bind('<Enter>', lambda e: self.discover_button.config(bg='#229954'))
        self.discover_button.bind('<Leave>', lambda e: self.discover_button.config(bg='#27ae60'))
        
        # Quick Discover Button - Fast method using ARP cache
        self.quick_discover_button = tk.Button(button_frame, 
                                              text="⚡  QUICK DISCOVER (ARP Cache)", 
                                              command=self.quick_discover_network,
                                              bg='#f39c12', 
                                              fg='white',
                                              font=('Arial', 10, 'bold'),
                                              relief=tk.FLAT,
                                              bd=0,
                                              cursor='hand2',
                                              activebackground='#e67e22',
                                              activeforeground='white',
                                              padx=15,
                                              pady=10)
        self.quick_discover_button.pack(fill=tk.X, pady=(0, 10))
        
        # Add hover effect
        self.quick_discover_button.bind('<Enter>', lambda e: self.quick_discover_button.config(bg='#e67e22'))
        self.quick_discover_button.bind('<Leave>', lambda e: self.quick_discover_button.config(bg='#f39c12'))
        
        # Test Scan Button - Purple for testing
        self.test_button = tk.Button(button_frame, 
                                     text="🧪  TEST SCAN (Localhost)", 
                                     command=self.test_scan,
                                     bg='#9b59b6', 
                                     fg='white',
                                     font=('Arial', 10, 'bold'),
                                     relief=tk.FLAT,
                                     bd=0,
                                     cursor='hand2',
                                     activebackground='#8e44ad',
                                     activeforeground='white',
                                     padx=15,
                                     pady=10)
        self.test_button.pack(fill=tk.X, pady=(0, 10))
        
        # Add hover effect
        self.test_button.bind('<Enter>', lambda e: self.test_button.config(bg='#8e44ad'))
        self.test_button.bind('<Leave>', lambda e: self.test_button.config(bg='#9b59b6'))
        
        # Test IP Button - Cyan for diagnostics
        self.test_ip_button = tk.Button(button_frame, 
                                        text="🔍  TEST SINGLE IP", 
                                        command=self.test_single_ip,
                                        bg='#16a085', 
                                        fg='white',
                                        font=('Arial', 10, 'bold'),
                                        relief=tk.FLAT,
                                        bd=0,
                                        cursor='hand2',
                                        activebackground='#138d75',
                                        activeforeground='white',
                                        padx=15,
                                        pady=10)
        self.test_ip_button.pack(fill=tk.X, pady=(0, 10))
        
        # Add hover effect
        self.test_ip_button.bind('<Enter>', lambda e: self.test_ip_button.config(bg='#138d75'))
        self.test_ip_button.bind('<Leave>', lambda e: self.test_ip_button.config(bg='#16a085'))
        
        # Stop Button - Red for danger
        self.stop_button = tk.Button(button_frame, 
                                     text="⏹  STOP SCAN", 
                                     command=self.stop_scan,
                                     bg='#e74c3c', 
                                     fg='white',
                                     font=('Arial', 10, 'bold'),
                                     relief=tk.FLAT,
                                     bd=0,
                                     state=tk.DISABLED,
                                     cursor='hand2',
                                     activebackground='#c0392b',
                                     activeforeground='white',
                                     padx=15,
                                     pady=10)
        self.stop_button.pack(fill=tk.X, pady=(0, 5))
        
        # Add hover effect
        self.stop_button.bind('<Enter>', lambda e: self.stop_button.config(bg='#c0392b') if self.scanning else None)
        self.stop_button.bind('<Leave>', lambda e: self.stop_button.config(bg='#e74c3c') if self.scanning else None)
        
    def create_results_panel(self, parent):
        """Create results panel"""
        # Notebook for tabs
        self.notebook = ttk.Notebook(parent)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        # Console tab
        console_frame = ttk.Frame(self.notebook)
        self.notebook.add(console_frame, text="📋 Console Output")
        
        self.console_text = scrolledtext.ScrolledText(console_frame, 
                                                      wrap=tk.WORD,
                                                      font=('Consolas', 10),
                                                      bg='#1e1e1e', fg='#00ff00')
        self.console_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Results tab
        results_frame = ttk.Frame(self.notebook)
        self.notebook.add(results_frame, text="📊 Scan Results")
        
        # Treeview for results
        tree_frame = ttk.Frame(results_frame)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Scrollbars
        tree_scroll_y = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL)
        tree_scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        
        tree_scroll_x = ttk.Scrollbar(tree_frame, orient=tk.HORIZONTAL)
        tree_scroll_x.pack(side=tk.BOTTOM, fill=tk.X)
        
        # Treeview
        self.results_tree = ttk.Treeview(tree_frame, 
                                        columns=('Host', 'Port', 'State', 'Service', 'Version'),
                                        show='tree headings',
                                        yscrollcommand=tree_scroll_y.set,
                                        xscrollcommand=tree_scroll_x.set,
                                        height=20)
        
        tree_scroll_y.config(command=self.results_tree.yview)
        tree_scroll_x.config(command=self.results_tree.xview)
        
        # Configure columns with better widths
        self.results_tree.heading('#0', text='🖥️  IP Address / Hostname')
        self.results_tree.heading('Host', text='')
        self.results_tree.heading('Port', text='Port')
        self.results_tree.heading('State', text='State')
        self.results_tree.heading('Service', text='Service')
        self.results_tree.heading('Version', text='Version / Details')
        
        self.results_tree.column('#0', width=300, minwidth=200)
        self.results_tree.column('Host', width=0, minwidth=0, stretch=False)  # Hidden
        self.results_tree.column('Port', width=100, minwidth=80)
        self.results_tree.column('State', width=100, minwidth=80)
        self.results_tree.column('Service', width=150, minwidth=100)
        self.results_tree.column('Version', width=250, minwidth=150)
        
        self.results_tree.pack(fill=tk.BOTH, expand=True)
        
        # Tags for colors and styling
        self.results_tree.tag_configure('host', font=('Arial', 10, 'bold'), foreground='#2c3e50')
        self.results_tree.tag_configure('open', foreground='#27ae60', font=('Arial', 9))
        self.results_tree.tag_configure('closed', foreground='#e74c3c')
        self.results_tree.tag_configure('filtered', foreground='#f39c12')
        
        # Bind double-click to scan selected host
        self.results_tree.bind('<Double-Button-1>', self.on_tree_double_click)
        
        # Bind right-click to show context menu
        self.results_tree.bind('<Button-3>', self.show_context_menu)
        
        # Create context menu
        self.context_menu = tk.Menu(self.root, tearoff=0)
        self.context_menu.add_command(label="🔍 Scan This Host", command=self.scan_selected_host)
        self.context_menu.add_command(label="🔍 Quick Scan (Common Ports)", command=self.quick_scan_selected)
        self.context_menu.add_command(label="🔍 Full Scan (All Ports)", command=self.full_scan_selected)
        self.context_menu.add_separator()
        self.context_menu.add_command(label="📋 Copy IP Address", command=self.copy_ip)
        self.context_menu.add_command(label="📋 Copy Hostname", command=self.copy_hostname)
        self.context_menu.add_separator()
        self.context_menu.add_command(label="🌐 Open in Browser (http)", command=self.open_in_browser_http)
        self.context_menu.add_command(label="🔒 Open in Browser (https)", command=self.open_in_browser_https)
        self.context_menu.add_separator()
        self.context_menu.add_command(label="ℹ️ Show Details", command=self.show_host_details)
        
    def create_status_bar(self):
        """Create status bar"""
        self.status_bar = tk.Frame(self.root, relief=tk.SUNKEN, bg='#ecf0f1', height=40)
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        self.status_bar.pack_propagate(False)
        
        # Left side - Status message
        left_frame = tk.Frame(self.status_bar, bg='#ecf0f1')
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        self.status_label = tk.Label(left_frame, text="Ready", 
                                     font=('Arial', 9),
                                     bg='#ecf0f1',
                                     fg='#2c3e50',
                                     anchor=tk.W)
        self.status_label.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        # Right side - Progress and time
        right_frame = tk.Frame(self.status_bar, bg='#ecf0f1')
        right_frame.pack(side=tk.RIGHT, padx=10, pady=5)
        
        # Time label
        self.time_label = tk.Label(right_frame, text="", 
                                   font=('Arial', 9, 'bold'),
                                   bg='#ecf0f1',
                                   fg='#3498db')
        self.time_label.pack(side=tk.RIGHT, padx=(10, 0))
        
        # Progress bar
        self.progress_bar = ttk.Progressbar(right_frame, 
                                           mode='indeterminate',
                                           length=200)
        self.progress_bar.pack(side=tk.RIGHT)
        
        # Timer variables
        self.scan_start_time = None
        self.timer_running = False
        
    def log(self, message, level='info'):
        """Log message to console"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        # Color codes
        colors = {
            'info': '#00ff00',
            'warning': '#ffaa00',
            'error': '#ff0000',
            'success': '#00ffff'
        }
        
        self.console_text.insert(tk.END, f"[{timestamp}] {message}\n")
        self.console_text.see(tk.END)
        self.console_text.update()
        
    def test_scan(self):
        """Test scan of localhost to verify scanner works"""
        self.log("", 'info')
        self.log("🧪 Running test scan of localhost...", 'info')
        self.log("This will scan your own computer to verify the scanner works.", 'info')
        self.log("", 'info')
        
        # Set localhost as target
        self.target_entry.delete(0, tk.END)
        self.target_entry.insert(0, "127.0.0.1")
        
        # Set common ports
        self.ports_entry.delete(0, tk.END)
        self.ports_entry.insert(0, "80,443,3306,5432,8080")
        
        # Start scan
        self.start_scan()
    
    def test_single_ip(self):
        """Test a single IP to diagnose connectivity issues"""
        from tkinter import simpledialog
        
        # Ask user for IP
        ip = simpledialog.askstring("Test Single IP", 
                                    "Enter IP address to test:\n\n"
                                    "Example: 192.168.1.100\n\n"
                                    "This will test if the device responds to ping.",
                                    parent=self.root)
        
        if not ip:
            return
        
        # Validate IP format
        import re
        if not re.match(r'^\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}$', ip):
            messagebox.showerror("Invalid IP", "Please enter a valid IP address!")
            return
        
        # Clear console and show test
        self.clear_results()
        self.log("=" * 60, 'info')
        self.log(f"🔍 TESTING SINGLE IP: {ip}", 'info')
        self.log("=" * 60, 'info')
        self.log("", 'info')
        
        # Run test in thread
        import threading
        test_thread = threading.Thread(target=self.run_single_ip_test, args=(ip,), daemon=True)
        test_thread.start()
    
    def run_single_ip_test(self, ip):
        """Run diagnostic test on single IP"""
        import socket
        import subprocess
        import platform
        
        self.root.after(0, self.log, f"📡 Testing: {ip}", 'info')
        self.root.after(0, self.log, "", 'info')
        
        # Test 1: Ping test
        self.root.after(0, self.log, "Test 1: Ping Test", 'info')
        self.root.after(0, self.log, "-" * 40, 'info')
        
        try:
            param = '-n' if platform.system().lower() == 'windows' else '-c'
            timeout_param = '-w' if platform.system().lower() == 'windows' else '-W'
            
            # Try with current timeout setting
            timeout_ms = int(self.ping_timeout_var.get())
            timeout_seconds = timeout_ms / 1000.0
            timeout_value = str(timeout_ms) if platform.system().lower() == 'windows' else str(int(timeout_seconds))
            
            self.root.after(0, self.log, f"⏱️  Using timeout: {timeout_ms}ms", 'info')
            
            command = ['ping', param, '4', timeout_param, timeout_value, ip]
            result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, 
                                  timeout=timeout_seconds * 4 + 2, text=True)
            
            if result.returncode == 0:
                self.root.after(0, self.log, f"✅ PING SUCCESS - Device responded!", 'success')
                # Show ping output
                lines = result.stdout.split('\n')
                for line in lines:
                    if 'time=' in line.lower() or 'reply' in line.lower():
                        self.root.after(0, self.log, f"   {line.strip()}", 'success')
            else:
                self.root.after(0, self.log, f"❌ PING FAILED - No response", 'error')
                self.root.after(0, self.log, f"   Device might be:", 'warning')
                self.root.after(0, self.log, f"   • Powered off", 'warning')
                self.root.after(0, self.log, f"   • Firewall blocking ping", 'warning')
                self.root.after(0, self.log, f"   • On different network", 'warning')
        except Exception as e:
            self.root.after(0, self.log, f"❌ PING ERROR: {str(e)}", 'error')
        
        self.root.after(0, self.log, "", 'info')
        
        # Test 2: Port scan (common ports)
        self.root.after(0, self.log, "Test 2: Port Scan (Common Ports)", 'info')
        self.root.after(0, self.log, "-" * 40, 'info')
        
        common_ports = [22, 80, 135, 139, 443, 445, 3389, 8080]
        open_ports = []
        
        for port in common_ports:
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(1)
                result = sock.connect_ex((ip, port))
                sock.close()
                
                if result == 0:
                    open_ports.append(port)
                    self.root.after(0, self.log, f"   ✅ Port {port} - OPEN", 'success')
            except:
                pass
        
        if open_ports:
            self.root.after(0, self.log, "", 'info')
            self.root.after(0, self.log, f"✅ Found {len(open_ports)} open port(s)", 'success')
        else:
            self.root.after(0, self.log, f"   ❌ No open ports found", 'warning')
            self.root.after(0, self.log, f"   Device might have firewall enabled", 'warning')
        
        self.root.after(0, self.log, "", 'info')
        
        # Test 3: DNS lookup
        self.root.after(0, self.log, "Test 3: DNS Lookup", 'info')
        self.root.after(0, self.log, "-" * 40, 'info')
        
        try:
            socket.setdefaulttimeout(2)
            hostname = socket.gethostbyaddr(ip)[0]
            self.root.after(0, self.log, f"   ✅ Hostname: {hostname}", 'success')
        except:
            self.root.after(0, self.log, f"   ❌ No hostname found", 'warning')
        
        self.root.after(0, self.log, "", 'info')
        
        # Test 4: ARP cache check
        self.root.after(0, self.log, "Test 4: ARP Cache Check", 'info')
        self.root.after(0, self.log, "-" * 40, 'info')
        
        try:
            arp = subprocess.run(['arp', '-a', ip], 
                               capture_output=True, 
                               text=True, 
                               timeout=2)
            if arp.returncode == 0 and ip in arp.stdout:
                import re
                mac_match = re.search(r'([0-9A-Fa-f]{2}[:-]){5}([0-9A-Fa-f]{2})', arp.stdout)
                if mac_match:
                    mac = mac_match.group(0)
                    self.root.after(0, self.log, f"   ✅ MAC Address: {mac}", 'success')
                    self.root.after(0, self.log, f"   Device is in ARP cache (recently communicated)", 'success')
                else:
                    self.root.after(0, self.log, f"   ❌ No MAC address found", 'warning')
            else:
                self.root.after(0, self.log, f"   ❌ Not in ARP cache", 'warning')
                self.root.after(0, self.log, f"   Device hasn't communicated recently", 'warning')
        except:
            self.root.after(0, self.log, f"   ❌ Could not check ARP cache", 'warning')
        
        self.root.after(0, self.log, "", 'info')
        self.root.after(0, self.log, "=" * 60, 'info')
        self.root.after(0, self.log, "🏁 DIAGNOSTIC TEST COMPLETE", 'info')
        self.root.after(0, self.log, "=" * 60, 'info')
        self.root.after(0, self.log, "", 'info')
        
        # Summary
        if result.returncode == 0:
            self.root.after(0, self.log, "✅ RESULT: Device is reachable and responding!", 'success')
            self.root.after(0, self.log, "   It should appear in network discovery scans.", 'success')
        else:
            self.root.after(0, self.log, "❌ RESULT: Device is NOT responding to ping!", 'error')
            self.root.after(0, self.log, "", 'info')
            self.root.after(0, self.log, "💡 Possible solutions:", 'info')
            self.root.after(0, self.log, "   1. Check if device is powered on", 'info')
            self.root.after(0, self.log, "   2. Disable firewall on the device temporarily", 'info')
            self.root.after(0, self.log, "   3. Enable ICMP (ping) in device firewall", 'info')
            self.root.after(0, self.log, "   4. Check if device is on same network", 'info')
            self.root.after(0, self.log, "   5. For VMware: Verify Bridged mode is active", 'info')
    
    def set_ports(self, ports):
        """Set ports in the entry field (helper for quick select buttons)"""
        self.ports_entry.delete(0, tk.END)
        if ports:
            self.ports_entry.insert(0, ports)
            # Show message in console
            port_display = ports[:50] + '...' if len(ports) > 50 else ports
            self.log(f"📌 Quick select: {port_display}", 'info')
        else:
            self.log(f"📌 Ports cleared (will use top 1000)", 'info')
    
    def discover_network(self):
        """Discover devices on local network"""
        if self.scanning:
            messagebox.showwarning("Scan in Progress", 
                                  "A scan is already running!")
            return
        
        # Ask user to confirm
        result = messagebox.askyesno(
            "Network Discovery",
            "This will scan your local network to find devices.\n\n"
            "⚡ FAST SCAN:\n"
            "• Pings all IPs on your network\n"
            "• Shows devices that respond\n"
            "• Configurable timeout\n\n"
            "⏱️ Speed: Depends on timeout setting\n\n"
            "💡 TIP: Use 'Quick Discover' for faster results!\n\n"
            "Continue?"
        )
        
        if not result:
            return
        
        # Update UI
        self.scanning = True
        self.stop_requested = False
        self.scan_button.config(state=tk.DISABLED)
        self.discover_button.config(state=tk.DISABLED)
        self.quick_discover_button.config(state=tk.DISABLED)
        self.stop_button.config(state=tk.NORMAL)
        self.progress_bar.start(10)
        self.status_label.config(text="Discovering network...")
        
        # Clear previous results
        self.clear_results()
        
        self.log("=" * 60, 'info')
        self.log("🌐 NETWORK DISCOVERY", 'info')
        self.log("=" * 60, 'info')
        self.log("", 'info')
        self.log("ℹ️  Scanning network to find active devices", 'info')
        self.log("", 'info')
        self.log("ℹ️  This scan finds ONLY devices that are CURRENTLY connected", 'info')
        self.log("   (Not saved/historical devices from router memory)", 'info')
        self.log("", 'info')
        
        # Run discovery in thread
        discovery_thread = threading.Thread(target=self.run_network_discovery, daemon=True)
        discovery_thread.start()
    
    def quick_discover_network(self):
        """Quick discover using ARP cache - reads from router's known devices"""
        if self.scanning:
            messagebox.showwarning("Scan in Progress", 
                                  "A scan is already running!")
            return
        
        # Ask user to confirm
        result = messagebox.askyesno(
            "Quick Discover - ARP Cache",
            "This will read devices from your router's ARP cache and verify connectivity.\n\n"
            "⚡ FAST RESULTS (5-10 seconds)\n\n"
            "Shows:\n"
            "• Only CURRENTLY CONNECTED devices\n"
            "• Verified active status\n"
            "• Faster than full network scan\n\n"
            "This is faster than full scan but still accurate!\n\n"
            "Continue?"
        )
        
        if not result:
            return
        
        # Update UI
        self.scanning = True
        self.stop_requested = False
        self.scan_button.config(state=tk.DISABLED)
        self.discover_button.config(state=tk.DISABLED)
        self.quick_discover_button.config(state=tk.DISABLED)
        self.stop_button.config(state=tk.NORMAL)
        self.progress_bar.start(10)
        self.status_label.config(text="Quick discovering...")
        
        # Clear previous results
        self.clear_results()
        
        self.log("=" * 60, 'info')
        self.log("⚡ QUICK DISCOVER - ARP CACHE", 'info')
        self.log("=" * 60, 'info')
        self.log("", 'info')
        self.log("ℹ️  Reading devices from router's ARP cache (instant!)", 'info')
        self.log("", 'info')
        
        # Run quick discovery in thread
        discovery_thread = threading.Thread(target=self.run_quick_discovery, daemon=True)
        discovery_thread.start()
    
    def run_quick_discovery(self):
        """Quick discovery using ARP cache - Shows only CONNECTED devices"""
        try:
            import socket
            import subprocess
            import re
            import concurrent.futures
            
            # Check if stop was requested
            if self.stop_requested:
                self.root.after(0, self.log, "⚠️  Quick discover stopped by user", 'warning')
                self.root.after(0, self.scan_complete)
                return
            
            self.root.after(0, self.log, "⚡ Reading ARP cache from router...", 'info')
            self.root.after(0, self.log, "", 'info')
            
            # Get ARP table (works on Windows, Linux, Mac)
            try:
                # Windows command
                result = subprocess.run(['arp', '-a'], 
                                      capture_output=True, 
                                      text=True, 
                                      timeout=5)
                arp_output = result.stdout
            except:
                try:
                    # Linux/Mac command
                    result = subprocess.run(['arp', '-n'], 
                                          capture_output=True, 
                                          text=True, 
                                          timeout=5)
                    arp_output = result.stdout
                except:
                    self.root.after(0, self.scan_error, "Could not read ARP cache")
                    return
            
            # Parse ARP table to find devices
            candidate_devices = {}
            device_info = {}
            
            # Regex to find IP addresses and MAC addresses
            # Windows format: 192.168.1.1          00-50-56-c0-00-08     dynamic
            # Linux format:   192.168.1.1          ether   00:50:56:c0:00:08   C   eth0
            
            self.root.after(0, self.log, "📋 Found devices in ARP cache, verifying connectivity...", 'info')
            self.root.after(0, self.log, "", 'info')
            
            lines = arp_output.split('\n')
            for line in lines:
                # Check if stop was requested
                if self.stop_requested:
                    self.root.after(0, self.log, "⚠️  Quick discover stopped by user", 'warning')
                    self.root.after(0, self.scan_complete)
                    return
                
                # Find IP address
                ip_match = re.search(r'(\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})', line)
                if ip_match:
                    ip = ip_match.group(1)
                    
                    # Skip broadcast and multicast addresses
                    if ip.endswith('.255') or ip.startswith('224.'):
                        continue
                    
                    # Find MAC address
                    mac_match = re.search(r'([0-9A-Fa-f]{2}[:-]){5}([0-9A-Fa-f]{2})', line)
                    mac = mac_match.group(0) if mac_match else None
                    
                    if mac and mac.lower() not in ['ff-ff-ff-ff-ff-ff', 'ff:ff:ff:ff:ff:ff']:
                        candidate_devices[ip] = mac
            
            self.root.after(0, self.log, f"🔍 Found {len(candidate_devices)} devices in cache, checking which are ACTIVE...", 'info')
            self.root.after(0, self.log, "", 'info')
            
            # Now verify which devices are actually connected
            def verify_device(ip):
                """Quick check if device is connected"""
                if self.stop_requested:
                    return None
                
                try:
                    # Quick ping test
                    import platform
                    param = '-n' if platform.system().lower() == 'windows' else '-c'
                    timeout_param = '-w' if platform.system().lower() == 'windows' else '-W'
                    
                    command = ['ping', param, '1', timeout_param, '200' if platform.system().lower() == 'windows' else '1', ip]
                    result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=0.5)
                    
                    if result.returncode == 0:
                        return ip
                except:
                    pass
                
                return None
            
            # Verify devices in parallel
            connected_devices = {}
            with concurrent.futures.ThreadPoolExecutor(max_workers=100) as executor:
                futures = {executor.submit(verify_device, ip): ip for ip in candidate_devices.keys()}
                
                for future in concurrent.futures.as_completed(futures):
                    if self.stop_requested:
                        break
                    
                    result = future.result()
                    if result:
                        connected_devices[result] = candidate_devices[result]
            
            # Now identify the connected devices
            for ip, mac in connected_devices.items():
                if self.stop_requested:
                    break
                
                # Try to identify device by MAC vendor
                hostname = "Unknown"
                device_type = "Network Device"
                
                mac_prefix = mac[:8].upper().replace('-', ':')
                
                # Identify by MAC vendor
                if mac_prefix.startswith(('00:50:56', '00:0C:29', '00:05:69')):
                    device_type = "VMware VM"
                    hostname = f"VMware-{ip.split('.')[-1]}"
                elif mac_prefix.startswith(('08:00:27', '0A:00:27')):
                    device_type = "VirtualBox VM"
                    hostname = f"VirtualBox-{ip.split('.')[-1]}"
                elif mac_prefix.startswith(('00:15:5D', '00:1D:D8')):
                    device_type = "Hyper-V VM"
                    hostname = f"HyperV-{ip.split('.')[-1]}"
                elif mac_prefix.startswith(('DC:A6:32', 'B8:27:EB', 'E4:5F:01')):
                    device_type = "Raspberry Pi"
                    hostname = f"RaspberryPi-{ip.split('.')[-1]}"
                elif mac_prefix.startswith(('00:1B:63', '00:24:E4', 'AC:DE:48', '3C:22:FB')):
                    device_type = "Apple Device"
                    hostname = f"Apple-{ip.split('.')[-1]}"
                elif mac_prefix.startswith(('00:50:F2', '00:E0:4C', '00:1D:7E')):
                    device_type = "Router/AP"
                    hostname = f"Router-{ip.split('.')[-1]}"
                elif mac_prefix.startswith(('00:E0:4C', '00:1B:63')):
                    device_type = "Printer"
                    hostname = f"Printer-{ip.split('.')[-1]}"
                
                # Try DNS lookup for hostname
                try:
                    socket.setdefaulttimeout(0.3)
                    resolved = socket.gethostbyaddr(ip)[0]
                    if resolved and resolved != ip:
                        hostname = resolved
                        # Update device type based on hostname
                        hostname_lower = hostname.lower()
                        if any(x in hostname_lower for x in ['phone', 'android', 'iphone']):
                            device_type = "Mobile Phone"
                        elif any(x in hostname_lower for x in ['laptop', 'notebook']):
                            device_type = "Laptop"
                        elif any(x in hostname_lower for x in ['desktop', 'pc']):
                            device_type = "Desktop PC"
                        elif any(x in hostname_lower for x in ['router', 'gateway']):
                            device_type = "Router/Gateway"
                        elif any(x in hostname_lower for x in ['printer']):
                            device_type = "Printer"
                        elif any(x in hostname_lower for x in ['tv', 'smart']):
                            device_type = "Smart TV"
                    socket.setdefaulttimeout(None)
                except:
                    pass
                
                device_info[ip] = {
                    'hostname': hostname,
                    'device_type': device_type,
                    'mac': mac
                }
                
                self.root.after(0, self.log, 
                              f"✅ ACTIVE: {ip} ({hostname}) - {device_type} [MAC: {mac}]", 
                              'success')
            
            self.root.after(0, self.log, "", 'info')
            self.root.after(0, self.log, "=" * 60, 'success')
            self.root.after(0, self.log, f"⚡ Quick Discovery Complete!", 'success')
            self.root.after(0, self.log, f"📊 Found {len(connected_devices)} ACTIVE device(s) (verified connected)", 'success')
            self.root.after(0, self.log, f"✅ Only showing devices that are CONNECTED RIGHT NOW", 'success')
            self.root.after(0, self.log, "=" * 60, 'success')
            
            # Create results
            results = []
            for ip in connected_devices.keys():
                from backend.scanner import ScanResult
                
                info = device_info.get(ip, {})
                hostname = info.get('hostname', f"Device-{ip.split('.')[-1]}")
                device_type = info.get('device_type', 'Network Device')
                mac = info.get('mac', 'Unknown')
                
                result = ScanResult(
                    ip=ip,
                    hostname=f"{hostname} [{device_type}]",
                    status='active-verified',
                    ports=[],
                    os_info={'device_type': device_type, 'mac': mac},
                    latency=0.0,
                    scan_time=0.0
                )
                results.append(result)
            
            # Sort by IP
            results.sort(key=lambda x: [int(p) for p in x.ip.split('.')])
            
            # Display results
            self.root.after(0, self.display_quick_discovery, results)
            
        except Exception as e:
            import traceback
            error_details = traceback.format_exc()
            self.root.after(0, self.scan_error, f"Quick discovery failed:\n{str(e)}\n\n{error_details}")
    
    def display_quick_discovery(self, results):
        """Display quick discovery results"""
        self.log("", 'info')
        self.log("📋 ACTIVE DEVICES (Verified Connected):", 'info')
        self.log("", 'info')
        
        if not results:
            self.log("⚠️  No active devices found.", 'warning')
            self.log("", 'info')
            self.log("💡 Try:", 'info')
            self.log("   • Use 'Discover Active Devices' for full scan", 'info')
            self.log("   • Check if devices are powered on", 'info')
            self.scan_complete()
            return
        
        # Clear tree
        for item in self.results_tree.get_children():
            self.results_tree.delete(item)
        
        # Add results to tree
        for idx, host_result in enumerate(results, 1):
            host_text = f"🖥️  {host_result.ip}"
            if host_result.hostname:
                host_text += f" - {host_result.hostname}"
            
            mac = host_result.os_info.get('mac', 'Unknown')
            self.results_tree.insert('', tk.END, text=host_text,
                                   values=('', '', '🟢 ACTIVE NOW', f'MAC: {mac}', ''))
            
            hostname_display = host_result.hostname if host_result.hostname else "Unknown"
            self.log(f"  {idx}. {host_result.ip:<15} - {hostname_display} [ACTIVE]", 'success')
        
        self.log("", 'info')
        self.log("⚡ Quick discover complete - showing only CONNECTED devices!", 'success')
        self.log("✅ All devices shown are ACTIVE RIGHT NOW (verified)", 'success')
        self.log("💡 Tip: Right-click any device for quick scan options!", 'info')
        
        # Switch to results tab
        self.notebook.select(1)
        
        # Update UI
        self.scan_complete()
    
    def run_network_discovery(self):
        """Run network discovery in background"""
        try:
            import socket
            import ipaddress
            
            # Check if stop was requested
            if self.stop_requested:
                self.root.after(0, self.log, "⚠️  Network discovery stopped by user", 'warning')
                self.root.after(0, self.scan_complete)
                return
            
            self.root.after(0, self.log, "🔍 Detecting your local network...", 'info')
            
            # Get local IP
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            try:
                s.connect(("8.8.8.8", 80))
                local_ip = s.getsockname()[0]
            finally:
                s.close()
            
            self.root.after(0, self.log, f"📍 Your IP: {local_ip}", 'success')
            
            # Calculate subnet
            # Assume /24 subnet (most common for home networks)
            ip_parts = local_ip.split('.')
            subnet = f"{ip_parts[0]}.{ip_parts[1]}.{ip_parts[2]}.0/24"
            
            self.root.after(0, self.log, f"🌐 Scanning subnet: {subnet}", 'info')
            
            # Get timeout setting
            timeout_ms = int(self.ping_timeout_var.get())
            timeout_display = f"{timeout_ms}ms"
            
            self.root.after(0, self.log, f"⏱️  Ping timeout: {timeout_display}", 'info')
            self.root.after(0, self.log, f"⏳ Scanning 254 IP addresses...", 'warning')
            self.root.after(0, self.log, "", 'info')
            
            # Scan the subnet
            network = ipaddress.ip_network(subnet, strict=False)
            alive_hosts = []
            device_info = {}  # Store device information
            
            import concurrent.futures
            
            def check_host(ip_str):
                """Quick check if host is alive"""
                # Check if stop was requested
                if self.stop_requested:
                    return None
                
                try:
                    import platform
                    import subprocess
                    
                    # Get timeout from GUI setting
                    timeout_ms = int(self.ping_timeout_var.get())
                    timeout_seconds = timeout_ms / 1000.0
                    
                    # Simple ping test
                    param = '-n' if platform.system().lower() == 'windows' else '-c'
                    timeout_param = '-w' if platform.system().lower() == 'windows' else '-W'
                    
                    # Windows: -w is in milliseconds, Linux/Mac: -W is in seconds
                    timeout_value = str(timeout_ms) if platform.system().lower() == 'windows' else str(int(timeout_seconds))
                    command = ['ping', param, '1', timeout_param, timeout_value, ip_str]
                    result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout_seconds + 1)
                    
                    if result.returncode == 0:
                        return ip_str
                except:
                    pass
                
                return None
            
            # Scan in parallel with many workers for speed
            with concurrent.futures.ThreadPoolExecutor(max_workers=100) as executor:
                futures = []
                for ip in network.hosts():
                    ip_str = str(ip)
                    futures.append(executor.submit(check_host, ip_str))
                
                # Collect results
                for i, future in enumerate(concurrent.futures.as_completed(futures)):
                    # Check if stop was requested
                    if self.stop_requested:
                        self.root.after(0, self.log, "", 'info')
                        self.root.after(0, self.log, "⚠️  Network discovery stopped by user", 'warning')
                        self.root.after(0, self.scan_complete)
                        return
                    
                    result = future.result()
                    if result:
                        alive_hosts.append(result)
                        
                        # Try to get hostname with multiple methods
                        hostname = "Unknown"
                        device_type = "Unknown Device"
                        
                        try:
                            # Method 1: Quick reverse DNS lookup with short timeout
                            socket.setdefaulttimeout(0.5)  # Set short timeout
                            hostname = socket.gethostbyaddr(result)[0]
                            socket.setdefaulttimeout(None)  # Reset timeout
                            
                            # Try to identify device type from hostname
                            hostname_lower = hostname.lower()
                            if any(x in hostname_lower for x in ['phone', 'android', 'iphone', 'mobile']):
                                device_type = "Mobile Phone"
                            elif any(x in hostname_lower for x in ['laptop', 'notebook']):
                                device_type = "Laptop"
                            elif any(x in hostname_lower for x in ['desktop', 'pc', 'workstation']):
                                device_type = "Desktop PC"
                            elif any(x in hostname_lower for x in ['router', 'gateway', 'modem']):
                                device_type = "Router/Gateway"
                            elif any(x in hostname_lower for x in ['printer', 'print']):
                                device_type = "Printer"
                            elif any(x in hostname_lower for x in ['tv', 'television', 'smart']):
                                device_type = "Smart TV"
                            elif any(x in hostname_lower for x in ['nas', 'storage']):
                                device_type = "NAS/Storage"
                            elif any(x in hostname_lower for x in ['camera', 'cam']):
                                device_type = "Camera"
                            elif any(x in hostname_lower for x in ['iot', 'alexa', 'google']):
                                device_type = "IoT Device"
                            else:
                                device_type = "Network Device"
                        except:
                            # Method 2: Quick MAC vendor check (faster than NetBIOS)
                            try:
                                import subprocess
                                arp = subprocess.run(['arp', '-a', result], 
                                                   capture_output=True, 
                                                   text=True, 
                                                   timeout=0.5)  # Reduced timeout
                                if arp.returncode == 0:
                                    # Extract MAC address
                                    import re
                                    mac_match = re.search(r'([0-9A-Fa-f]{2}[:-]){5}([0-9A-Fa-f]{2})', arp.stdout)
                                    if mac_match:
                                        mac = mac_match.group(0)
                                        mac_prefix = mac[:8].upper().replace('-', ':')
                                        
                                        # Common vendor prefixes
                                        if mac_prefix.startswith(('00:50:56', '00:0C:29', '00:05:69')):
                                            device_type = "VMware VM"
                                            hostname = f"VMware-{result.split('.')[-1]}"
                                        elif mac_prefix.startswith(('08:00:27', '0A:00:27')):
                                            device_type = "VirtualBox VM"
                                            hostname = f"VirtualBox-{result.split('.')[-1]}"
                                        elif mac_prefix.startswith(('00:15:5D', '00:1D:D8')):
                                            device_type = "Hyper-V VM"
                                            hostname = f"HyperV-{result.split('.')[-1]}"
                                        elif mac_prefix.startswith(('DC:A6:32', 'B8:27:EB', 'E4:5F:01')):
                                            device_type = "Raspberry Pi"
                                            hostname = f"RaspberryPi-{result.split('.')[-1]}"
                                        elif mac_prefix.startswith(('00:1B:63', '00:24:E4', 'AC:DE:48')):
                                            device_type = "Apple Device"
                                            hostname = f"Apple-{result.split('.')[-1]}"
                                        elif mac_prefix.startswith(('00:50:F2', '00:E0:4C')):
                                            device_type = "Router/AP"
                                            hostname = f"Router-{result.split('.')[-1]}"
                            except:
                                pass
                            
                            # Fallback: Use IP-based name
                            if hostname == "Unknown":
                                hostname = f"Device-{result.split('.')[-1]}"
                        
                        self.root.after(0, self.log, 
                                      f"✅ Found: {result} ({hostname}) - {device_type}", 
                                      'success')
                        
                        # Store device info
                        device_info[result] = {
                            'hostname': hostname,
                            'device_type': device_type
                        }
                    
                    # Update progress every 25 hosts for better feedback
                    if (i + 1) % 25 == 0:
                        self.root.after(0, self.log, 
                                      f"   ⏳ Scanned {i + 1}/254 addresses...", 
                                      'info')
            
            self.root.after(0, self.log, "", 'info')
            self.root.after(0, self.log, "=" * 60, 'success')
            self.root.after(0, self.log, f"🎉 Network Discovery Complete!", 'success')
            self.root.after(0, self.log, f"📊 Found {len(alive_hosts)} device(s)", 'success')
            self.root.after(0, self.log, "=" * 60, 'success')
            
            # Create results
            results = []
            for ip in alive_hosts:
                from backend.scanner import ScanResult
                
                # Get stored device info
                info = device_info.get(ip, {})
                hostname = info.get('hostname', '')
                device_type = info.get('device_type', 'Unknown Device')
                
                # If still unknown, try one more time
                if not hostname or hostname == "Unknown":
                    try:
                        hostname = socket.gethostbyaddr(ip)[0]
                    except:
                        hostname = f"Device-{ip.split('.')[-1]}"
                
                result = ScanResult(
                    ip=ip,
                    hostname=f"{hostname} [{device_type}]",  # Include device type in hostname
                    status='up',
                    ports=[],
                    os_info={'device_type': device_type},  # Store device type in os_info
                    latency=0.0,
                    scan_time=0.0
                )
                results.append(result)
            
            # Display results
            self.root.after(0, self.display_network_discovery, results)
            
        except Exception as e:
            import traceback
            error_details = traceback.format_exc()
            self.root.after(0, self.scan_error, f"Network discovery failed:\n{str(e)}\n\n{error_details}")
    
    def display_network_discovery(self, results):
        """Display network discovery results"""
        self.log("", 'info')
        self.log("📋 ACTIVE DEVICES FOUND (Currently Connected):", 'info')
        self.log("", 'info')
        
        if not results:
            self.log("⚠️  No active devices found on your network right now.", 'warning')
            self.log("", 'info')
            self.log("💡 Possible reasons:", 'info')
            self.log("   • Devices are turned off or sleeping", 'info')
            self.log("   • Devices are on a different subnet", 'info')
            self.log("   • Firewall is blocking discovery", 'info')
            self.log("   • VMs in NAT mode (use Bridged mode instead)", 'info')
            self.scan_complete()
            return
        
        # Clear tree
        for item in self.results_tree.get_children():
            self.results_tree.delete(item)
        
        # Add results to tree
        for idx, host_result in enumerate(results, 1):
            host_text = f"🖥️  {host_result.ip}"
            if host_result.hostname:
                host_text += f" ({host_result.hostname})"
            
            self.results_tree.insert('', tk.END, text=host_text,
                                   values=('', '', '🟢 ACTIVE NOW', 'Currently Connected', ''))
            
            hostname_display = host_result.hostname if host_result.hostname else "Unknown"
            self.log(f"  {idx}. {host_result.ip:<15} - {hostname_display} [ACTIVE]", 'success')
        
        self.log("", 'info')
        self.log("✅ All devices shown are CURRENTLY ACTIVE (not historical)", 'success')
        self.log("💡 Tip: Right-click any device for quick scan options!", 'info')
        
        # Switch to results tab
        self.notebook.select(1)
        
        # Update UI
        self.scan_complete()
    
    def start_scan(self):
        """Start network scan"""
        if self.scanning:
            messagebox.showwarning("Scan in Progress", 
                                  "A scan is already running!")
            return
        
        target = self.target_entry.get().strip()
        if not target:
            messagebox.showerror("Error", "Please enter a target!")
            return
        
        # Remove http:// or https:// if user added it
        if target.startswith('http://'):
            target = target.replace('http://', '')
            self.target_entry.delete(0, tk.END)
            self.target_entry.insert(0, target)
        elif target.startswith('https://'):
            target = target.replace('https://', '')
            self.target_entry.delete(0, tk.END)
            self.target_entry.insert(0, target)
        
        # Update UI
        self.scanning = True
        self.stop_requested = False
        self.scan_button.config(state=tk.DISABLED)
        self.discover_button.config(state=tk.DISABLED)
        self.quick_discover_button.config(state=tk.DISABLED)
        self.stop_button.config(state=tk.NORMAL)
        self.progress_bar.start(10)
        self.status_label.config(text="Scanning in progress...")
        
        # Start timer
        import time
        self.scan_start_time = time.time()
        self.timer_running = True
        self.update_timer()
        
        # Clear previous results
        self.clear_results()
        
        self.log("=" * 60, 'info')
        self.log(f"🔍 Starting scan of {target}", 'info')
        self.log("=" * 60, 'info')
        
        # Run scan in thread
        scan_thread = threading.Thread(target=self.run_scan, daemon=True)
        scan_thread.start()
        
    def run_scan(self):
        """Run scan in background thread"""
        try:
            # Check if stop was requested
            if self.stop_requested:
                self.root.after(0, self.log, "⚠️  Scan stopped by user", 'warning')
                self.root.after(0, self.scan_complete)
                return
            
            # Parse target
            target = self.target_entry.get().strip()
            
            self.root.after(0, self.log, "🔍 Initializing scan...", 'info')
            
            try:
                targets = parse_targets([target])
                self.root.after(0, self.log, f"📡 Target: {target}", 'info')
                self.root.after(0, self.log, f"📊 Resolved to {len(targets)} IP(s): {targets}", 'info')
            except Exception as e:
                self.root.after(0, self.scan_error, f"Invalid target: {e}")
                return
            
            # Build config
            config = ScanConfig()
            config.scan_type = self.scan_type_var.get()
            config.ports = self.ports_entry.get().strip()
            config.version_detect = self.version_detect_var.get()
            config.os_detect = self.os_detect_var.get()
            config.run_scripts = self.scripts_var.get()
            config.timing = TimingTemplate.from_level(int(self.timing_var.get()))
            config.verbose = 2  # Increase verbosity
            config.skip_ping = True  # Skip host discovery for GUI - assume host is up
            
            self.root.after(0, self.log, f"⚙️  Scan Type: {config.scan_type.upper()}", 'info')
            self.root.after(0, self.log, f"🔌 Ports: {config.ports}", 'info')
            self.root.after(0, self.log, f"⏱️  Timing: T{self.timing_var.get()}", 'info')
            self.root.after(0, self.log, f"🚫 Skip Ping: {config.skip_ping}", 'info')
            self.root.after(0, self.log, f"🔍 Service Detection: {'Enabled' if config.version_detect else 'Disabled'}", 'info')
            self.root.after(0, self.log, f"💻 OS Detection: {'Enabled' if config.os_detect else 'Disabled'}", 'info')
            self.root.after(0, self.log, f"📜 Scripts: {'Enabled' if config.run_scripts else 'Disabled'}", 'info')
            self.root.after(0, self.log, "", 'info')
            self.root.after(0, self.log, "⏳ Scanning in progress... Please wait...", 'warning')
            self.root.after(0, self.log, "", 'info')
            
            # Parse ports to show what we're scanning
            try:
                from backend.utils import parse_ports
                port_list = parse_ports(config.ports)
                self.root.after(0, self.log, f"🔢 Scanning {len(port_list)} ports: {port_list[:10]}{'...' if len(port_list) > 10 else ''}", 'info')
            except Exception as e:
                self.root.after(0, self.log, f"⚠️  Port parsing: {e}", 'warning')
            
            # Create scanner
            scanner = NetworkScanner(config)
            
            # Run scan
            self.root.after(0, self.log, "🚀 Starting network scan...", 'info')
            self.root.after(0, self.log, f"🎯 Scanning {len(targets)} target(s)...", 'info')
            self.root.after(0, self.log, "", 'info')
            
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            
            try:
                results = loop.run_until_complete(scanner.scan(targets))
                self.root.after(0, self.log, "", 'info')
                self.root.after(0, self.log, f"📦 Received {len(results)} result(s) from scanner", 'info')
                
                # Debug: Show what we got
                if results:
                    for r in results:
                        self.root.after(0, self.log, f"🔍 Debug: Host {r.ip} - Status: {r.status} - Ports: {len(r.ports)}", 'info')
                        if r.ports:
                            for p in r.ports[:5]:  # Show first 5 ports
                                self.root.after(0, self.log, f"   → Port {p.get('port')}: {p.get('state')} ({p.get('service', 'unknown')})", 'info')
                else:
                    self.root.after(0, self.log, "⚠️  Results list is empty!", 'warning')
                    
            finally:
                loop.close()
            
            self.root.after(0, self.log, "", 'info')
            self.root.after(0, self.log, "✅ Scan engine completed!", 'success')
            
            # Display results
            self.root.after(0, self.display_results, results)
            
        except Exception as e:
            import traceback
            error_details = traceback.format_exc()
            self.root.after(0, self.scan_error, f"{str(e)}\n\nDetails:\n{error_details}")
            
    def display_results(self, results):
        """Display scan results"""
        self.log("", 'info')
        self.log("=" * 70, 'success')
        self.log("🎉 SCAN COMPLETED SUCCESSFULLY!", 'success')
        self.log("=" * 70, 'success')
        self.log("", 'info')
        
        # Filter out hosts with no activity (no ports, status not up)
        active_results = []
        for r in results:
            # Include if: has open ports OR status is explicitly 'up' OR has hostname
            if (r.ports and len(r.ports) > 0) or r.status == 'up' or r.hostname:
                active_results.append(r)
        
        if not active_results or len(active_results) == 0:
            self.log("⚠️  No active hosts found.", 'warning')
            self.log("", 'info')
            self.log("Possible reasons:", 'warning')
            self.log("  • Host is down or unreachable", 'warning')
            self.log("  • Firewall is blocking the scan", 'warning')
            self.log("  • All scanned ports are closed", 'warning')
            self.log("  • Network connectivity issues", 'warning')
            self.log("", 'info')
            self.log("💡 Try:", 'info')
            self.log("  • Using TCP Connect scan (no admin needed)", 'info')
            self.log("  • Scanning common ports: 22,80,443", 'info')
            self.log("  • Checking your internet connection", 'info')
            self.log("  • Running Test Scan (Scan menu → Test Scan)", 'info')
            self.scan_complete()
            return
        
        # Clear tree
        for item in self.results_tree.get_children():
            self.results_tree.delete(item)
        
        total_open_ports = 0
        
        # Professional display of results
        for idx, host_result in enumerate(active_results, 1):
            # Only show hosts with meaningful data
            has_ports = host_result.ports and len(host_result.ports) > 0
            
            self.log(f"╔{'═' * 68}╗", 'info')
            self.log(f"║ HOST #{idx}: {host_result.ip:<55} ║", 'success')
            
            if host_result.hostname:
                self.log(f"║ Name: {host_result.hostname:<58} ║", 'info')
            
            self.log(f"╚{'═' * 68}╝", 'info')
            
            # Add host node to tree
            host_text = f"🖥️  {host_result.ip}"
            if host_result.hostname:
                host_text += f" - {host_result.hostname}"
            
            host_node = self.results_tree.insert('', tk.END, text=host_text,
                                                 values=('', '', '', '', ''),
                                                 tags=('host',))
            
            # Status
            status_icon = "✅" if host_result.status == 'up' else "❓"
            self.log(f"  {status_icon} Status: {host_result.status.upper()}", 'success' if host_result.status == 'up' else 'info')
            
            # Scan time
            if host_result.scan_time > 0:
                self.log(f"  ⏱️  Scan Duration: {host_result.scan_time:.2f}s", 'info')
            
            # OS info
            if host_result.os_info and host_result.os_info.get('os', 'unknown') != 'unknown':
                os_name = host_result.os_info.get('os', 'Unknown')
                confidence = host_result.os_info.get('confidence', 0)
                self.log(f"  💻 Operating System: {os_name} ({confidence}% confidence)", 'info')
            
            # Ports - Only show if there are open ports
            if has_ports:
                open_ports = [p for p in host_result.ports if p.get('state') == 'open']
                total_open_ports += len(open_ports)
                
                if len(open_ports) > 0:
                    self.log(f"  🔓 Open Ports: {len(open_ports)}", 'success')
                    self.log("", 'info')
                    self.log("  ┌─────────┬──────────┬───────────────────┬─────────────────────┐", 'info')
                    self.log("  │  PORT   │  STATE   │     SERVICE       │       VERSION       │", 'info')
                    self.log("  ├─────────┼──────────┼───────────────────┼─────────────────────┤", 'info')
                    
                    for port in open_ports:
                        port_num = port.get('port', '?')
                        protocol = port.get('protocol', 'tcp')
                        state = port.get('state', 'unknown')
                        service = port.get('service', 'unknown')
                        version = port.get('version', '')
                        
                        # Add to tree
                        self.results_tree.insert(host_node, tk.END, 
                                               text='',
                                               values=('', f"{port_num}/{protocol}", 
                                                      '🟢 ' + state.upper(), 
                                                      service,
                                                      version[:30] if version else '-'),
                                               tags=('open',))
                        
                        # Format for console - professional table
                        port_str = f"{port_num}/{protocol}".center(7)
                        state_str = state.upper().center(8)
                        service_str = service[:17].ljust(17)
                        version_str = (version[:19] if version else '-').ljust(19)
                        
                        self.log(f"  │ {port_str} │ {state_str} │ {service_str} │ {version_str} │", 'success')
                    
                    self.log("  └─────────┴──────────┴───────────────────┴─────────────────────┘", 'info')
                    self.log("", 'info')
            else:
                self.log(f"  ℹ️  No open ports found in scanned range", 'warning')
                self.log("", 'info')
            
            # Script results - only if present
            if host_result.script_results and len(host_result.script_results) > 0:
                self.log(f"  📜 Security Scan Results:", 'info')
                for script_name, script_output in host_result.script_results.items():
                    self.log(f"     • {script_name}: {script_output}", 'info')
                self.log("", 'info')
            
            # Expand host node
            self.results_tree.item(host_node, open=True)
        
        # Professional Summary
        self.log("╔" + "═" * 68 + "╗", 'success')
        self.log("║" + " SCAN SUMMARY ".center(68) + "║", 'success')
        self.log("╠" + "═" * 68 + "╣", 'success')
        self.log(f"║  Active Hosts Found:        {str(len(active_results)).ljust(38)} ║", 'info')
        self.log(f"║  Total Open Ports:          {str(total_open_ports).ljust(38)} ║", 'success' if total_open_ports > 0 else 'warning')
        self.log(f"║  Scan Type:                 {self.scan_type_var.get().upper().ljust(38)} ║", 'info')
        self.log(f"║  Port Range:                {self.ports_entry.get().ljust(38)} ║", 'info')
        self.log("╚" + "═" * 68 + "╝", 'success')
        self.log("", 'info')
        
        if total_open_ports > 0:
            self.log("✅ Scan completed successfully with results!", 'success')
        else:
            self.log("⚠️  Scan completed but no open ports were found.", 'warning')
            self.log("💡 This is normal if the host has a firewall or all ports are closed.", 'info')
        
        # Switch to results tab
        self.notebook.select(1)
        
        # Update UI
        self.scan_complete()
        
    def scan_error(self, error_msg):
        """Handle scan error"""
        self.log(f"\n❌ Error: {error_msg}", 'error')
        messagebox.showerror("Scan Error", f"Scan failed:\n{error_msg}")
        self.scan_complete()
        
    def scan_complete(self):
        """Clean up after scan"""
        import time
        
        # Stop timer and show final time
        self.timer_running = False
        if self.scan_start_time:
            elapsed = time.time() - self.scan_start_time
            minutes = int(elapsed // 60)
            seconds = int(elapsed % 60)
            
            if minutes > 0:
                final_time = f"✅ Completed in {minutes}m {seconds}s"
            else:
                final_time = f"✅ Completed in {seconds}s"
            
            self.time_label.config(text=final_time, fg='#27ae60')
            self.log("", 'info')
            self.log(f"⏱️  Total scan time: {minutes}m {seconds}s", 'success')
        
        self.scanning = False
        self.scan_button.config(state=tk.NORMAL)
        self.discover_button.config(state=tk.NORMAL)
        self.quick_discover_button.config(state=tk.NORMAL)
        self.test_button.config(state=tk.NORMAL)
        self.stop_button.config(state=tk.DISABLED)
        self.progress_bar.stop()
        self.status_label.config(text="Ready")
    
    def update_timer(self):
        """Update elapsed time display"""
        if self.timer_running and self.scan_start_time:
            import time
            elapsed = time.time() - self.scan_start_time
            
            # Format time
            minutes = int(elapsed // 60)
            seconds = int(elapsed % 60)
            
            if minutes > 0:
                time_str = f"⏱️ {minutes}m {seconds}s"
            else:
                time_str = f"⏱️ {seconds}s"
            
            self.time_label.config(text=time_str, fg='#3498db')
            
            # Update every second
            if self.timer_running:
                self.root.after(1000, self.update_timer)
        
    def stop_scan(self):
        """Stop current scan"""
        if self.scanning:
            self.log("\n⚠️  Stop requested - stopping scan...", 'warning')
            self.stop_requested = True
            self.scanning = False
            self.scan_complete()
            
    def clear_results(self):
        """Clear all results"""
        self.console_text.delete(1.0, tk.END)
        for item in self.results_tree.get_children():
            self.results_tree.delete(item)
            
    def save_results(self):
        """Save results to file"""
        filename = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), 
                      ("JSON files", "*.json"),
                      ("All files", "*.*")]
        )
        if filename:
            with open(filename, 'w') as f:
                f.write(self.console_text.get(1.0, tk.END))
            messagebox.showinfo("Success", f"Results saved to {filename}")
            
    def load_config(self):
        """Load configuration"""
        messagebox.showinfo("Info", "Configuration loading not yet implemented")
        
    def show_help(self):
        """Show help dialog"""
        help_text = """NetScanner - Network Security Scanner

QUICK START:
1. Enter target (IP, domain, or CIDR range)
2. Configure scan options
3. Click 'Start Scan'
4. View results in Console and Results tabs

SCAN TYPES:
• TCP Connect: Standard scan, no admin required ⭐
• TCP SYN: Stealth scan, requires admin privileges
• UDP: Scan UDP ports
• Ping: Host discovery only

COMMON PORTS:
• 22 - SSH (Secure Shell)
• 80 - HTTP (Web Server)
• 443 - HTTPS (Secure Web)
• 3306 - MySQL Database
• 5432 - PostgreSQL Database
• 8080 - HTTP Alternate

PORT EXAMPLES:
• Single: 80
• Multiple: 22,80,443
• Range: 1-1000
• Mixed: 22,80,443,8000-9000

TIPS:
✓ Use scanme.nmap.org for testing (legal!)
✓ TCP Connect works without admin rights
✓ Start with common ports for faster scans
✓ Check Console tab for detailed progress
✓ Results tab shows structured output

TIMING:
• T0-T2: Slow, stealthy
• T3: Normal (recommended) ⭐
• T4-T5: Fast, aggressive

⚠️ WARNING:
Only scan networks you own or have permission to test!
Unauthorized scanning is illegal in most jurisdictions.

SAFE TEST TARGETS:
✓ scanme.nmap.org - Official test server
✓ localhost / 127.0.0.1 - Your computer
✓ Your home network (with permission)

For more help, see GUI_GUIDE.md
"""
        
        # Create custom dialog
        help_window = tk.Toplevel(self.root)
        help_window.title("NetScanner Help")
        help_window.geometry("600x700")
        
        # Add scrolled text
        help_text_widget = scrolledtext.ScrolledText(help_window, 
                                                     wrap=tk.WORD,
                                                     font=('Consolas', 9),
                                                     padx=10, pady=10)
        help_text_widget.pack(fill=tk.BOTH, expand=True)
        help_text_widget.insert(1.0, help_text)
        help_text_widget.config(state=tk.DISABLED)
        
        # Close button
        close_btn = tk.Button(help_window, text="Close", 
                             command=help_window.destroy,
                             font=('Arial', 10))
        close_btn.pack(pady=10)
        
    def show_about(self):
        """Show about dialog"""
        about_text = """
NetScanner v1.0.0
Advanced Network Security Scanner

A modern network scanning tool with graphical interface.

⚠️ WARNING: Only scan networks you own or have 
explicit permission to test. Unauthorized scanning 
is illegal in most jurisdictions.

© 2024 NetScanner Team
License: MIT
        """
        messagebox.showinfo("About NetScanner", about_text)
    
    def show_context_menu(self, event):
        """Show context menu on right-click"""
        # Select the item under cursor
        item = self.results_tree.identify_row(event.y)
        if item:
            self.results_tree.selection_set(item)
            # Show menu at cursor position
            try:
                self.context_menu.tk_popup(event.x_root, event.y_root)
            finally:
                self.context_menu.grab_release()
    
    def get_selected_ip(self):
        """Get IP address from selected tree item"""
        selection = self.results_tree.selection()
        if not selection:
            return None
        
        item = selection[0]
        item_text = self.results_tree.item(item, 'text')
        
        # Extract IP from text (format: "🖥️  192.168.1.1" or "🖥️  192.168.1.1 - hostname")
        if '🖥️' in item_text:
            # Remove icon and extra spaces
            text = item_text.replace('🖥️', '').strip()
            # Get IP (first part before space or dash)
            ip = text.split()[0] if text else None
            return ip
        
        return None
    
    def get_selected_hostname(self):
        """Get hostname from selected tree item"""
        selection = self.results_tree.selection()
        if not selection:
            return None
        
        item = selection[0]
        item_text = self.results_tree.item(item, 'text')
        
        # Extract hostname (format: "🖥️  192.168.1.1 - hostname")
        if ' - ' in item_text:
            parts = item_text.split(' - ')
            if len(parts) > 1:
                return parts[1].strip()
        
        return None
    
    def scan_selected_host(self):
        """Scan the selected host"""
        ip = self.get_selected_ip()
        if not ip:
            messagebox.showwarning("No Selection", "Please select a host to scan")
            return
        
        # Set target and switch to console tab
        self.target_entry.delete(0, tk.END)
        self.target_entry.insert(0, ip)
        self.notebook.select(0)  # Switch to console tab
        
        # Show message
        self.log("", 'info')
        self.log(f"🎯 Target set to: {ip}", 'success')
        self.log("Click 'Start Scan' to begin scanning...", 'info')
    
    def quick_scan_selected(self):
        """Quick scan of selected host (common ports)"""
        ip = self.get_selected_ip()
        if not ip:
            messagebox.showwarning("No Selection", "Please select a host to scan")
            return
        
        # Set target and ports
        self.target_entry.delete(0, tk.END)
        self.target_entry.insert(0, ip)
        
        self.ports_entry.delete(0, tk.END)
        self.ports_entry.insert(0, "21,22,23,25,80,443,445,3389,8080")
        
        # Switch to console and start scan
        self.notebook.select(0)
        self.log("", 'info')
        self.log(f"🚀 Quick scanning {ip}...", 'info')
        self.start_scan()
    
    def full_scan_selected(self):
        """Full scan of selected host (all ports)"""
        ip = self.get_selected_ip()
        if not ip:
            messagebox.showwarning("No Selection", "Please select a host to scan")
            return
        
        # Confirm
        result = messagebox.askyesno(
            "Full Scan",
            f"Full scan of {ip} will scan all 65535 ports.\n\n"
            "This may take 15-30 minutes!\n\n"
            "Continue?"
        )
        
        if not result:
            return
        
        # Set target and ports
        self.target_entry.delete(0, tk.END)
        self.target_entry.insert(0, ip)
        
        self.ports_entry.delete(0, tk.END)
        self.ports_entry.insert(0, "1-65535")
        
        # Switch to console and start scan
        self.notebook.select(0)
        self.log("", 'info')
        self.log(f"🚀 Full scanning {ip} (this will take a while)...", 'warning')
        self.start_scan()
    
    def copy_ip(self):
        """Copy IP address to clipboard"""
        ip = self.get_selected_ip()
        if not ip:
            messagebox.showwarning("No Selection", "Please select a host")
            return
        
        self.root.clipboard_clear()
        self.root.clipboard_append(ip)
        self.root.update()
        
        self.log(f"📋 Copied to clipboard: {ip}", 'success')
    
    def copy_hostname(self):
        """Copy hostname to clipboard"""
        hostname = self.get_selected_hostname()
        if not hostname:
            messagebox.showinfo("No Hostname", "Selected host has no hostname")
            return
        
        self.root.clipboard_clear()
        self.root.clipboard_append(hostname)
        self.root.update()
        
        self.log(f"📋 Copied to clipboard: {hostname}", 'success')
    
    def open_in_browser_http(self):
        """Open host in browser (HTTP)"""
        ip = self.get_selected_ip()
        if not ip:
            messagebox.showwarning("No Selection", "Please select a host")
            return
        
        import webbrowser
        url = f"http://{ip}"
        webbrowser.open(url)
        self.log(f"🌐 Opening in browser: {url}", 'info')
    
    def open_in_browser_https(self):
        """Open host in browser (HTTPS)"""
        ip = self.get_selected_ip()
        if not ip:
            messagebox.showwarning("No Selection", "Please select a host")
            return
        
        import webbrowser
        url = f"https://{ip}"
        webbrowser.open(url)
        self.log(f"🔒 Opening in browser: {url}", 'info')
    
    def show_host_details(self):
        """Show detailed information about selected host"""
        ip = self.get_selected_ip()
        hostname = self.get_selected_hostname()
        
        if not ip:
            messagebox.showwarning("No Selection", "Please select a host")
            return
        
        # Create details window
        details_window = tk.Toplevel(self.root)
        details_window.title(f"Host Details - {ip}")
        details_window.geometry("500x400")
        
        # Add details
        details_text = scrolledtext.ScrolledText(details_window, 
                                                 wrap=tk.WORD,
                                                 font=('Consolas', 10),
                                                 padx=10, pady=10)
        details_text.pack(fill=tk.BOTH, expand=True)
        
        details = f"""
╔════════════════════════════════════════════════════════╗
║                    HOST DETAILS                        ║
╚════════════════════════════════════════════════════════╝

IP Address:     {ip}
Hostname:       {hostname if hostname else 'Not available'}

Quick Actions:
• Double-click to scan this host
• Right-click for more options

Scan Options:
• Quick Scan: Common ports (fast)
• Full Scan: All 65535 ports (slow)
• Custom Scan: Choose your ports

Tips:
• Use Quick Scan for fast results
• Use Full Scan for thorough analysis
• Check firewall if no ports found

═══════════════════════════════════════════════════════════
"""
        
        details_text.insert(1.0, details)
        details_text.config(state=tk.DISABLED)
        
        # Close button
        close_btn = tk.Button(details_window, text="Close", 
                             command=details_window.destroy,
                             font=('Arial', 10),
                             bg='#3498db', fg='white',
                             padx=20, pady=5)
        close_btn.pack(pady=10)
    
    def on_tree_double_click(self, event):
        """Handle double-click on tree item"""
        selection = self.results_tree.selection()
        if not selection:
            return
        
        item = selection[0]
        item_text = self.results_tree.item(item, 'text')
        
        # Extract IP from text (format: "🖥️  192.168.1.1 (hostname)")
        if '🖥️' in item_text:
            ip = item_text.split('🖥️')[1].strip().split()[0]
            
            # Ask user if they want to scan this host
            result = messagebox.askyesno(
                "Scan Host",
                f"Do you want to scan {ip}?\n\n"
                "This will scan common ports on this device."
            )
            
            if result:
                # Set target and switch to console tab
                self.target_entry.delete(0, tk.END)
                self.target_entry.insert(0, ip)
                self.notebook.select(0)  # Switch to console tab
                
                # Show message
                self.log("", 'info')
                self.log(f"🎯 Target set to: {ip}", 'success')
                self.log("Click 'Start Scan' to begin port scanning...", 'info')
    
    def show_welcome_message(self):
        """Show welcome message in console"""
        self.log("=" * 70, 'success')
        self.log("🛡️  WELCOME TO NETSCANNER v1.0.0", 'success')
        self.log("=" * 70, 'success')
        self.log("", 'info')
        self.log("✨ Quick Start Guide:", 'info')
        self.log("  1. Target is pre-filled with scanme.nmap.org (legal test server)", 'info')
        self.log("  2. Common ports are already selected", 'info')
        self.log("  3. TCP Connect scan is selected (no admin needed)", 'info')
        self.log("  4. Just click '🔍 Start Scan' to begin!", 'info')
        self.log("", 'info')
        self.log("🌐 NEW: Network Discovery Feature!", 'success')
        self.log("  • Click '🌐 Discover Local Network' to find devices on your network", 'info')
        self.log("  • See all computers, phones, printers, etc. connected to your WiFi", 'info')
        self.log("  • Double-click any device to scan its ports", 'info')
        self.log("", 'info')
        self.log("💡 Tips:", 'info')
        self.log("  • Check the Console tab for detailed progress", 'info')
        self.log("  • Results tab shows structured output", 'info')
        self.log("  • Click Help → Documentation for more info", 'info')
        self.log("", 'info')
        self.log("⚠️  Legal Notice:", 'warning')
        self.log("  Only scan networks you own or have permission to test!", 'warning')
        self.log("  Unauthorized scanning is illegal.", 'warning')
        self.log("", 'info')
        self.log("=" * 70, 'info')
        self.log("Ready to scan! Click 'Start Scan' or 'Discover Local Network'.", 'success')
        self.log("=" * 70, 'info')
        self.log("", 'info')


def main():
    """Main entry point"""
    root = tk.Tk()
    app = NetScannerGUI(root)
    
    # Center window
    root.update_idletasks()
    width = root.winfo_width()
    height = root.winfo_height()
    x = (root.winfo_screenwidth() // 2) - (width // 2)
    y = (root.winfo_screenheight() // 2) - (height // 2)
    root.geometry(f'{width}x{height}+{x}+{y}')
    
    root.mainloop()


if __name__ == '__main__':
    main()
