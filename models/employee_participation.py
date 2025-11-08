from odoo import models, fields, api
from datetime import datetime

class EmployeeParticipation(models.Model):
    _name = 'csr.participation'
    _description = 'Employee CSR Participation'
    _order = 'date desc'

    employee_id = fields.Many2one('hr.employee', string='Employee', required=True)
    initiative_id = fields.Many2one('csr.initiative', string='Initiative', required=True)
    
    date = fields.Date(string='Date', default=fields.Date.today, required=True)
    
    activity_type = fields.Selection([
        ('volunteer', 'Volunteered'),
        ('donation', 'Donated'),
        ('green_action', 'Green Action'),
        ('carpooled', 'Carpooled'),
        ('recycled', 'Recycled'),
        ('planted', 'Planted Trees'),
        ('training', 'Attended Training'),
    ], string='Activity Type', required=True)
    
    # Quantity tracking
    actual_value = fields.Float(string='Value Contributed')
    unit = fields.Char(string='Unit', compute='_compute_unit', store=True)
    
    # Financial
    cost = fields.Float(string='Cost (AED)')
    
    # Carbon tracking
    carbon_saved = fields.Float(string='CO₂ Saved (kg)', compute='_compute_carbon_saved', store=True)
    
    # Gamification
    impact_points = fields.Float(string='Impact Points', compute='_compute_impact_points', store=True)
    
    # Notes
    notes = fields.Text(string='Notes')
    proof_document = fields.Binary(string='Proof/Receipt')
    proof_filename = fields.Char(string='Filename')
    
    # Weather data for outdoor activities
    weather_condition = fields.Char(string='Weather Condition')
    temperature = fields.Float(string='Temperature (°C)')
    
    @api.depends('initiative_id.target_type')
    def _compute_unit(self):
        unit_map = {
            'carbon': 'kg CO₂',
            'volunteer_hours': 'hours',
            'donations': 'AED',
            'trees': 'trees',
            'people': 'people',
        }
        for record in self:
            record.unit = unit_map.get(record.initiative_id.target_type, '')
    
    @api.depends('activity_type', 'actual_value')
    def _compute_carbon_saved(self):
        """Calculate carbon saved using Carbon Interface API"""
        carbon_service = self.env['csr.carbon.service']
        for record in self:
            if record.activity_type in ['carpooled', 'green_action']:
                record.carbon_saved = carbon_service.calculate_carbon_saved(
                    activity_type=record.activity_type,
                    value=record.actual_value
                )
            else:
                record.carbon_saved = 0.0
    
    @api.depends('actual_value', 'activity_type', 'carbon_saved')
    def _compute_impact_points(self):
        """Calculate gamification points"""
        points_map = {
            'volunteer': 10,  # 10 points per hour
            'donation': 0.01,  # 0.01 points per AED
            'green_action': 5,
            'carpooled': 2,
            'recycled': 3,
            'planted': 20,  # 20 points per tree
            'training': 15,
        }
        
        for record in self:
            base_points = points_map.get(record.activity_type, 1) * record.actual_value
            carbon_bonus = record.carbon_saved * 0.5  # Bonus for carbon savings
            record.impact_points = base_points + carbon_bonus
    
    @api.model
    def create(self, vals):
        """Fetch weather data for outdoor activities"""
        participation = super().create(vals)
        
        if participation.activity_type in ['volunteer', 'planted'] and participation.date == fields.Date.today():
            weather_service = self.env['csr.weather.service']
            weather_data = weather_service.get_weather('Dubai')  # Default to Dubai, make configurable
            
            if weather_data:
                participation.weather_condition = weather_data.get('condition')
                participation.temperature = weather_data.get('temperature')
        
        # Award gamification points
        self._award_gamification_points(participation)
        
        return participation
    
    def _award_gamification_points(self, participation):
        """Award points to employee in gamification module"""
        # This integrates with Odoo's built-in gamification
        pass  # Implementation depends on gamification goals setup