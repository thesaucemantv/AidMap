import matplotlib.pyplot as plt
import contextily as ctx
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
from typing import List, Dict, Optional
import seaborn as sns
from shapely.geometry import Point
import geopandas as gpd

class RealMapFoodRequestMap:
    def __init__(self, width=12, height=8):
        """Initialize the map with real street map background"""
        self.width = width
        self.height = height
        self.fig, self.ax = plt.subplots(figsize=(width, height))
        self.requests = []
        
        # Bellevue, Washington bounds
        self.bounds = {
            'west': -122.4,
            'east': -122.0,
            'south': 47.5,
            'north': 47.7
        }
        
        # Set up the map style
        self.setup_map_style()
    
    def setup_map_style(self):
        """Configure the map appearance with real map background"""
        # Set map boundaries for Bellevue, Washington area
        self.ax.set_xlim(self.bounds['west'], self.bounds['east'])
        self.ax.set_ylim(self.bounds['south'], self.bounds['north'])
        
        # Add real map background using contextily
        try:
            # Add OpenStreetMap background
            ctx.add_basemap(
                self.ax,
                crs='EPSG:4326',
                source=ctx.providers.OpenStreetMap.Mapnik,
                alpha=0.7
            )
        except Exception as e:
            print(f"Could not load map tiles: {e}")
            print("Using plain background instead")
            # Fallback to plain background
            self.ax.set_facecolor('#f0f8ff')
        
        # Add grid for better readability
        self.ax.grid(True, alpha=0.3, linestyle='--')
        
        # Set labels
        self.ax.set_xlabel('Longitude', fontsize=12)
        self.ax.set_ylabel('Latitude', fontsize=12)
        self.ax.set_title('Food Request Map - Bellevue, WA (Real Street Map)', 
                         fontsize=16, fontweight='bold', pad=20)
    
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
            'PENDING': '#ffaa44',     # Orange for pending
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
        colors = ['#ff4444', '#44ff44', '#ffaa44']
        
        for i, status in enumerate(statuses):
            status_data = df[df['status'] == status]
            if len(status_data) > 0:
                self.ax.scatter(
                    status_data['lon'], 
                    status_data['lat'],
                    c=colors[i % len(colors)],
                    s=status_data['weight'] * 50,
                    alpha=0.8,
                    edgecolors='black',
                    linewidth=1,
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
                alpha=0.9,
                edgecolors='darkblue',
                linewidth=2,
                label='Supply Center' if center == centers[0] else ""
            )
            
            # Add center name as text
            self.ax.annotate(
                center.get('name', 'Supply Center'),
                (center['lon'], center['lat']),
                xytext=(5, 5),
                textcoords='offset points',
                fontsize=8,
                bbox=dict(boxstyle='round,pad=0.3', facecolor='white', alpha=0.7)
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
        
        # Add some sample supply centers in Bellevue area
        supply_centers = [
            {'lat': 47.6101, 'lon': -122.2015, 'name': 'Bellevue Downtown'},
            {'lat': 47.6148, 'lon': -122.1958, 'name': 'Crossroads Center'},
            {'lat': 47.6085, 'lon': -122.1980, 'name': 'Bellevue Square'}
        ]
        self.add_supply_centers(supply_centers)
        
        # Add heatmap overlay
        self.add_heatmap_overlay()
        
        # Adjust layout
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"Map saved to {save_path}")
        
        plt.show()

def generate_sample_data(num_requests: int = 30) -> List[Dict]:
    """Generate sample food request data for Bellevue area"""
    requests = []
    
    # Bellevue, Washington area coordinates
    base_lat, base_lon = 47.6101, -122.2015
    
    # Sample locations around Bellevue
    locations = [
        (47.6101, -122.2015, "Downtown Bellevue"),
        (47.6148, -122.1958, "Crossroads area"),
        (47.6085, -122.1980, "Bellevue Square"),
        (47.6120, -122.2040, "Old Bellevue"),
        (47.6060, -122.1920, "Factoria area"),
        (47.6180, -122.1880, "Lake Hills"),
        (47.6020, -122.2100, "Newport area")
    ]
    
    for _ in range(num_requests):
        # Pick a random location
        lat, lon, area = random.choice(locations)
        
        # Add some random variation
        lat += random.uniform(-0.005, 0.005)
        lon += random.uniform(-0.005, 0.005)
        
        # Random weight (1-5)
        weight = random.uniform(1, 5)
        
        # Random status
        status = random.choice(['ACTIVE', 'FULFILLED', 'PENDING'])
        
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
    """Main function to demonstrate the real map"""
    print("Creating Real Street Map for Bellevue, WA...")
    
    # Create map instance
    food_map = RealMapFoodRequestMap()
    
    # Generate sample data
    sample_requests = generate_sample_data(25)
    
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
    food_map.show_map(save_path='bellevue_real_map.png')
    
    # Print summary
    df = pd.DataFrame(sample_requests)
    print("\nRequest Summary:")
    print(df['status'].value_counts())
    print(f"\nTotal requests: {len(sample_requests)}")

if __name__ == "__main__":
    main()
