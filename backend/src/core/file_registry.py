import hashlib
import json
import os
import logging
from typing import Dict, Optional

logger = logging.getLogger(__name__)

class FileRegistry:
    def __init__(self, registry_path: str = "data/file_registry.json"):
        self.registry_path = registry_path
        self._ensure_registry()

    def _ensure_registry(self):
        """Ensure the registry file exists."""
        if not os.path.exists(self.registry_path):
            with open(self.registry_path, 'w') as f:
                json.dump({}, f)

    def _load_registry(self) -> Dict[str, str]:
        """Load the registry from disk."""
        try:
            with open(self.registry_path, 'r') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Failed to load registry: {e}")
            return {}

    def _save_registry(self, registry: Dict[str, str]):
        """Save the registry to disk."""
        try:
            with open(self.registry_path, 'w') as f:
                json.dump(registry, f, indent=4)
        except Exception as e:
            logger.error(f"Failed to save registry: {e}")

    def calculate_hash(self, file_content: bytes) -> str:
        """Calculate SHA-256 hash of file content."""
        return hashlib.sha256(file_content).hexdigest()

    def check_duplicate(self, file_hash: str, filename: str) -> Optional[str]:
        """
        Check if file is a duplicate.
        Returns:
            - None: No duplicate (safe to upload)
            - filename: The name of the existing file that matches this hash.
        """
        registry = self._load_registry()
        
        # Check if hash exists
        if file_hash in registry:
            existing_filename = registry[file_hash]
            if existing_filename != filename:
                return existing_filename  # Duplicate content, different name
        
        return None

    def register_file(self, file_hash: str, filename: str):
        """Register a new file or update existing one."""
        registry = self._load_registry()
        
        # Remove old entry if this filename existed with a different hash (update scenario)
        # Note: This is an O(N) operation, but registry size is expected to be small (<1000).
        # Optimization: We could maintain a reverse index if needed.
        keys_to_remove = [k for k, v in registry.items() if v == filename]
        for k in keys_to_remove:
            del registry[k]

        # Add new entry
        registry[file_hash] = filename
        self._save_registry(registry)
        logger.info(f"Registered file {filename} with hash {file_hash[:8]}...")

    def unregister_file(self, filename: str):
        """Remove a file from registry (used during deletion)."""
        registry = self._load_registry()
        keys_to_remove = [k for k, v in registry.items() if v == filename]
        for k in keys_to_remove:
            del registry[k]
        self._save_registry(registry)

# Singleton instance
file_registry = FileRegistry()
