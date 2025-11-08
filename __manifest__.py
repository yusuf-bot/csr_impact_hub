# -*- coding: utf-8 -*-
{
    'name': 'CSR Impact Hub',
    'version': '19.0.1.0.0',
    'category': 'Human Resources',
    'summary': 'AI-Powered CSR & Sustainability Management with Gamification',
    'description': """
        CSR Impact Hub - Complete Sustainability Management
        =====================================================
        
        Manage Corporate Social Responsibility initiatives with:
        
        * 🤖 AI-generated impact reports using Gemini
        * 🌍 Real-time carbon footprint tracking via Carbon Interface API
        * 🏆 Employee gamification and leaderboards
        * 📊 Live sustainability metrics and dashboards
        * 🎯 SDG alignment tracking
        * 📈 Predictive analytics and insights
        
        Features:
        ---------
        - Track Environmental, Ethical, Philanthropic, and Economic initiatives
        - Employee participation tracking with impact points
        - Automated carbon footprint calculations
        - AI-powered sentiment analysis and predictions
        - Real-time weather data for event planning
        - Comprehensive reporting and analytics
    """,
    'author': 'The Lion Vibecoders',
    'depends': [
        'base',
        'hr',
        'gamification',
        'web',
        'mail',  # For chatter functionality
    ],
    'data': [
        # Security - MUST BE FIRST
        'security/security_groups.xml',
        'security/ir.model.access.csv',
        'data/sdg_goals.xml',
        
        'data/gamification_data.xml',
        'data/demo_data.xml',
          
        # Wizards
        'wizards/impact_report_wizard_views.xml',

        # Views
        
        'views/csr_initiative_views.xml',
        'views/employee_participation_views.xml',
        'views/leaderboard_views.xml',
        'views/dashboard_views.xml',
        'views/menu_views.xml',
      
    ],
    'demo': [],
    'assets': {
        'web.assets_backend': [
            # Add custom JS/CSS here if needed in future
        ],
    },
    'installable': True,
    'application': True,
    'auto_install': False,
    'license': 'LGPL-3',
    'images': ['static/description/icon.png'],
    'external_dependencies': {
        'python': ['requests'],  # For API calls
    },
}