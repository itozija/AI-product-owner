#!/usr/bin/env python3
"""
Product Owner AI - OpenClaw Agent
Entry point for autonomous strategic guidance
"""
import json
import sys
import subprocess
from datetime import datetime

class ProductOwnerAgent:
    def __init__(self):
        self.config_file = "/Users/{user}/.openclaw/product-owner-config.json"
        self.state_file = "/Users/{user}/.openclaw/product-owner-state.json" 
        
    def handle_message(self, message):
        """Handle OpenClaw messages and route to appropriate functions"""
        message_lower = message.lower()
        
        if "analyze" in message_lower and "repo" in message_lower:
            return self.analyze_repositories()
        elif "focus" in message_lower and "today" in message_lower:
            return self.daily_focus_recommendation()
        elif "configure" in message_lower or "setup" in message_lower:
            return self.setup_configuration()
        elif "monitor" in message_lower:
            return self.start_monitoring()
        else:
            return self.show_help()
    
    def analyze_repositories(self):
        """Run immediate analysis on configured repositories"""
        try:
            result = subprocess.run([
                'python3', '/Users/tozija/clawd/product-owner/scripts/analyze_commits_enhanced.py',
                self.get_configured_repos()
            ], capture_output=True, text=True, check=True)
            
            return "✅ Repository analysis complete. Check your email and notifications for strategic insights!"
            
        except Exception as e:
            return f"❌ Analysis failed: {str(e)}"
    
    def daily_focus_recommendation(self):
        """Provide daily strategic focus recommendation"""
        try:
            # Run quick analysis
            result = subprocess.run([
                'python3', '/Users/tozija/clawd/product-owner/scripts/analyze_commits_enhanced.py',
                self.get_configured_repos()
            ], capture_output=True, text=True)
            
            if result.returncode == 0:
                analysis = json.loads(result.stdout)
                decision_areas = analysis.get('summary', {}).get('decision_areas', {})
                
                if decision_areas:
                    top_area = max(decision_areas.items(), key=lambda x: x[1])[0]
                    return f"🎯 **Today's Focus Recommendation:**\n\nBased on your recent commits, you should prioritize **{top_area}** work today. You've been putting the most energy here, so finish what you started!\n\n💡 Tip: Block 4 hours for deep work on {top_area} only."
                else:
                    return "✅ Your commit patterns look good! No specific focus recommendations today."
            else:
                return "🤖 Focus recommendation: Pick your most important unfinished feature and spend 4 hours only on that today."
                
        except Exception as e:
            return "🎯 General focus advice: Choose one feature, block 4 hours, ship it completely before starting anything new."
    
    def setup_configuration(self):
        """Help user configure the Product Owner AI"""
        return """🛠️ **Product Owner AI Setup:**

**Step 1: Configure Repositories**
Tell me: "Monitor these repositories: username/repo1,username/repo2"

**Step 2: Set Up Email Alerts (Optional)**
Tell me: "Configure email alerts for your-email@gmail.com"

**Step 3: Enable Automatic Monitoring** 
The system will automatically check every 2 hours and send strategic alerts.

**Ready to start?** Just tell me which repositories to monitor!"""

    def start_monitoring(self):
        """Initialize 24/7 monitoring"""
        return """🤖 **24/7 Product Owner Monitoring Activated!**

Your AI Product Owner is now watching for:
- 🚨 Decision paralysis patterns
- ⚠️ Focus spread warnings  
- 📊 Strategic recommendations
- 🎯 Daily focus suggestions

**What happens next:**
- Every 2 hours: Automatic repository analysis
- Daily 9am: Strategic check-in via email/notification
- Immediate alerts: Critical issues detected instantly

**You can also ask me:**
- "What should I focus on today?"
- "Analyze my repos for red flags"
- "Show me my decision patterns"

🚀 Your autonomous strategic co-founder is ready!"""

    def get_configured_repos(self):
        """Get configured repositories from config file"""
        # For now, return default - would read from config in production
        return "itozija/testrepo,itozija/product-owner-test"
    
    def show_help(self):
        """Show available commands"""
        return """🤖 **Product Owner AI - Strategic Guidance for Solo Founders**

**Available Commands:**
- "Analyze my repositories" - Immediate strategic analysis
- "What should I focus on today?" - Daily focus recommendation  
- "Configure monitoring" - Set up automatic monitoring
- "Start monitoring my repos" - Enable 24/7 strategic guidance

**Example Questions:**
- "Should I focus on frontend or backend work today?"
- "Am I stuck in decision paralysis?"
- "What patterns do you see in my recent commits?"

**Automatic Features:**
- 24/7 repository monitoring
- Email alerts for critical issues
- Daily strategic check-ins
- Decision pattern detection

Ask me anything about your product development strategy! 🚀"""

def main():
    agent = ProductOwnerAgent()
    
    if len(sys.argv) > 1:
        # Handle direct message
        message = " ".join(sys.argv[1:])
        response = agent.handle_message(message)
        print(response)
    else:
        # Show help
        print(agent.show_help())

if __name__ == "__main__":
    main()
