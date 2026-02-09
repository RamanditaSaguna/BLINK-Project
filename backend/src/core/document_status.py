import json
import os
import logging
from datetime import datetime
from typing import Dict, Optional

logger = logging.getLogger(__name__)

class DocumentStatusRegistry:
    def __init__(self, registry_path: str = "data/document_status.json"):
        self.registry_path = registry_path
        self._ensure_registry()

    def _ensure_registry(self):
        """Ensure the registry file exists."""
        if not os.path.exists(self.registry_path):
            with open(self.registry_path, 'w') as f:
                json.dump({}, f)

    def _load_registry(self) -> Dict[str, dict]:
        """Load the registry from disk."""
        try:
            with open(self.registry_path, 'r') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Failed to load status registry: {e}")
            return {}

    def _save_registry(self, registry: Dict[str, dict]):
        """Save the registry to disk."""
        try:
            with open(self.registry_path, 'w') as f:
                json.dump(registry, f, indent=4)
        except Exception as e:
            logger.error(f"Failed to save status registry: {e}")

    def sync_with_storage(self, storage_dir: str):
        """
        Synchronize registry with actual files in storage directory.
        - Adds new files found in storage to registry (Default: Ready, Active).
        """
        if not os.path.exists(storage_dir):
            return

        registry = self._load_registry()
        actual_files = set(f for f in os.listdir(storage_dir) if f.endswith('.pdf'))
        registry_files = set(registry.keys())

        updated = False

        # 1. Add missing files
        new_files = actual_files - registry_files
        for filename in new_files:
            registry[filename] = {
                "status": "Ready", 
                "error": None,
                "last_updated": datetime.now().isoformat(),
                "is_active": True
            }
            logger.info(f"Auto-registered found file: {filename}")
            updated = True

        if updated:
            self._save_registry(registry)

    def update_status(self, filename: str, status: str, error: Optional[str] = None):
        """
        Update status for a document.
        """
        registry = self._load_registry()
        
        entry = registry.get(filename, {})
        # Preserve is_active if it exists, default to True
        is_active = entry.get("is_active", True)
        
        entry = {
            "status": status,
            "error": error,
            "last_updated": datetime.now().isoformat(),
            "is_active": is_active
        }
        
        # If transitioning to Ready, clear error
        if status == "Ready":
            entry["error"] = None
            
        registry[filename] = entry
        self._save_registry(registry)
        logger.info(f"Document {filename} status updated to: {status}")

    def toggle_status(self, filename: str, is_active: bool):
        """Toggle the active status of a document."""
        registry = self._load_registry()
        if filename in registry:
            registry[filename]["is_active"] = is_active
            registry[filename]["last_updated"] = datetime.now().isoformat()
            self._save_registry(registry)
            logger.info(f"Toggled {filename} active status to {is_active}")
        else:
            logger.warning(f"Attempted to toggle unknown file: {filename}")

    def get_status(self, filename: str) -> dict:
        """Get status for a document."""
        registry = self._load_registry()
        return registry.get(filename, {"status": "Unknown", "error": None, "is_active": True})

    def get_active_documents(self) -> list:
        """Get list of filenames that are active and ready."""
        registry = self._load_registry()
        return [
            filename for filename, data in registry.items() 
            if data.get("status") == "Ready" and data.get("is_active", True)
        ]

    def delete_status(self, filename: str):
        """Remove status entry (e.g. on file delete)."""
        registry = self._load_registry()
        if filename in registry:
            del registry[filename]
            self._save_registry(registry)

# Singleton
doc_status_registry = DocumentStatusRegistry()
