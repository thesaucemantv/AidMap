import folium
import pandas as pd
from datetime import datetime, timedelta
import random
from typing import List, Dict, Optional

class InteractiveFoodRequestMap:
    def __init__(self, center_lat: float = 20.0, center_lon: float = 0.0, zoom_start: int = 2):
        """Initialize the interactive global map centered on the world"""
        self.center_lat = center_lat
        self.center_lon = center_lon
        self.zoom_start = zoom_start
        self.requests = []
        
        # Create the base map with multiple tile options - global view
        self.map = folium.Map(
            location=[center_lat, center_lon],
            zoom_start=zoom_start,
            tiles='OpenStreetMap',
            min_zoom=1,  # Allow zooming out to see entire world
            max_zoom=18,  # Allow zooming in to street level
            world_copy_jump=True  # Allow seamless panning around the world
        )
        
        # Add multiple tile layers like Google Maps
        folium.TileLayer(
            tiles='https://mt1.google.com/vt/lyrs=m&x={x}&y={y}&z={z}',
            attr='Google Maps',
            name='Google Maps',
            overlay=False,
            control=True
        ).add_to(self.map)
        
        folium.TileLayer(
            tiles='https://mt1.google.com/vt/lyrs=s&x={x}&y={y}&z={z}',
            attr='Google Satellite',
            name='Google Satellite',
            overlay=False,
            control=True
        ).add_to(self.map)
        
        folium.TileLayer(
            tiles='https://mt1.google.com/vt/lyrs=y&x={x}&y={y}&z={z}',
            attr='Google Hybrid',
            name='Google Hybrid',
            overlay=False,
            control=True
        ).add_to(self.map)
        
        folium.TileLayer(
            tiles='CartoDB positron',
            name='CartoDB Positron',
            overlay=False,
            control=True
        ).add_to(self.map)
        
        folium.TileLayer(
            tiles='CartoDB dark_matter',
            name='CartoDB Dark',
            overlay=False,
            control=True
        ).add_to(self.map)
    
    def add_request(self, lat: float, lon: float, weight: float = 1.0, 
                   category: str = "FOOD", status: str = "ACTIVE", 
                   created_at: Optional[datetime] = None, description: str = ""):
        """Add a food request to the map"""
        if created_at is None:
            created_at = datetime.now()
            
        request = {
            'lat': lat,
            'lon': lon,
            'weight': weight,
            'category': category,
            'status': status,
            'created_at': created_at,
            'description': description
        }
        self.requests.append(request)
    
    def get_request_icon(self, request: Dict) -> str:
        """Get icon color based on request status"""
        status_colors = {
            'ACTIVE': 'red',
            'FULFILLED': 'green',
            'PENDING': 'orange'
        }
        return status_colors.get(request['status'], 'gray')
    
    def get_request_size(self, request: Dict) -> int:
        """Get marker size based on weight/priority"""
        base_size = 8
        return min(base_size + int(request['weight'] * 2), 15)
    
    def plot_requests(self):
        """Plot all requests on the map"""
        if not self.requests:
            print("No requests to display")
            return
        
        # Convert to DataFrame for easier handling
        df = pd.DataFrame(self.requests)
        
        # Plot each status group separately
        statuses = df['status'].unique()
        
        for status in statuses:
            status_data = df[df['status'] == status]
            if len(status_data) > 0:
                for _, request in status_data.iterrows():
                    # Create popup text
                    popup_text = f"""
                    <b>{request['category']} Request</b><br>
                    Status: {request['status']}<br>
                    Weight: {request['weight']}<br>
                    Created: {request['created_at'].strftime('%Y-%m-%d %H:%M')}<br>
                    {request['description']}
                    """
                    
                    # Add marker
                    folium.CircleMarker(
                        location=[request['lat'], request['lon']],
                        radius=self.get_request_size(request),
                        popup=folium.Popup(popup_text, max_width=200),
                        color='black',
                        weight=1,
                        fillColor=self.get_request_icon(request),
                        fillOpacity=0.7,
                        tooltip=f"{request['category']} - {request['status']}"
                    ).add_to(self.map)
    
    def add_supply_centers(self, centers: List[Dict]):
        """Add supply centers to the map"""
        for center in centers:
            popup_text = f"""
            <b>{center.get('name', 'Supply Center')}</b><br>
            Type: {center.get('type', 'Food Distribution')}<br>
            Capacity: {center.get('capacity', 'Unknown')}<br>
            {center.get('description', '')}
            """
            
            folium.Marker(
                location=[center['lat'], center['lon']],
                popup=folium.Popup(popup_text, max_width=200),
                tooltip=center.get('name', 'Supply Center'),
                icon=folium.Icon(color='blue', icon='warehouse', prefix='fa')
            ).add_to(self.map)
    
    def add_heatmap_layer(self):
        """Add a heatmap layer showing request density"""
        if len(self.requests) < 3:
            return
        
        # Filter active requests for heatmap
        active_requests = [req for req in self.requests if req['status'] == 'ACTIVE']
        
        if len(active_requests) > 0:
            # Create heatmap data
            heat_data = [[req['lat'], req['lon'], req['weight']] for req in active_requests]
            
            # Add heatmap layer
            from folium.plugins import HeatMap
            HeatMap(
                heat_data,
                name='Request Density',
                min_opacity=0.2,
                max_zoom=18,
                radius=25,
                blur=15,
                gradient={0.4: 'blue', 0.6: 'cyan', 0.7: 'lime', 0.8: 'yellow', 1.0: 'red'}
            ).add_to(self.map)
    
    def add_layer_control(self):
        """Add layer control to toggle different map layers"""
        folium.LayerControl().add_to(self.map)
    
    def show_map(self, save_path: str = 'global_food_map.html'):
        """Display the map and save to HTML file"""
        # Plot all requests
        self.plot_requests()
        
        # No preset supply centers - users can add their own
        
        # Add heatmap layer
        self.add_heatmap_layer()
        
        # Add layer control
        self.add_layer_control()
        
        # Save the map
        self.map.save(save_path)
        print(f"Interactive map saved to {save_path}")
        print("Open the HTML file in your web browser to view the map")
        
        return self.map

def generate_sample_data(num_requests: int = 50) -> List[Dict]:
    """Generate sample food request data from around the world"""
    requests = []
    
    # Global locations from different continents
    locations = [
        # North America
        (47.6101, -122.2015, "Bellevue, Washington, USA"),
        (40.7128, -74.0060, "New York City, USA"),
        (34.0522, -118.2437, "Los Angeles, USA"),
        (43.6532, -79.3832, "Toronto, Canada"),
        (19.4326, -99.1332, "Mexico City, Mexico"),
        
        # South America
        (-23.5505, -46.6333, "São Paulo, Brazil"),
        (-34.6118, -58.3960, "Buenos Aires, Argentina"),
        (-12.0464, -77.0428, "Lima, Peru"),
        (-33.4489, -70.6693, "Santiago, Chile"),
        
        # Europe
        (51.5074, -0.1278, "London, UK"),
        (48.8566, 2.3522, "Paris, France"),
        (52.5200, 13.4050, "Berlin, Germany"),
        (41.9028, 12.4964, "Rome, Italy"),
        (55.7558, 37.6176, "Moscow, Russia"),
        (59.9311, 10.7579, "Oslo, Norway"),
        
        # Asia
        (35.6762, 139.6503, "Tokyo, Japan"),
        (22.3193, 114.1694, "Hong Kong"),
        (1.3521, 103.8198, "Singapore"),
        (28.6139, 77.2090, "New Delhi, India"),
        (31.2304, 121.4737, "Shanghai, China"),
        (37.5665, 126.9780, "Seoul, South Korea"),
        (13.7563, 100.5018, "Bangkok, Thailand"),
        
        # Africa
        (-26.2041, 28.0473, "Johannesburg, South Africa"),
        (30.0444, 31.2357, "Cairo, Egypt"),
        (6.5244, 3.3792, "Lagos, Nigeria"),
        (-1.2921, 36.8219, "Nairobi, Kenya"),
        (33.8869, 35.5131, "Beirut, Lebanon"),
        
        # Australia & Oceania
        (-33.8688, 151.2093, "Sydney, Australia"),
        (-37.8136, 144.9631, "Melbourne, Australia"),
        (-36.8485, 174.7633, "Auckland, New Zealand"),
        (-8.6500, 115.2167, "Bali, Indonesia"),
        
        # Islands
        (21.3099, -157.8581, "Honolulu, Hawaii"),
        (25.7617, -80.1918, "Miami, Florida"),
        (18.2208, -66.5901, "San Juan, Puerto Rico"),
        (64.1466, -21.9426, "Reykjavik, Iceland")
    ]
    
    for _ in range(num_requests):
        # Pick a random location
        lat, lon, area = random.choice(locations)
        
        # Add some random variation (smaller for global scale)
        lat += random.uniform(-0.1, 0.1)
        lon += random.uniform(-0.1, 0.1)
        
        # Random weight (1-5)
        weight = random.uniform(1, 5)
        
        # Random status
        status = random.choice(['ACTIVE', 'FULFILLED', 'PENDING'])
        
        # Random creation time (within last 30 days for global scale)
        created_at = datetime.now() - timedelta(days=random.uniform(0, 30))
        
        # Random description
        descriptions = [
            "Family of 4 needs groceries",
            "Senior citizen food assistance",
            "Emergency food for single parent",
            "Student meal assistance",
            "Homeless shelter food request",
            "Refugee camp food distribution",
            "Disaster relief food aid",
            "Community kitchen meal request",
            "School lunch program",
            "Food bank distribution"
        ]
        
        requests.append({
            'lat': lat,
            'lon': lon,
            'weight': weight,
            'category': 'FOOD',
            'status': status,
            'created_at': created_at,
            'description': random.choice(descriptions)
        })
    
    return requests

def main():
    """Main function to demonstrate the global interactive map"""
    print("Creating Global Interactive Food Request Map...")
    
    # Create global map instance
    food_map = InteractiveFoodRequestMap()
    
    # Generate sample data from around the world
    sample_requests = generate_sample_data(75)
    
    # Add requests to map
    for request in sample_requests:
        food_map.add_request(
            lat=request['lat'],
            lon=request['lon'],
            weight=request['weight'],
            category=request['category'],
            status=request['status'],
            created_at=request['created_at'],
            description=request['description']
        )
    
    # Display the map
    food_map.show_map()
    
    # Print summary
    df = pd.DataFrame(sample_requests)
    print("\nGlobal Request Summary:")
    print(df['status'].value_counts())
    print(f"\nTotal requests: {len(sample_requests)}")
    print(f"Covering {len(set([(req['lat'], req['lon']) for req in sample_requests]))} unique locations worldwide")

if __name__ == "__main__":
    main()
