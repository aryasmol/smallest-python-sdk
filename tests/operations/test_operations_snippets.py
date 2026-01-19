"""
Test: Operations Documentation Snippets
Tests code examples from the Operations section of docs.

Run: python tests/operations/test_operations_snippets.py
"""

import os
import asyncio
from dotenv import load_dotenv

load_dotenv()

# =============================================================================
# SETUP
# =============================================================================
print("=" * 60)
print("OPERATIONS DOCUMENTATION SNIPPET TESTS")
print("=" * 60)

from smallestai.atoms import AtomsClient

client = AtomsClient()

def print_pass(msg):
    print(f"✅ {msg}")

def print_fail(msg):
    print(f"❌ {msg}")

def print_skip(msg):
    print(f"⚠️ {msg}")

# =============================================================================
# 1. RATE LIMITS: Check Usage (from rate-limits.mdx)
# =============================================================================
print("\n[1. Rate Limits: Check Usage]")

try:
    # Snippet from rate-limits.mdx
    org = client.get_organization()
    
    print(f"   Minutes: {org.data.minutes_used} / {org.data.minutes_limit}")
    print(f"   Agents:  {org.data.agents_used} / {org.data.agents_limit}")
    print_pass("get_organization() works")
except Exception as e:
    print_fail(f"get_organization() failed: {e}")

# =============================================================================
# 2. RATE LIMITS: Usage Alerts (from rate-limits.mdx)
# =============================================================================
print("\n[2. Rate Limits: Usage Alerts Function]")

def check_usage_alerts(client):
    """Check usage and return any alerts."""
    alerts = []
    org = client.get_organization()
    
    # Minutes alert
    minutes_used = org.data.minutes_used or 0
    minutes_limit = org.data.minutes_limit or 1
    minutes_pct = (minutes_used / minutes_limit) * 100
    
    if minutes_pct > 90:
        alerts.append({
            "type": "CRITICAL",
            "message": f"Minutes at {minutes_pct:.0f}% ({minutes_used}/{minutes_limit})"
        })
    elif minutes_pct > 75:
        alerts.append({
            "type": "WARNING",
            "message": f"Minutes at {minutes_pct:.0f}%"
        })
    
    return alerts

try:
    alerts = check_usage_alerts(client)
    if alerts:
        for a in alerts:
            print(f"   {a['type']}: {a['message']}")
    else:
        print("   No alerts (usage under 75%)")
    print_pass("check_usage_alerts() works")
except Exception as e:
    print_fail(f"check_usage_alerts() failed: {e}")

# =============================================================================
# 3. COMMON ISSUES: Context Limiting (from common-issues.mdx)
# =============================================================================
print("\n[3. Common Issues: Context Limiting]")

# Simulating context limitation pattern
class MockContext:
    def __init__(self):
        self.messages = [{"role": "user", "content": f"msg {i}"} for i in range(100)]

context = MockContext()
print(f"   Original messages: {len(context.messages)}")

# Apply the documented fix
messages = context.messages[-10:]
print(f"   Limited to last 10: {len(messages)}")

if len(messages) == 10:
    print_pass("Context limiting pattern works")
else:
    print_fail("Context limiting didn't work")

# =============================================================================
# 4. COMMON ISSUES: Memory Cleanup (from common-issues.mdx)
# =============================================================================
print("\n[4. Common Issues: Memory Cleanup Pattern]")

# Simulating memory cleanup
if len(context.messages) > 50:
    context.messages = context.messages[-20:]
    
print(f"   After cleanup: {len(context.messages)} messages")
if len(context.messages) == 20:
    print_pass("Memory cleanup pattern works")
else:
    print_fail("Memory cleanup failed")

# =============================================================================
# 5. LOGGING: Structured Logging Setup (from logging-observability.mdx)
# =============================================================================
print("\n[5. Logging: Loguru Setup]")

try:
    from loguru import logger
    import sys
    
    # Configure logger as per docs
    logger.remove()
    logger.add(
        sys.stdout,
        format="<green>{time:HH:mm:ss}</green> | <level>{level}</level> | {message}",
        level="INFO"
    )
    
    logger.info("Test log message")
    print_pass("Loguru configuration works")
except ImportError:
    print_skip("Loguru not installed (pip install loguru)")
except Exception as e:
    print_fail(f"Loguru setup failed: {e}")

# =============================================================================
# SUMMARY
# =============================================================================
print("\n" + "=" * 60)
print("OPERATIONS SNIPPET TEST COMPLETE")
print("=" * 60)
print("\nNote: Agent-internal snippets (generate_response, tool registration)")
print("require a running agent context and cannot be unit-tested here.")
print("Those patterns are verified via integration tests.")
