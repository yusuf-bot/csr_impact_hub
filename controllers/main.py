# -*- coding: utf-8 -*-
from odoo import http
from odoo.http import request
import json


class CSRController(http.Controller):
    
    @http.route('/csr/api/leaderboard', type='json', auth='user')
    def get_leaderboard(self, period='monthly', limit=10):
        """API endpoint to fetch leaderboard data"""
        Leaderboard = request.env['csr.leaderboard']
        
        domain = []
        if period == 'monthly':
            domain = [('period', '=', 'monthly')]
        elif period == 'quarterly':
            domain = [('period', '=', 'quarterly')]
        
        records = Leaderboard.search(domain, limit=limit, order='rank asc')
        
        return {
            'success': True,
            'data': [{
                'rank': rec.rank,
                'employee': rec.employee_id.name,
                'points': rec.total_points,
                'hours': rec.volunteer_hours,
                'carbon_saved': rec.carbon_saved,
                'initiatives': rec.initiatives_joined,
                'badges': rec.badge_count,
            } for rec in records]
        }
    
    @http.route('/csr/api/dashboard/stats', type='json', auth='user')
    def get_dashboard_stats(self):
        """API endpoint for dashboard statistics"""
        Initiative = request.env['csr.initiative']
        Participation = request.env['csr.participation']
        
        # Calculate statistics
        total_initiatives = Initiative.search_count([])
        active_initiatives = Initiative.search_count([('state', '=', 'active')])
        total_participants = Participation.search_count([])
        
        # Carbon savings
        total_carbon = sum(Participation.search([]).mapped('carbon_saved'))
        
        # Budget utilization
        initiatives = Initiative.search([('state', '!=', 'draft')])
        total_budget = sum(initiatives.mapped('budget'))
        total_spent = sum(initiatives.mapped('spent'))
        budget_utilization = (total_spent / total_budget * 100) if total_budget > 0 else 0
        
        return {
            'success': True,
            'stats': {
                'total_initiatives': total_initiatives,
                'active_initiatives': active_initiatives,
                'total_participants': total_participants,
                'total_carbon_saved': round(total_carbon, 2),
                'budget_utilization': round(budget_utilization, 2),
                'total_budget': total_budget,
                'total_spent': total_spent,
            }
        }
    
    @http.route('/csr/api/initiative/<int:initiative_id>/progress', type='json', auth='user')
    def get_initiative_progress(self, initiative_id):
        """Get real-time progress for an initiative"""
        initiative = request.env['csr.initiative'].browse(initiative_id)
        
        if not initiative.exists():
            return {'success': False, 'error': 'Initiative not found'}
        
        return {
            'success': True,
            'data': {
                'name': initiative.name,
                'progress': initiative.progress,
                'target': initiative.target_value,
                'actual': initiative.actual_value,
                'participants': initiative.participant_count,
                'budget_spent': initiative.spent,
                'budget_total': initiative.budget,
            }
        }
    
    @http.route('/csr/webhook/carbon', type='json', auth='public', csrf=False)
    def carbon_webhook(self):
        """Webhook endpoint for carbon calculation updates"""
        # This can be used if Carbon Interface API supports webhooks
        data = json.loads(request.httprequest.data)
        
        # Process carbon data updates
        # You can implement logic to update participation records
        
        return {'success': True, 'message': 'Webhook received'}
    
    @http.route('/csr/api/employee/my-stats', type='json', auth='user')
    def get_my_stats(self):
        """Get current user's CSR statistics"""
        employee = request.env['hr.employee'].search([('user_id', '=', request.env.uid)], limit=1)
        
        if not employee:
            return {'success': False, 'error': 'Employee record not found'}
        
        participations = request.env['csr.participation'].search([('employee_id', '=', employee.id)])
        
        total_points = sum(participations.mapped('impact_points'))
        total_hours = sum(p.actual_value for p in participations if p.activity_type == 'volunteer')
        total_carbon = sum(participations.mapped('carbon_saved'))
        
        # Get rank from leaderboard
        leaderboard = request.env['csr.leaderboard'].search([('employee_id', '=', employee.id)], limit=1)
        
        return {
            'success': True,
            'data': {
                'employee': employee.name,
                'total_points': total_points,
                'volunteer_hours': total_hours,
                'carbon_saved': round(total_carbon, 2),
                'initiatives_joined': len(participations.mapped('initiative_id')),
                'rank': leaderboard.rank if leaderboard else None,
                'badges': leaderboard.badge_count if leaderboard else 0,
            }
        }