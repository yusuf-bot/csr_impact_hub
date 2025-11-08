import requests
import json
from odoo import models, api
from odoo.exceptions import UserError

class GeminiService(models.AbstractModel):
    _name = 'csr.gemini.service'
    _description = 'Gemini AI Service'

    @api.model
    def _get_api_key(self):
        """Retrieve API key from system parameters"""
        return self.env['ir.config_parameter'].sudo().get_param('gemini.api_key')
    
    @api.model
    def generate_impact_report(self, initiative):
        """Generate AI-powered impact report"""
        api_key = self._get_api_key()
        if not api_key:
            raise UserError('Gemini API key not configured. Please set it in System Parameters.')
        
        # Prepare context data
        context = f"""
        Initiative: {initiative.name}
        Category: {initiative.category}
        Target: {initiative.target_value} {initiative.target_type}
        Achieved: {initiative.actual_value}
        Progress: {initiative.progress}%
        Participants: {initiative.participant_count}
        Total Carbon Saved: {sum(initiative.participation_ids.mapped('carbon_saved'))} kg CO₂
        Budget: {initiative.budget} AED
        Spent: {initiative.spent} AED
        
        Generate a concise impact report (3-4 paragraphs) that:
        1. Summarizes the achievement
        2. Translates numbers into relatable comparisons (e.g., "equivalent to planting X trees")
        3. Highlights employee engagement
        4. Provides a forward-looking insight or recommendation
        
        Use an professional yet inspiring tone.
        """
        
        url = f'https://generativelanguage.googleapis.com/v1beta/models/gemini-pro:generateContent?key={api_key}'
        
        payload = {
            "contents": [{
                "parts": [{"text": context}]
            }]
        }
        
        try:
            response = requests.post(url, json=payload, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            report_text = data['candidates'][0]['content']['parts'][0]['text']
            
            # Format as HTML
            html_report = f"<div class='ai-report'><p>{report_text.replace(chr(10), '</p><p>')}</p></div>"
            return html_report
            
        except Exception as e:
            raise UserError(f'Failed to generate AI report: {str(e)}')
    
    @api.model
    def generate_metric_insights(self, initiative):
        """Generate AI insights for metrics"""
        api_key = self._get_api_key()
        if not api_key:
            return {}
        
        context = f"""
        Analyze these CSR metrics and provide ONE sentence insight for each:
        
        Participation Rate: {initiative.participant_count} employees
        Carbon Saved: {sum(initiative.participation_ids.mapped('carbon_saved'))} kg
        Cost Efficiency: {initiative.spent / initiative.actual_value if initiative.actual_value > 0 else 0} AED per unit
        Progress: {initiative.progress}%
        
        Return JSON format:
        {{
            "participation": "insight here",
            "carbon": "insight here",
            "cost_efficiency": "insight here"
        }}
        """
        
        url = f'https://generativelanguage.googleapis.com/v1beta/models/gemini-pro:generateContent?key={api_key}'
        
        payload = {
            "contents": [{
                "parts": [{"text": context}]
            }]
        }
        
        try:
            response = requests.post(url, json=payload, timeout=30)
            data = response.json()
            insights_text = data['candidates'][0]['content']['parts'][0]['text']
            
            # Try to parse JSON
            insights_json = json.loads(insights_text.strip('```json').strip('```').strip())
            return insights_json
            
        except:
            return {}
    
    @api.model
    def predict_goal_achievement(self, initiative):
        """Predict when goal will be reached"""
        api_key = self._get_api_key()
        if not api_key:
            return "Unable to generate prediction"
        
        days_elapsed = (fields.Date.today() - initiative.start_date).days if initiative.start_date else 0
        
        context = f"""
        CSR Initiative Progress Analysis:
        - Current Progress: {initiative.progress}%
        - Days Elapsed: {days_elapsed}
        - Current Value: {initiative.actual_value}
        - Target Value: {initiative.target_value}
        - End Date: {initiative.end_date}
        
        Based on current trajectory, predict:
        1. Will the goal be achieved on time?
        2. Estimated completion date
        3. One actionable recommendation
        
        Respond in 2-3 sentences.
        """
        
        url = f'https://generativelanguage.googleapis.com/v1beta/models/gemini-pro:generateContent?key={api_key}'
        
        payload = {
            "contents": [{
                "parts": [{"text": context}]
            }]
        }
        
        try:
            response = requests.post(url, json=payload, timeout=30)
            data = response.json()
            prediction = data['candidates'][0]['content']['parts'][0]['text']
            return prediction
            
        except:
            return "Unable to generate prediction at this time"