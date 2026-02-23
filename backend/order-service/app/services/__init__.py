import os
import logging
import requests
from typing import Optional

logger = logging.getLogger(__name__)


class MenuServiceClient:
    """Client for communicating with Menu Service."""
    
    def __init__(self):
        """Initialize menu service client."""
        self.base_url = os.getenv("MENU_SERVICE_URL", "http://menu-service:8080")
        self.timeout = 5
    
    def get_menu_item(self, item_id: int) -> Optional[dict]:
        """
        Get a menu item from menu-service.
        
        Args:
            item_id: Menu item ID
            
        Returns:
            Menu item details or None if not found
        """
        try:
            response = requests.get(
                f"{self.base_url}/api/menu/items/{item_id}",
                timeout=self.timeout
            )
            
            if response.status_code == 200:
                return response.json()
            elif response.status_code == 404:
                logger.warning(f"Menu item {item_id} not found")
                return None
            else:
                logger.error(f"Menu service returned {response.status_code}")
                return None
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to fetch menu item {item_id}: {str(e)}")
            return None
    
    def get_menu_items(self, item_ids: list[int]) -> dict[int, dict]:
        """
        Get multiple menu items from menu-service.
        
        Args:
            item_ids: List of menu item IDs
            
        Returns:
            Dictionary mapping item_id to item details
        """
        items = {}
        for item_id in item_ids:
            item = self.get_menu_item(item_id)
            if item:
                items[item_id] = item
        
        return items
    
    def validate_menu_items(self, item_ids: list[int]) -> tuple[bool, list[int]]:
        """
        Validate that menu items exist and are available.
        
        Args:
            item_ids: List of menu item IDs to validate
            
        Returns:
            Tuple of (all_valid, invalid_item_ids)
        """
        items = self.get_menu_items(item_ids)
        found_ids = set(items.keys())
        requested_ids = set(item_ids)
        
        invalid_ids = list(requested_ids - found_ids)
        
        # Also check availability
        for item in items.values():
            if not item.get("available", False):
                invalid_ids.append(item["id"])
        
        return len(invalid_ids) == 0, invalid_ids
    
    def health_check(self) -> bool:
        """
        Check if menu-service is healthy.
        
        Returns:
            True if service is healthy, False otherwise
        """
        try:
            response = requests.get(
                f"{self.base_url}/health",
                timeout=self.timeout
            )
            return response.status_code == 200
        except requests.exceptions.RequestException:
            logger.error("Menu service health check failed")
            return False
