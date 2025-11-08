from odoo import models, fields, api

class ImpactReportWizard(models.TransientModel):
    _name = 'csr.impact.report.wizard'
    _description = 'Generate Impact Report Wizard'

    initiative_id = fields.Many2one('csr.initiative', string='Initiative', required=True)
    include_ai_insights = fields.Boolean(string='Include AI Insights', default=True)
    include_carbon_equivalents = fields.Boolean(string='Include Carbon Equivalents', default=True)
    report_format = fields.Selection([
        ('html', 'HTML'),
        ('pdf', 'PDF'),
    ], string='Format', default='html')
    
    report_html = fields.Html(string='Generated Report', readonly=True)
    
    def action_generate(self):
        """Generate the report"""
        initiative = self.initiative_id
        
        # Build report HTML
        html_parts = [f"<h1>{initiative.name} - Impact Report</h1>"]
        html_parts.append(f"<h2>Overview</h2>")
        html_parts.append(f"<p><strong>Category:</strong> {dict(initiative._fields['category'].selection).get(initiative.category)}</p>")
        html_parts.append(f"<p><strong>Progress:</strong> {initiative.progress:.1f}%</p>")
        html_parts.append(f"<p><strong>Participants:</strong> {initiative.participant_count} employees</p>")
        
        # Carbon data
        if self.include_carbon_equivalents:
            total_carbon = sum(initiative.participation_ids.mapped('carbon_saved'))
            if total_carbon > 0:
                carbon_service = self.env['csr.carbon.service']
                equivalents = carbon_service.get_carbon_equivalents(total_carbon)
                
                html_parts.append(f"<h2>Environmental Impact</h2>")
                html_parts.append(f"<p><strong>Total CO₂ Saved:</strong> {total_carbon:.2f} kg</p>")
                html_parts.append(f"<p>This is equivalent to:</p>")
                html_parts.append(f"<ul>")
                html_parts.append(f"<li>🌳 Planting {equivalents['trees']} trees</li>")
                html_parts.append(f"<li>🚗 Not driving {equivalents['km_not_driven']} km</li>")
                html_parts.append(f"<li>📱 Charging a phone {equivalents['phone_charges']} times</li>")
                html_parts.append(f"</ul>")
        
        # AI insights
        if self.include_ai_insights and initiative.ai_report:
            html_parts.append(f"<h2>AI-Generated Insights</h2>")
            html_parts.append(initiative.ai_report)
        
        # Financial summary
        html_parts.append(f"<h2>Financial Summary</h2>")
        html_parts.append(f"<p><strong>Budget:</strong> {initiative.budget:,.2f} AED</p>")
        html_parts.append(f"<p><strong>Spent:</strong> {initiative.spent:,.2f} AED</p>")
        html_parts.append(f"<p><strong>Remaining:</strong> {(initiative.budget - initiative.spent):,.2f} AED</p>")
        
        self.report_html = ''.join(html_parts)
        
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'csr.impact.report.wizard',
            'res_id': self.id,
            'view_mode': 'form',
            'target': 'new',
        }