from odoo import models, fields, api

class ImpactMetrics(models.Model):
    _name = 'csr.metric'
    _description = 'CSR Impact Metrics'
    _order = 'date desc'

    initiative_id = fields.Many2one('csr.initiative', string='Initiative', required=True)
    date = fields.Date(string='Date', default=fields.Date.today)
    
    metric_type = fields.Selection([
        ('carbon', 'Carbon Footprint'),
        ('participation', 'Participation Rate'),
        ('cost_efficiency', 'Cost per Impact Unit'),
        ('reach', 'People Reached'),
        ('roi', 'Return on Investment'),
    ], string='Metric Type', required=True)
    
    value = fields.Float(string='Value')
    target = fields.Float(string='Target')
    unit = fields.Char(string='Unit')
    
    # AI Insights
    ai_insight = fields.Text(string='AI Analysis')
    trend = fields.Selection([
        ('improving', 'Improving'),
        ('stable', 'Stable'),
        ('declining', 'Declining'),
    ], string='Trend')
    
    # API Data
    api_data = fields.Json(string='Raw API Data')
    last_sync = fields.Datetime(string='Last Synced')
    
    @api.model
    def refresh_metrics(self, initiative_id):
        """Refresh all metrics for an initiative"""
        initiative = self.env['csr.initiative'].browse(initiative_id)
        
        # Calculate participation rate
        if initiative.participant_count > 0:
            total_employees = self.env['hr.employee'].search_count([])
            participation_rate = (initiative.participant_count / total_employees) * 100
            
            self.create({
                'initiative_id': initiative_id,
                'metric_type': 'participation',
                'value': participation_rate,
                'unit': '%',
            })
        
        # Calculate cost efficiency
        if initiative.actual_value > 0:
            cost_per_unit = initiative.spent / initiative.actual_value
            
            self.create({
                'initiative_id': initiative_id,
                'metric_type': 'cost_efficiency',
                'value': cost_per_unit,
                'unit': 'AED per unit',
            })
        
        # Get carbon metrics from API
        carbon_service = self.env['csr.carbon.service']
        total_carbon = sum(initiative.participation_ids.mapped('carbon_saved'))
        
        self.create({
            'initiative_id': initiative_id,
            'metric_type': 'carbon',
            'value': total_carbon,
            'unit': 'kg CO₂',
            'last_sync': fields.Datetime.now(),
        })
        
        # Generate AI insights
        gemini_service = self.env['csr.gemini.service']
        insights = gemini_service.generate_metric_insights(initiative)
        
        # Update existing metrics with AI insights
        recent_metrics = self.search([
            ('initiative_id', '=', initiative_id),
            ('date', '=', fields.Date.today()),
        ])
        
        for metric in recent_metrics:
            metric.ai_insight = insights.get(metric.metric_type, '')