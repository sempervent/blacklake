"""Daemon/watch mode for automatic metadata processing."""

import os
import sys
import time
import signal
import logging
from pathlib import Path
from typing import Dict, Any, List, Optional
import json
from datetime import datetime
import threading
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

from .auto import AutoMetadataProcessor
from .solr import SolrAutoIndexer


class MetadataWatcher(FileSystemEventHandler):
    """File system watcher for automatic metadata processing."""
    
    def __init__(self, processor: AutoMetadataProcessor, 
                 solr_indexer: Optional[SolrAutoIndexer] = None,
                 config: Optional[Dict[str, Any]] = None):
        self.processor = processor
        self.solr_indexer = solr_indexer
        self.config = config or {}
        self.logger = logging.getLogger(__name__)
        
        # Configuration
        self.ignore_patterns = self.config.get("ignore_patterns", [
            ".*", "*.tmp", "*.temp", "*.log", "*.lock"
        ])
        self.processed_files = set()
        self.batch_delay = self.config.get("batch_delay", 5.0)  # seconds
        self.batch_timer = None
        
    def should_process(self, file_path: Path) -> bool:
        """Check if file should be processed."""
        # Check ignore patterns
        for pattern in self.ignore_patterns:
            if file_path.match(pattern):
                return False
        
        # Check if already processed recently
        if str(file_path) in self.processed_files:
            return False
        
        # Check file size (skip very large files)
        max_size = self.config.get("max_file_size", 100 * 1024 * 1024)  # 100MB
        if file_path.stat().st_size > max_size:
            self.logger.warning(f"Skipping large file: {file_path}")
            return False
        
        return True
    
    def on_created(self, event):
        """Handle file creation."""
        if event.is_directory:
            return
        
        file_path = Path(event.src_path)
        if self.should_process(file_path):
            self._schedule_processing(file_path)
    
    def on_modified(self, event):
        """Handle file modification."""
        if event.is_directory:
            return
        
        file_path = Path(event.src_path)
        if self.should_process(file_path):
            self._schedule_processing(file_path)
    
    def _schedule_processing(self, file_path: Path):
        """Schedule file for processing with batching."""
        self.processed_files.add(str(file_path))
        
        # Cancel existing timer
        if self.batch_timer:
            self.batch_timer.cancel()
        
        # Schedule new processing
        self.batch_timer = threading.Timer(
            self.batch_delay, 
            self._process_batch
        )
        self.batch_timer.start()
    
    def _process_batch(self):
        """Process all pending files."""
        try:
            # Get files to process
            files_to_process = list(self.processed_files)
            self.processed_files.clear()
            
            for file_path_str in files_to_process:
                file_path = Path(file_path_str)
                if not file_path.exists():
                    continue
                
                try:
                    self._process_file(file_path)
                except Exception as e:
                    self.logger.error(f"Error processing {file_path}: {e}")
        
        except Exception as e:
            self.logger.error(f"Error in batch processing: {e}")
    
    def _process_file(self, file_path: Path):
        """Process a single file."""
        try:
            self.logger.info(f"Processing file: {file_path}")
            
            # Process with automatic metadata
            result = self.processor.process_file(
                file_path,
                extractors=self.config.get("extractors"),
                policy=self.config.get("policy"),
                llm_enrich=self.config.get("llm_enrich", False),
                dry_run=False
            )
            
            # Index in Solr if available
            if self.solr_indexer:
                self.solr_indexer.auto_index_file(file_path)
            
            self.logger.info(f"Processed {file_path} with confidence {result['confidence']:.2f}")
            
        except Exception as e:
            self.logger.error(f"Error processing {file_path}: {e}")


class MetadataDaemon:
    """Daemon for automatic metadata processing."""
    
    def __init__(self, watch_path: Path, config: Optional[Dict[str, Any]] = None):
        self.watch_path = watch_path
        self.config = config or {}
        self.logger = self._setup_logging()
        
        # Initialize components
        self.processor = AutoMetadataProcessor(watch_path)
        self.solr_indexer = None
        
        # Initialize Solr if configured
        solr_url = self.config.get("solr_url")
        if solr_url:
            from .solr import SolrAutoIndexer
            self.solr_indexer = SolrAutoIndexer(solr_url)
        
        # Initialize watcher
        self.watcher = MetadataWatcher(
            self.processor, 
            self.solr_indexer, 
            self.config
        )
        
        # Initialize observer
        self.observer = Observer()
        self.observer.schedule(
            self.watcher, 
            str(watch_path), 
            recursive=self.config.get("recursive", True)
        )
        
        # Signal handling
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
        
        self.running = False
    
    def _setup_logging(self) -> logging.Logger:
        """Setup logging for daemon."""
        logger = logging.getLogger("blacklake-daemon")
        logger.setLevel(logging.INFO)
        
        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        
        # Formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        console_handler.setFormatter(formatter)
        
        logger.addHandler(console_handler)
        
        # File handler if configured
        log_file = self.config.get("log_file")
        if log_file:
            file_handler = logging.FileHandler(log_file)
            file_handler.setLevel(logging.INFO)
            file_handler.setFormatter(formatter)
            logger.addHandler(file_handler)
        
        return logger
    
    def _signal_handler(self, signum, frame):
        """Handle shutdown signals."""
        self.logger.info(f"Received signal {signum}, shutting down...")
        self.stop()
    
    def start(self):
        """Start the daemon."""
        try:
            self.logger.info(f"Starting Blacklake metadata daemon for {self.watch_path}")
            self.logger.info(f"Configuration: {self.config}")
            
            # Start observer
            self.observer.start()
            self.running = True
            
            self.logger.info("Daemon started successfully")
            
            # Keep running
            while self.running:
                time.sleep(1)
                
        except Exception as e:
            self.logger.error(f"Error starting daemon: {e}")
            raise
    
    def stop(self):
        """Stop the daemon."""
        self.logger.info("Stopping daemon...")
        self.running = False
        self.observer.stop()
        self.observer.join()
        self.logger.info("Daemon stopped")
    
    def run_once(self):
        """Run processing once for all files in the directory."""
        self.logger.info("Running one-time processing...")
        
        pattern = self.config.get("pattern", "*")
        results = self.processor.process_directory(
            self.watch_path,
            pattern=pattern,
            extractors=self.config.get("extractors"),
            policy=self.config.get("policy"),
            llm_enrich=self.config.get("llm_enrich", False),
            dry_run=False
        )
        
        self.logger.info(f"Processed {results['summary']['successful']} files successfully")
        if results['summary']['failed'] > 0:
            self.logger.warning(f"Failed to process {results['summary']['failed']} files")
        
        return results


def create_systemd_service(service_name: str = "blacklake-metadata", 
                          user: str = "blacklake",
                          watch_path: str = "/data",
                          config_file: str = "/etc/blacklake/daemon.conf") -> str:
    """Create systemd service file for Linux."""
    service_content = f"""[Unit]
Description=Blacklake Metadata Daemon
After=network.target
Wants=network.target

[Service]
Type=simple
User={user}
Group={user}
WorkingDirectory={watch_path}
ExecStart=/usr/local/bin/blacklake daemon start --config {config_file}
ExecReload=/bin/kill -HUP $MAINPID
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal

# Security settings
NoNewPrivileges=true
PrivateTmp=true
ProtectSystem=strict
ProtectHome=true
ReadWritePaths={watch_path}

[Install]
WantedBy=multi-user.target
"""
    return service_content


def create_launchd_plist(service_name: str = "com.blacklake.metadata",
                        user: str = "blacklake",
                        watch_path: str = "/data",
                        config_file: str = "/usr/local/etc/blacklake/daemon.conf") -> str:
    """Create launchd plist file for macOS."""
    plist_content = f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>{service_name}</string>
    
    <key>ProgramArguments</key>
    <array>
        <string>/usr/local/bin/blacklake</string>
        <string>daemon</string>
        <string>start</string>
        <string>--config</string>
        <string>{config_file}</string>
    </array>
    
    <key>WorkingDirectory</key>
    <string>{watch_path}</string>
    
    <key>UserName</key>
    <string>{user}</string>
    
    <key>RunAtLoad</key>
    <true/>
    
    <key>KeepAlive</key>
    <true/>
    
    <key>StandardOutPath</key>
    <string>/var/log/blacklake/daemon.log</string>
    
    <key>StandardErrorPath</key>
    <string>/var/log/blacklake/daemon.error.log</string>
</dict>
</plist>
"""
    return plist_content


def install_systemd_service(service_name: str = "blacklake-metadata",
                          user: str = "blacklake",
                          watch_path: str = "/data",
                          config_file: str = "/etc/blacklake/daemon.conf"):
    """Install systemd service on Linux."""
    import subprocess
    
    # Create service file
    service_content = create_systemd_service(service_name, user, watch_path, config_file)
    service_file = f"/etc/systemd/system/{service_name}.service"
    
    with open(service_file, 'w') as f:
        f.write(service_content)
    
    # Reload systemd
    subprocess.run(["systemctl", "daemon-reload"], check=True)
    
    # Enable service
    subprocess.run(["systemctl", "enable", service_name], check=True)
    
    print(f"Systemd service {service_name} installed successfully")
    print(f"Start with: systemctl start {service_name}")
    print(f"Status with: systemctl status {service_name}")


def install_launchd_service(service_name: str = "com.blacklake.metadata",
                           user: str = "blacklake",
                           watch_path: str = "/data",
                           config_file: str = "/usr/local/etc/blacklake/daemon.conf"):
    """Install launchd service on macOS."""
    import subprocess
    
    # Create plist file
    plist_content = create_launchd_plist(service_name, user, watch_path, config_file)
    plist_file = f"/Library/LaunchDaemons/{service_name}.plist"
    
    with open(plist_file, 'w') as f:
        f.write(plist_content)
    
    # Load service
    subprocess.run(["launchctl", "load", plist_file], check=True)
    
    print(f"Launchd service {service_name} installed successfully")
    print(f"Start with: launchctl start {service_name}")
    print(f"Status with: launchctl list | grep {service_name}")
