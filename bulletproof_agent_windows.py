#!/usr/bin/env python3
"""
Product Owner AI - Cross-Platform Version
Works on Windows, Mac, and Linux
"""
import sys
import platform

def send_notification(title, message):
    """Cross-platform notifications"""
    system = platform.system()
    
    if system == "Darwin":  # macOS
        import subprocess
        subprocess.run(['osascript', '-e', f'display notification "{message}" with title "{title}"'])
    elif system == "Windows":
        try:
            import win10toast
            toaster = win10toast.ToastNotifier()
            toaster.show_toast(title, message, duration=5)
        except ImportError:
            print(f"💬 {title}: {message}")
    else:  # Linux
        print(f"💬 {title}: {message}")

# Rest of the agent code...
