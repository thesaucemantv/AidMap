import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import random
from typing import List, Dict, Optional
import seaborn as sns

class FoodRequestMap:
    def __init__(self, width=12, height=8):
        """Initialize the map with specified dimensions"""
        self.width = width
        self.height = height
        self.fig, self.ax = plt.subplots(figsize=(width, height))
        self.requests = []
        
        # Set up the map style
        self.setup_map_style()
    
    def setup_map_style(self):
        """Configure the map appearance"""
        # Set background color to represent a city/area
        self.ax.set_facecolor('#f0f8ff')  # Light blue background
        
        # Set map boundaries for Bellevue, Washington area
        self.ax.set_xlim(-122.4, -122.0)  # Bellevue/Seattle area longitude
        self.ax.set_ylim(47.5, 47.7)      # Bellevue/Seattle area latitude
        
        # Add grid for better readability
        self.ax.grid(True, alpha=0.3, linestyle='--')
        
        # Set labels
        self.ax.set_xlabel('Longitude', fontsize=12)
        self.ax.set_ylabel('Latitude', fontsize=12)
        self.ax.set_title('Food Request Map - AidMap', fontsize=16, fontweight='bold', pad=20)
    
    def add_request(self, lat: float, lon: float, weight: float = 1.0, 
                   category: str = "FOOD", status: str = "ACTIVE", 
                   created_at: Optional[datetime] = None):
        """Add a food request to the map"""
        if created_at is None:
            created_at = datetime.now()
            
        request = {
            'lat': lat,
            'lon': lon,
            'weight': weight,
            'category': category,
            'status': status,
            'created_at': created_at
        }
        self.requests.append(request)
    
    def get_request_color(self, request: Dict) -> str:
        """Get color based on request status"""
        status_colors = {
            'ACTIVE': '#ff4444',      # Red for active requests
            'FULFILLED': '#44ff44',   # Green for fulfilled
        }
        return status_colors.get(request['status'], '#000000')
    
    def get_request_size(self, request: Dict) -> float:
        """Get marker size based on weight/priority"""
        base_size = 50
        return base_size * request['weight']
    
    def plot_requests(self):
        """Plot all requests on the map"""
        if not self.requests:
            print("No requests to display")
            return
        
        # Convert to DataFrame for easier handling
        df = pd.DataFrame(self.requests)
        
        # Plot each status group separately for better legend
        statuses = df['status'].unique()
        colors = ['#ff4444', '#44ff44']
        
        for i, status in enumerate(statuses):
            status_data = df[df['status'] == status]
            if len(status_data) > 0:
                self.ax.scatter(
                    status_data['lon'], 
                    status_data['lat'],
                    c=colors[i % len(colors)],
                    s=status_data['weight'] * 50,
                    alpha=0.7,
                    edgecolors='black',
                    linewidth=0.5,
                    label=f'{status} ({len(status_data)})'
                )
    
    def add_legend(self):
        """Add a legend to the map"""
        self.ax.legend(loc='upper right', frameon=True, fancybox=True, shadow=True)
    
    def add_supply_centers(self, centers: List[Dict]):
        """Add supply centers to the map"""
        for center in centers:
            self.ax.scatter(
                center['lon'], 
                center['lat'],
                c='blue',
                s=200,
                marker='s',  # Square marker
                alpha=0.8,
                edgecolors='darkblue',
                linewidth=2,
                label='Supply Center' if center == centers[0] else ""
            )
    
    def add_heatmap_overlay(self):
        """Add a simple heatmap overlay showing request density"""
        if len(self.requests) < 3:
            return
            
        # Create a simple density visualization
        df = pd.DataFrame(self.requests)
        active_requests = df[df['status'] == 'ACTIVE']
        
        if len(active_requests) > 0:
            # Create a 2D histogram
            hist, xedges, yedges = np.histogram2d(
                active_requests['lon'], 
                active_requests['lat'], 
                bins=20
            )
            
            # Plot the heatmap
            extent = [xedges[0], xedges[-1], yedges[0], yedges[-1]]
            self.ax.imshow(hist.T, extent=extent, origin='lower', 
                          cmap='Reds', alpha=0.3, aspect='auto')
    
    def show_map(self, save_path: Optional[str] = None):
        """Display the map"""
        self.plot_requests()
        self.add_legend()
        
        # No preset supply centers - users can add their own
        
        # Add heatmap overlay
        self.add_heatmap_overlay()
        
        # Adjust layout
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"Map saved to {save_path}")
        
        plt.show()

def generate_sample_data(num_requests: int = 50) -> List[Dict]:
    """Generate sample food request data for testing"""
    requests = []
    
    # Bellevue, Washington area coordinates
    base_lat, base_lon = 47.6101, -122.2015
    
    for _ in range(num_requests):
        # Random location within Bellevue area
        lat = base_lat + random.uniform(-0.1, 0.1)
        lon = base_lon + random.uniform(-0.1, 0.1)
        
        # Random weight (1-5)
        weight = random.uniform(1, 5)
        
        # Random status
        status = random.choice(['ACTIVE', 'FULFILLED'])
        
        # Random creation time (within last 7 days)
        created_at = datetime.now() - timedelta(days=random.uniform(0, 7))
        
        requests.append({
            'lat': lat,
            'lon': lon,
            'weight': weight,
            'category': 'FOOD',
            'status': status,
            'created_at': created_at
        })
    
    return requests

def main():
    """Main function to demonstrate the map"""
    print("Creating Food Request Map...")
    
    # Create map instance
    food_map = FoodRequestMap()
    
    # Generate sample data
    sample_requests = generate_sample_data(30)
    
    # Add requests to map
    for request in sample_requests:
        food_map.add_request(
            lat=request['lat'],
            lon=request['lon'],
            weight=request['weight'],
            category=request['category'],
            status=request['status'],
            created_at=request['created_at']
        )
    
    # Display the map
    food_map.show_map(save_path='food_request_map.png')
    
    # Print summary
    df = pd.DataFrame(sample_requests)
    print("\nRequest Summary:")
    print(df['status'].value_counts())
    print(f"\nTotal requests: {len(sample_requests)}")

if __name__ == "__main__":
    main()
