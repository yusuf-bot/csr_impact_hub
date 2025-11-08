import requests
from odoo import models, api
from odoo.exceptions import UserError

class CarbonService(models.AbstractModel):
    _name = 'csr.carbon.service'
    _description = 'Carbon Interface API Service'

    @api.model
    def _get_api_key(self):
        """Retrieve API key from system parameters"""
        return self.env['ir.config_parameter'].sudo().get_param('carbon_interface.api_key')
    
    @api.model
    def calculate_carbon_saved(self, activity_type, value):
        """Calculate carbon saved based on activity"""
        api_key = self._get_api_key()
        if not api_key:
            # Fallback to estimates if API not configured
            return self._estimate_carbon(activity_type, value)
        
        url = 'https://www.carboninterface.com/api/v1/estimates'
        headers = {
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json'
        }
        
        # Map activity to API request
        if activity_type == 'carpooled':
            # Assume value is distance in km
            payload = {
                "type": "vehicle",
                "distance_unit": "km",
                "distance_value": value,
                "vehicle_model_id": "7268a9b7-17e8-4c8d-acca-57059252afe9"  # Average car
            }
        elif activity_type == 'green_action':
            # Estimate based on electricity saved (kWh)
            payload = {
                "type": "electricity",
                "electricity_unit": "kwh",
                "electricity_value": value,
                "country": "ae"
            }
        else:
            return self._estimate_carbon(activity_type, value)
        
        try:
            response = requests.post(url, json=payload, headers=headers, timeout=15)
            response.raise_for_status()
            
            data = response.json()
            carbon_kg = data['data']['attributes']['carbon_kg']
            
            # Carbon saved is the inverse (reduction)
            return carbon_kg
            
        except Exception as e:
            # Fallback to estimates
            return self._estimate_carbon(activity_type, value)
    
    @api.model
    def _estimate_carbon(self, activity_type, value):
        """Fallback carbon estimates"""
        estimates = {
            'carpooled': 0.12,  # 0.12 kg CO₂ per km saved
            'green_action': 0.5,  # 0.5 kg CO₂ per kWh saved
            'recycled': 2.0,  # 2 kg CO₂ per kg recycled
        }
        
        factor = estimates.get(activity_type, 0)
        return value * factor
    
    @api.model
    def get_carbon_equivalents(self, carbon_kg):
        """Translate carbon savings into relatable comparisons"""
        equivalents = {
            'trees_planted': carbon_kg / 21.77,  # One tree absorbs ~21.77 kg CO₂/year
            'km_driven': carbon_kg / 0.12,  # Average car emits 0.12 kg/km
            'phones_charged': carbon_kg / 0.008,  # Phone charge = 0.008 kg CO₂
            'meals': carbon_kg / 2.5,  # Average meal = 2.5 kg CO₂
        }
        
        return {
            'trees': round(equivalents['trees_planted'], 1),
            'km_not_driven': round(equivalents['km_driven'], 0),
            'phone_charges': round(equivalents['phones_charged'], 0),
            'meals': round(equivalents['meals'], 1),
        }