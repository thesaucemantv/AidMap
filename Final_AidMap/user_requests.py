"""
User Request Management Module
Handles user food request submissions and management
"""

from datetime import datetime
from typing import List, Dict, Optional
import json
import os
import time
from datetime import datetime, timedelta

class UserRequestManager:
    def __init__(self, data_file: str = "user_requests.json", cooldown_file: str = "request_cooldowns.json"):
        """Initialize the user request manager"""
        self.data_file = data_file
        self.cooldown_file = cooldown_file
        self.requests = self.load_requests()
        self.cooldowns = self.load_cooldowns()
    
    def load_requests(self) -> List[Dict]:
        """Load existing requests from file"""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r') as f:
                    return json.load(f)
            except (json.JSONDecodeError, FileNotFoundError):
                return []
        return []
    
    def load_cooldowns(self) -> Dict:
        """Load cooldown data from file"""
        if os.path.exists(self.cooldown_file):
            try:
                with open(self.cooldown_file, 'r') as f:
                    return json.load(f)
            except (json.JSONDecodeError, FileNotFoundError):
                return {}
        return {}
    
    def save_requests(self):
        """Save requests to file"""
        with open(self.data_file, 'w') as f:
            json.dump(self.requests, f, indent=2, default=str)
    
    def save_cooldowns(self):
        """Save cooldown data to file"""
        with open(self.cooldown_file, 'w') as f:
            json.dump(self.cooldowns, f, indent=2, default=str)
    
    def check_cooldown(self, user_identifier: str = "default_user") -> Dict:
        """
        Check if user is in cooldown period
        
        Args:
            user_identifier: Unique identifier for the user (IP, session, etc.)
        
        Returns:
            Dict with cooldown status and remaining time
        """
        if user_identifier not in self.cooldowns:
            return {'in_cooldown': False, 'remaining_seconds': 0}
        
        last_submission = datetime.fromisoformat(self.cooldowns[user_identifier])
        cooldown_end = last_submission + timedelta(hours=24)
        now = datetime.now()
        
        if now < cooldown_end:
            remaining = (cooldown_end - now).total_seconds()
            return {
                'in_cooldown': True, 
                'remaining_seconds': int(remaining),
                'cooldown_end': cooldown_end.isoformat()
            }
        else:
            # Cooldown expired, remove from cooldowns
            del self.cooldowns[user_identifier]
            self.save_cooldowns()
            return {'in_cooldown': False, 'remaining_seconds': 0}
    
    def set_cooldown(self, user_identifier: str = "default_user"):
        """Set 24-hour cooldown for user"""
        self.cooldowns[user_identifier] = datetime.now().isoformat()
        self.save_cooldowns()
    
    def create_food_request(self, lat: float, lon: float, description: str, 
                          priority: int = 1, contact_info: str = "", 
                          category: str = "FOOD", user_identifier: str = "default_user") -> Dict:
        """
        Create a new food request with 24-hour cooldown
        
        Args:
            lat: Latitude coordinate
            lon: Longitude coordinate  
            description: Description of the food request
            priority: Priority level (1-5, where 5 is highest)
            contact_info: Contact information (optional)
            category: Request category (default: "FOOD")
            user_identifier: Unique identifier for the user
        
        Returns:
            Dict containing the created request or cooldown info
        """
        # Check cooldown first
        cooldown_status = self.check_cooldown(user_identifier)
        if cooldown_status['in_cooldown']:
            raise ValueError(f"You can only submit one request per 24 hours. Please wait {self.format_time_remaining(cooldown_status['remaining_seconds'])} before submitting again.")
        
        # Validate inputs
        if not (-90 <= lat <= 90):
            raise ValueError("Latitude must be between -90 and 90")
        if not (-180 <= lon <= 180):
            raise ValueError("Longitude must be between -180 and 180")
        if not (1 <= priority <= 5):
            raise ValueError("Priority must be between 1 and 5")
        if not description.strip():
            raise ValueError("Description cannot be empty")
        
        # Create request
        request = {
            'id': len(self.requests) + 1,
            'lat': lat,
            'lon': lon,
            'description': description.strip(),
            'priority': priority,
            'contact_info': contact_info.strip(),
            'category': category,
            'status': 'ACTIVE',
            'created_at': datetime.now().isoformat(),
            'updated_at': datetime.now().isoformat(),
            'user_identifier': user_identifier
        }
        
        # Add to requests list
        self.requests.append(request)
        
        # Set 24-hour cooldown
        self.set_cooldown(user_identifier)
        
        # Save to file
        self.save_requests()
        
        # Simulate 24-hour cooldown with time.sleep (for demonstration)
        # Note: In production, you'd want to handle this differently
        print(f"Request submitted successfully. 24-hour cooldown started for user {user_identifier}")
        
        return request
    
    def format_time_remaining(self, seconds: int) -> str:
        """Format remaining time in a human-readable format"""
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        seconds = seconds % 60
        
        if hours > 0:
            return f"{hours}h {minutes}m {seconds}s"
        elif minutes > 0:
            return f"{minutes}m {seconds}s"
        else:
            return f"{seconds}s"
    
    def get_all_requests(self) -> List[Dict]:
        """Get all requests"""
        return self.requests.copy()
    
    def get_active_requests(self) -> List[Dict]:
        """Get only active requests"""
        return [req for req in self.requests if req['status'] == 'ACTIVE']
    
    def get_user_requests(self, user_identifier: str) -> List[Dict]:
        """Get all requests for a specific user"""
        return [req for req in self.requests if req.get('user_identifier') == user_identifier]
    
    def get_request_by_id(self, request_id: int) -> Optional[Dict]:
        """Get a specific request by ID"""
        for req in self.requests:
            if req['id'] == request_id:
                return req
        return None
    
    def update_request_status(self, request_id: int, new_status: str) -> bool:
        """
        Update the status of a request
        
        Args:
            request_id: ID of the request to update
            new_status: New status ('ACTIVE', 'FULFILLED', 'CANCELLED')
        
        Returns:
            True if update successful, False if request not found
        """
        valid_statuses = ['ACTIVE', 'FULFILLED', 'CANCELLED']
        if new_status not in valid_statuses:
            raise ValueError(f"Status must be one of: {valid_statuses}")
        
        for req in self.requests:
            if req['id'] == request_id:
                req['status'] = new_status
                req['updated_at'] = datetime.now().isoformat()
                self.save_requests()
                return True
        return False
    
    def delete_request(self, request_id: int) -> bool:
        """
        Delete a request
        
        Args:
            request_id: ID of the request to delete
        
        Returns:
            True if deletion successful, False if request not found
        """
        for i, req in enumerate(self.requests):
            if req['id'] == request_id:
                del self.requests[i]
                self.save_requests()
                return True
        return False
    
    def revoke_request(self, request_id: int, user_identifier: str) -> Dict:
        """
        Revoke a user's own request and clear their cooldown
        
        Args:
            request_id: ID of the request to revoke
            user_identifier: User who owns the request
        
        Returns:
            Dict with revocation status and message
        """
        # Find the request
        request = None
        for req in self.requests:
            if req['id'] == request_id:
                request = req
                break
        
        if not request:
            return {'success': False, 'message': 'Request not found'}
        
        # Check if user owns this request
        if request.get('user_identifier') != user_identifier:
            return {'success': False, 'message': 'You can only revoke your own requests'}
        
        # Check if request is already fulfilled
        if request['status'] == 'FULFILLED':
            return {'success': False, 'message': 'Cannot revoke a fulfilled request'}
        
        # Remove the request
        self.requests = [req for req in self.requests if req['id'] != request_id]
        self.save_requests()
        
        # Clear the user's cooldown to allow immediate resubmission
        if user_identifier in self.cooldowns:
            del self.cooldowns[user_identifier]
            self.save_cooldowns()
        
        return {
            'success': True, 
            'message': 'Request revoked successfully. You can now submit a new request.',
            'revoked_request': request
        }
    
    def get_requests_by_location(self, lat: float, lon: float, radius: float = 0.1) -> List[Dict]:
        """
        Get requests within a certain radius of a location
        
        Args:
            lat: Center latitude
            lon: Center longitude
            radius: Search radius in degrees (default: 0.1)
        
        Returns:
            List of requests within the radius
        """
        nearby_requests = []
        for req in self.requests:
            # Simple distance calculation (not precise for large distances)
            lat_diff = abs(req['lat'] - lat)
            lon_diff = abs(req['lon'] - lon)
            if lat_diff <= radius and lon_diff <= radius:
                nearby_requests.append(req)
        return nearby_requests
    
    def get_statistics(self) -> Dict:
        """Get statistics about requests"""
        if not self.requests:
            return {
                'total_requests': 0,
                'active_requests': 0,
                'fulfilled_requests': 0,
                'cancelled_requests': 0,
                'average_priority': 0
            }
        
        total = len(self.requests)
        active = len([r for r in self.requests if r['status'] == 'ACTIVE'])
        fulfilled = len([r for r in self.requests if r['status'] == 'FULFILLED'])
        cancelled = len([r for r in self.requests if r['status'] == 'CANCELLED'])
        avg_priority = sum(r['priority'] for r in self.requests) / total
        
        return {
            'total_requests': total,
            'active_requests': active,
            'fulfilled_requests': fulfilled,
            'cancelled_requests': cancelled,
            'average_priority': round(avg_priority, 2)
        }

def initialize_food_request(lat: float, lon: float, description: str, 
                          priority: int = 1, contact_info: str = "", 
                          user_identifier: str = "default_user") -> Dict:
    """
    Convenience function to initialize a food request
    
    Args:
        lat: Latitude coordinate
        lon: Longitude coordinate
        description: Description of the food request
        priority: Priority level (1-5, where 5 is highest)
        contact_info: Contact information (optional)
        user_identifier: Unique identifier for the user
    
    Returns:
        Dict containing the created request
    """
    manager = UserRequestManager()
    return manager.create_food_request(lat, lon, description, priority, contact_info, user_identifier)

# Example usage
if __name__ == "__main__":
    # Create a request manager
    manager = UserRequestManager()
    
    # Example: Create a food request
    try:
        request = manager.create_food_request(
            lat=47.6101,
            lon=-122.2015,
            description="Family of 4 needs groceries for the week",
            priority=3,
            contact_info="john.doe@email.com",
            user_identifier="example_user_123"
        )
        print(f"Created request: {request}")
        
        # Get statistics
        stats = manager.get_statistics()
        print(f"Statistics: {stats}")
        
    except ValueError as e:
        print(f"Error: {e}")
