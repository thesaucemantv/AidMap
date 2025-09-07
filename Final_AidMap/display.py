from flask import Flask, render_template, request, jsonify, redirect, url_for, send_from_directory
from flask_cors import CORS
from user_requests import UserRequestManager
from maps_external.folium_map import InteractiveFoodRequestMap
import json
import os

app = Flask(__name__, static_folder='.', static_url_path='')
CORS(app)

# Initialize request manager
request_manager = UserRequestManager()

@app.route('/')
def index():
    return render_template('global_food_map.html')

@app.route('/<path:filename>')
def serve_static(filename):
    """Serve static files (CSS, JS, images)"""
    return send_from_directory('.', filename)

@app.route('/submit_request', methods=['GET', 'POST'])
def submit_request():
    """Handle food request submission""" 
    # Get user identifier (email for logged-in users, IP for guests)
    user_email = request.headers.get('X-User-Email')
    if user_email:
        user_identifier = user_email
    else:
        user_identifier = request.remote_addr or 'unknown_user'
    
    if request.method == 'POST':
        try:
            data = request.get_json() if request.is_json else request.form
            
            # Extract data
            lat = float(data.get('lat'))
            lon = float(data.get('lon'))
            description = data.get('description', '').strip()
            priority = int(data.get('priority', 1))
            contact_info = data.get('contact_info', '').strip()
            
            # Create the request with user identifier
            new_request = request_manager.create_food_request(
                lat=lat,
                lon=lon,
                description=description,
                priority=priority,
                contact_info=contact_info,
                user_identifier=user_identifier
            )
            
            if request.is_json:
                return jsonify({
                    'success': True,
                    'message': 'Food request submitted successfully. You can submit another request in 24 hours.',
                    'request': new_request
                })
            else:
                return redirect(url_for('index'))
                
        except ValueError as e:
            if request.is_json:
                return jsonify({
                    'success': False,
                    'message': str(e)
                }), 400
            else:
                return render_template('request_form.html', error=str(e))
        except Exception as e:
            if request.is_json:
                return jsonify({
                    'success': False,
                    'message': 'An error occurred while submitting the request'
                }), 500
            else:
                return render_template('request_form.html', error='An error occurred')
    
    # GET request - check cooldown and show form
    cooldown_status = request_manager.check_cooldown(user_identifier)
    return render_template('request_form.html', cooldown_status=cooldown_status)

@app.route('/api/requests')
def get_requests():
    """API endpoint to get all requests"""
    requests = request_manager.get_all_requests()
    return jsonify(requests)

@app.route('/api/requests/active')
def get_active_requests():
    """API endpoint to get only active requests"""
    requests = request_manager.get_active_requests()
    return jsonify(requests)

@app.route('/api/requests/<int:request_id>')
def get_request(request_id):
    """API endpoint to get a specific request"""
    req = request_manager.get_request_by_id(request_id)
    if req:
        return jsonify(req)
    else:
        return jsonify({'error': 'Request not found'}), 404

@app.route('/api/requests/<int:request_id>/status', methods=['PUT'])
def update_request_status(request_id):
    """API endpoint to update request status"""
    try:
        data = request.get_json()
        new_status = data.get('status')
        
        if request_manager.update_request_status(request_id, new_status):
            return jsonify({'success': True, 'message': 'Status updated successfully'})
        else:
            return jsonify({'error': 'Request not found'}), 404
            
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': 'An error occurred'}), 500

@app.route('/api/requests/<int:request_id>', methods=['DELETE'])
def delete_request(request_id):
    """API endpoint to delete a request"""
    if request_manager.delete_request(request_id):
        return jsonify({'success': True, 'message': 'Request deleted successfully'})
    else:
        return jsonify({'error': 'Request not found'}), 404

@app.route('/api/statistics')
def get_statistics():
    """API endpoint to get request statistics"""
    stats = request_manager.get_statistics()
    return jsonify(stats)

@app.route('/api/cooldown')
def get_cooldown_status():
    """API endpoint to check cooldown status"""
    user_identifier = request.remote_addr or 'unknown_user'
    cooldown_status = request_manager.check_cooldown(user_identifier)
    return jsonify(cooldown_status)

@app.route('/api/my-requests')
def get_my_requests():
    """API endpoint to get current user's requests"""
    # Try to get user identifier from request headers (for logged-in users)
    user_email = request.headers.get('X-User-Email')
    if user_email:
        user_identifier = user_email
    else:
        # Fallback to IP address for guest users
        user_identifier = request.remote_addr or 'unknown_user'
    
    user_requests = request_manager.get_user_requests(user_identifier)
    return jsonify(user_requests)

@app.route('/api/requests/<int:request_id>/revoke', methods=['POST'])
def revoke_request(request_id):
    """API endpoint to revoke a user's own request"""
    user_identifier = request.remote_addr or 'unknown_user'
    
    try:
        result = request_manager.revoke_request(request_id, user_identifier)
        
        if result['success']:
            return jsonify(result)
        else:
            return jsonify(result), 400
            
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'An error occurred while revoking the request'
        }), 500

@app.route('/map')
def show_map():
    """Generate and display the map with current requests"""
    # Create map instance
    map_instance = InteractiveFoodRequestMap()
    
    # Add all active requests to the map
    active_requests = request_manager.get_active_requests()
    for req in active_requests:
        map_instance.add_request(
            lat=req['lat'],
            lon=req['lon'],
            weight=req['priority'],
            category=req['category'],
            status=req['status'],
            description=req['description']
        )
    
    # Save map to templates directory
    map_path = 'templates/current_map.html'
    map_instance.show_map(map_path)
    
    return render_template('current_map.html')

@app.route('/api/map-data')
def get_map_data():
    """API endpoint to get map data for frontend integration"""
    active_requests = request_manager.get_active_requests()
    return jsonify({
        'requests': active_requests,
        'center': {
            'lat': 47.6101,  # Bellevue, WA coordinates
            'lon': -122.2015
        },
        'zoom': 12
    })

@app.route('/guest')
def guest_dashboard():
    """Guest dashboard with map and forms"""
    return render_template('global_food_map.html')

if __name__ == '__main__':
    app.run(debug=True)