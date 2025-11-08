import requests
from odoo import models, api

class WeatherService(models.AbstractModel):
    _name = 'csr.weather.service'
    _description = 'Weather API Service'

    @api.model
    def _get_api_key(self):
        """Retrieve API key from system parameters"""
        return self.env['ir.config_parameter'].sudo().get_param('openweather.api_key')
    
    @api.model
    def get_weather(self, city='Dubai'):
        """Get current weather for a city"""
        api_key = self._get_api_key()
        if not api_key:
            return None
        
        url = f'http://api.openweathermap.org/data/2.5/weather'
        params = {
            'q': city,
            'appid': api_key,
            'units': 'metric'
        }
        
        try:
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            return {
                'condition': data['weather'][0]['main'],
                'description': data['weather'][0]['description'],
                'temperature': data['main']['temp'],
                'humidity': data['main']['humidity'],
                'icon': data['weather'][0]['icon'],
            }
            
        except Exception as e:
            return None
    
    @api.model
    def get_forecast(self, city='Dubai', days=5):
        """Get weather forecast"""
        api_key = self._get_api_key()
        if not api_key:
            return []
        
        url = f'http://api.openweathermap.org/data/2.5/forecast'
        params = {
            'q': city,
            'appid': api_key,
            'units': 'metric',
            'cnt': days * 8  # 8 forecasts per day (3-hour intervals)
        }
        
        try:
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            forecasts = []
            
            for item in data['list'][::8]:  # Get one per day
                forecasts.append({
                    'date': item['dt_txt'][:10],
                    'temp': item['main']['temp'],
                    'condition': item['weather'][0]['main'],
                    'description': item['weather'][0]['description'],
                })
            
            return forecasts
            
        except Exception as e:
            return []