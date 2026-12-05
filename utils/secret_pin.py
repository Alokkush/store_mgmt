"""
Secret PIN management for license management access
"""

import hashlib
import os
import json

class SecretPINManager:
    """Manages the secret PIN for license management access"""
    
    # Configuration file for secret PIN
    SECRET_PIN_FILE = ".secret_pin_config.dat"
    
    # Default secret PIN is "1234" - simple default for initial setup
    DEFAULT_PIN = "1234"
    DEFAULT_PIN_HASH = "03ac674216f3e15c761ee1a5e255f067953623c8b388b4459e13f978d7c846f4"  # SHA-256 hash of "1234"
    
    def __init__(self):
        """Initialize the secret PIN manager"""
        self.pin_hash = self.DEFAULT_PIN_HASH
        self.load_pin_configuration()
    
    def load_pin_configuration(self):
        """Load secret PIN configuration from file"""
        try:
            if os.path.exists(self.SECRET_PIN_FILE):
                with open(self.SECRET_PIN_FILE, 'rb') as f:
                    # Read the encrypted/obfuscated data
                    data = f.read()
                    # Simple obfuscation - XOR with a key
                    key = b"secret_pin_key_2025"
                    decrypted_data = bytes([data[i] ^ key[i % len(key)] for i in range(len(data))])
                    config = json.loads(decrypted_data.decode('utf-8'))
                    
                    # Verify integrity with hash
                    stored_hash = config.get('hash', '')
                    content_to_hash = config.get('pin_hash', '')
                    calculated_hash = hashlib.sha256(content_to_hash.encode()).hexdigest()
                    
                    if stored_hash == calculated_hash:
                        self.pin_hash = config['pin_hash']
        except Exception:
            # If there's any error, use default
            pass
    
    def save_pin_configuration(self, pin_hash):
        """Save secret PIN configuration to file"""
        try:
            # Create configuration data
            config = {
                'pin_hash': pin_hash
            }
            
            # Add integrity hash
            content_to_hash = config['pin_hash']
            config['hash'] = hashlib.sha256(content_to_hash.encode()).hexdigest()
            
            # Convert to JSON and obfuscate
            json_data = json.dumps(config)
            key = b"secret_pin_key_2025"
            encrypted_data = bytes([ord(json_data[i]) ^ key[i % len(key)] for i in range(len(json_data))])
            
            # Save to file
            with open(self.SECRET_PIN_FILE, 'wb') as f:
                f.write(encrypted_data)
                
            # Update current instance
            self.pin_hash = pin_hash
            
            return True
        except Exception:
            return False
    
    def verify_pin(self, pin):
        """
        Verify the provided PIN against the stored hash
        
        Args:
            pin (str): The PIN to verify
            
        Returns:
            bool: True if PIN is correct, False otherwise
        """
        if not pin:
            return False
            
        # Hash the entered PIN
        pin_hash = hashlib.sha256(pin.encode()).hexdigest()
        
        # Check against stored hash
        return pin_hash == self.pin_hash
    
    def change_pin(self, old_pin, new_pin):
        """
        Change the secret PIN
        
        Args:
            old_pin (str): The current PIN
            new_pin (str): The new PIN
            
        Returns:
            bool: True if PIN was changed successfully, False otherwise
        """
        # Verify old PIN first
        if not self.verify_pin(old_pin):
            return False
            
        # Validate new PIN (should be numeric and of appropriate length)
        if not new_pin or len(new_pin) < 4:
            return False
            
        # Hash and save new PIN
        new_pin_hash = hashlib.sha256(new_pin.encode()).hexdigest()
        return self.save_pin_configuration(new_pin_hash)

# Global instance
secret_pin_manager = SecretPINManager()

def verify_secret_pin(pin):
    """
    Verify the provided secret PIN
    
    Args:
        pin (str): The PIN to verify
        
    Returns:
        bool: True if PIN is correct, False otherwise
    """
    return secret_pin_manager.verify_pin(pin)

def change_secret_pin(old_pin, new_pin):
    """
    Change the secret PIN
    
    Args:
        old_pin (str): The current PIN
        new_pin (str): The new PIN
        
    Returns:
        bool: True if PIN was changed successfully, False otherwise
    """
    return secret_pin_manager.change_pin(old_pin, new_pin)