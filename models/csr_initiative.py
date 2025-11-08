from odoo import models, fields, api
from odoo.exceptions import ValidationError

class CSRInitiative(models.Model):
    _name = 'csr.initiative'
    _description = 'CSR Initiative'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'create_date desc'

    name = fields.Char(string='Initiative Name', required=True, tracking=True)
    description = fields.Text(string='Description')
    
    # Category
    category = fields.Selection([
        ('environmental', 'Environmental Responsibility'),
        ('ethical', 'Ethical Responsibility'),
        ('philanthropic', 'Philanthropic Responsibility'),
        ('economic', 'Economic Responsibility'),
    ], string='Category', required=True, tracking=True)
    
    # Status
    state = fields.Selection([
        ('draft', 'Draft'),
        ('active', 'Active'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ], string='Status', default='draft', tracking=True)
    
    # Dates
    start_date = fields.Date(string='Start Date')
    end_date = fields.Date(string='End Date')
    
    # Targets
    target_type = fields.Selection([
        ('carbon', 'CO₂ Reduction (kg)'),
        ('volunteer_hours', 'Volunteer Hours'),
        ('donations', 'Donation Amount (AED)'),
        ('trees', 'Trees Planted'),
        ('people', 'People Impacted'),
    ], string='Target Metric')
    
    target_value = fields.Float(string='Target Value')
    actual_value = fields.Float(string='Actual Value', compute='_compute_actual_value', store=True)
    progress = fields.Float(string='Progress %', compute='_compute_progress', store=True)
    
    # Budget
    budget = fields.Float(string='Budget (AED)')
    spent = fields.Float(string='Spent (AED)', compute='_compute_spent', store=True)
    
    # SDG Alignment
    sdg_goals = fields.Many2many('csr.sdg', string='UN SDG Goals')
    
    # Relationships
    participation_ids = fields.One2many('csr.participation', 'initiative_id', string='Participations')
    metric_ids = fields.One2many('csr.metric', 'initiative_id', string='Metrics')
    
    # Computed
    participant_count = fields.Integer(string='Participants', compute='_compute_participant_count', store=True)
    total_impact_points = fields.Float(string='Total Impact Points', compute='_compute_total_points', store=True)
    
    # AI Report
    ai_report = fields.Html(string='AI Impact Report')
    last_report_date = fields.Datetime(string='Last Report Generated')
    
    @api.depends('participation_ids.actual_value')
    def _compute_actual_value(self):
        for record in self:
            record.actual_value = sum(record.participation_ids.mapped('actual_value'))
    
    @api.depends('target_value', 'actual_value')
    def _compute_progress(self):
        for record in self:
            if record.target_value > 0:
                record.progress = (record.actual_value / record.target_value) * 100
            else:
                record.progress = 0.0
    
    @api.depends('participation_ids.cost')
    def _compute_spent(self):
        for record in self:
            record.spent = sum(record.participation_ids.mapped('cost'))
    
    @api.depends('participation_ids')
    def _compute_participant_count(self):
        for record in self:
            record.participant_count = len(record.participation_ids.mapped('employee_id'))
    
    @api.depends('participation_ids.impact_points')
    def _compute_total_points(self):
        for record in self:
            record.total_impact_points = sum(record.participation_ids.mapped('impact_points'))
    
    def action_start(self):
        self.state = 'active'
    
    def action_complete(self):
        self.state = 'completed'
    
    def action_cancel(self):
        self.state = 'cancelled'
    
    def action_generate_ai_report(self):
        """Call AI service to generate impact report"""
        gemini_service = self.env['csr.gemini.service']
        report = gemini_service.generate_impact_report(self)
        self.ai_report = report
        self.last_report_date = fields.Datetime.now()
        
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': 'Success!',
                'message': 'AI Impact Report generated successfully',
                'type': 'success',
                'sticky': False,
            }
        }

class CSRSDG(models.Model):
    _name = 'csr.sdg'
    _description = 'UN Sustainable Development Goals'
    
    name = fields.Char(string='Goal Name', required=True)
    number = fields.Integer(string='SDG Number')
    description = fields.Text(string='Description')
    color = fields.Integer(string='Color Index')