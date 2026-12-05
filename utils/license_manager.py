"""
License Manager for Store Maintenance
Implements date-based license validation with hidden configuration mechanism.
"""

import datetime
import hashlib
import json
import os
from tkinter import messagebox
import tkinter as tk

class LicenseManager:
    """Manages date-based license validation for the application."""
    
    # Default license period (April 1, 2025 to March 31, 2026)
    DEFAULT_START_DATE = datetime.date(2025, 4, 1)
    DEFAULT_END_DATE = datetime.date(2026, 3, 31)
    
    # Hidden configuration file name (obfuscated)
    CONFIG_FILE = ".license_config.dat"
    
    def __init__(self):
        """Initialize the license manager."""
        self.start_date = self.DEFAULT_START_DATE
        self.end_date = self.DEFAULT_END_DATE
        self.load_configuration()
    
    def load_configuration(self):
        """Load license configuration from hidden file."""
        try:
            if os.path.exists(self.CONFIG_FILE):
                with open(self.CONFIG_FILE, 'rb') as f:
                    # Read the encrypted/obfuscated data
                    data = f.read()
                    # Simple obfuscation - XOR with a key
                    key = b"store_license_key_2025"
                    decrypted_data = bytes([data[i] ^ key[i % len(key)] for i in range(len(data))])
                    config = json.loads(decrypted_data.decode('utf-8'))
                    
                    # Verify integrity with hash
                    stored_hash = config.get('hash', '')
                    content_to_hash = f"{config.get('start', '')}|{config.get('end', '')}"
                    calculated_hash = hashlib.sha256(content_to_hash.encode()).hexdigest()
                    
                    if stored_hash == calculated_hash:
                        self.start_date = datetime.datetime.fromisoformat(config['start']).date()
                        self.end_date = datetime.datetime.fromisoformat(config['end']).date()
        except Exception:
            # If there's any error, use defaults
            pass
    
    def save_configuration(self, start_date, end_date):
        """
        Save license configuration to hidden file.
        This is the hidden mechanism to modify date limits.
        """
        try:
            # Create configuration data
            config = {
                'start': start_date.isoformat(),
                'end': end_date.isoformat()
            }
            
            # Add integrity hash
            content_to_hash = f"{config['start']}|{config['end']}"
            config['hash'] = hashlib.sha256(content_to_hash.encode()).hexdigest()
            
            # Convert to JSON and obfuscate
            json_data = json.dumps(config)
            key = b"store_license_key_2025"
            encrypted_data = bytes([ord(json_data[i]) ^ key[i % len(key)] for i in range(len(json_data))])
            
            # Save to file
            with open(self.CONFIG_FILE, 'wb') as f:
                f.write(encrypted_data)
                
            # Update current instance
            self.start_date = start_date
            self.end_date = end_date
            
            return True
        except Exception:
            return False
    
    def is_license_valid(self):
        """
        Check if the current date is within the licensed period.
        
        Returns:
            bool: True if license is valid, False otherwise
        """
        current_date = datetime.date.today()
        return self.start_date <= current_date <= self.end_date
    
    def get_license_info(self):
        """
        Get license information for display purposes.
        
        Returns:
            dict: License information
        """
        return {
            'start_date': self.start_date,
            'end_date': self.end_date,
            'is_valid': self.is_license_valid(),
            'days_remaining': (self.end_date - datetime.date.today()).days if self.is_license_valid() else 0
        }
    
    def show_license_expired_message(self, parent=None):
        """Display a message indicating the license has expired."""
        if parent:
            messagebox.showerror(
                "License Expired",
                "Your license for this application has expired.\n"
                "Please contact the administrator to renew your license.",
                parent=parent
            )
        else:
            messagebox.showerror(
                "License Expired",
                "Your license for this application has expired.\n"
                "Please contact the administrator to renew your license."
            )
    
    def disable_application_features(self, app_instance):
        """
        Disable application features if license is expired.
        This method should be called to restrict functionality.
        """
        if not self.is_license_valid():
            # Disable key functionality
            try:
                # This would depend on the specific application structure
                # Example implementation:
                if hasattr(app_instance, 'frames'):
                    for frame_name, frame in app_instance.frames.items():
                        if hasattr(frame, 'disable_features'):
                            frame.disable_features()
            except Exception:
                pass

# Global license manager instance
license_manager = LicenseManager()

def check_license(parent=None):
    """
    Check if the license is valid and show message if not.
    
    Args:
        parent: Parent window for message dialogs
        
    Returns:
        bool: True if license is valid, False otherwise
    """
    if not license_manager.is_license_valid():
        license_manager.show_license_expired_message(parent)
        return False
    return True

def get_license_info():
    """
    Get current license information.
    
    Returns:
        dict: License information
    """
    return license_manager.get_license_info()

def update_license_dates(start_date, end_date):
    """
    Hidden function to update license dates.
    This is the secret mechanism to modify the license period.
    
    Args:
        start_date (datetime.date): New start date
        end_date (datetime.date): New end date
        
    Returns:
        bool: True if successful, False otherwise
    """
    return license_manager.save_configuration(start_date, end_date)

# Hidden access function - this is the secret mechanism
def secret_license_access(command, *args):
    """
    Secret access point for license management.
    This is the hidden mechanism that can be accessed through a specific method.
    
    Args:
        command (str): Command to execute ('check', 'info', 'update')
        *args: Additional arguments for the command
        
    Returns:
        Various: Depends on the command
    """
    if command == 'check':
        return license_manager.is_license_valid()
    elif command == 'info':
        return license_manager.get_license_info()
    elif command == 'update' and len(args) == 2:
        return update_license_dates(args[0], args[1])
    elif command == 'disable_features' and len(args) == 1:
        license_manager.disable_application_features(args[0])
        return True
    else:
        return None