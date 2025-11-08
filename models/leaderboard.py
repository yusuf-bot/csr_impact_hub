from odoo import models, fields, api

class CSRLeaderboard(models.Model):
    _name = 'csr.leaderboard'
    _description = 'CSR Leaderboard'
    _order = 'total_points desc'
    _rec_name = 'employee_id'

    employee_id = fields.Many2one('hr.employee', string='Employee', required=True)
    total_points = fields.Float(string='Total Points', compute='_compute_total_points', store=True)
    rank = fields.Integer(string='Rank', compute='_compute_rank', store=True)
    
    # Activity breakdown
    volunteer_hours = fields.Float(string='Volunteer Hours', compute='_compute_activities', store=True)
    donations_made = fields.Float(string='Donations (AED)', compute='_compute_activities', store=True)
    carbon_saved = fields.Float(string='CO₂ Saved (kg)', compute='_compute_activities', store=True)
    initiatives_joined = fields.Integer(string='Initiatives Joined', compute='_compute_activities', store=True)
    
    # Badges
    badge_ids = fields.Many2many('gamification.badge.user', string='Badges Earned')
    badge_count = fields.Integer(string='Badges', compute='_compute_badge_count', store=True)
    
    # Period
    period = fields.Selection([
        ('monthly', 'This Month'),
        ('quarterly', 'This Quarter'),
        ('yearly', 'This Year'),
        ('all_time', 'All Time'),
    ], string='Period', default='monthly')
    
    # Avatar
    image = fields.Binary(related='employee_id.image_1920', string='Avatar')
    
    @api.depends('employee_id')
    def _compute_total_points(self):
        for record in self:
            participations = self.env['csr.participation'].search([
                ('employee_id', '=', record.employee_id.id)
            ])
            record.total_points = sum(participations.mapped('impact_points'))
    
    @api.depends('total_points')
    def _compute_rank(self):
        all_records = self.search([], order='total_points desc')
        for index, record in enumerate(all_records, start=1):
            record.rank = index
    
    @api.depends('employee_id')
    def _compute_activities(self):
        for record in self:
            participations = self.env['csr.participation'].search([
                ('employee_id', '=', record.employee_id.id)
            ])
            
            record.volunteer_hours = sum(
                participations.filtered(lambda p: p.activity_type == 'volunteer').mapped('actual_value')
            )
            record.donations_made = sum(
                participations.filtered(lambda p: p.activity_type == 'donation').mapped('actual_value')
            )
            record.carbon_saved = sum(participations.mapped('carbon_saved'))
            record.initiatives_joined = len(participations.mapped('initiative_id'))
    
    @api.depends('badge_ids')
    def _compute_badge_count(self):
        for record in self:
            record.badge_count = len(record.badge_ids)
    
    @api.model
    def refresh_leaderboard(self):
        """Rebuild entire leaderboard"""
        # Delete existing records
        self.search([]).unlink()
        
        # Get all employees who have participated
        employees = self.env['csr.participation'].search([]).mapped('employee_id')
        
        # Create leaderboard entries
        for employee in employees:
            self.create({'employee_id': employee.id})