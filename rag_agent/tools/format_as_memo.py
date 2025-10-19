"""
Tool for formatting conversation into a legal research memorandum.
"""

import logging
from google.adk.tools.tool_context import ToolContext
from google import genai

logger = logging.getLogger(__name__)


def format_as_memo(
    tool_context: ToolContext,
) -> dict:
    """
    Format the current conversation into a professional legal research memorandum.
    
    Args:
        tool_context (ToolContext): The tool context containing session information
    
    Returns:
        dict: The formatted legal research memo
    """
    try:
        # Get conversation history from session state
        session_state = tool_context.session.state if tool_context.session else {}
        conversation_history = session_state.get("conversation_history", [])
        
        if not conversation_history:
            return {
                "status": "error",
                "message": "No conversation history found to format. Please have a conversation first."
            }
        
        # Build conversation text
        conversation_text = ""
        for msg in conversation_history:
            role = msg.get("role", "")
            content = msg.get("content", "")
            if role == "user":
                conversation_text += f"Question: {content}\n\n"
            elif role == "model":
                conversation_text += f"Analysis: {content}\n\n"
        
        # Create prompt for formatting
        prompt = f"""You are a legal professional. Format the following conversation into a professional Legal Research Analysis.

Use this EXACT structure with these EXACT symbols:

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
LEGAL RESEARCH ANALYSIS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

QUERY: [User's main legal question]
DATE: [Today's date]

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📋 BRIEF ANSWER
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

[Direct answer in 2-3 sentences]

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📖 APPLICABLE LAW
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

**Section X - [Act Name]:**
[Explanation of the provision]

**Section Y - [Act Name]:**
[Explanation of the provision]

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
⚖️ RELEVANT PRECEDENTS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

**Case Name v. Case Name (Year) Citation**
→ Held: [Court's decision]
→ Relevance: [How it applies to this case]

**Case Name v. Case Name (Year) Citation**
→ Held: [Court's decision]
→ Relevance: [How it applies to this case]

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
💡 APPLICATION
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

[Apply the law and precedents to the user's specific facts]

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
✅ RECOMMENDED ACTIONS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

• [Action step 1]
• [Action step 2]
• [Action step 3]

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
⚠️ DISCLAIMER
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

This is legal research based on provided facts.
Verify citations. Consult qualified advocate.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Conversation to format:

{conversation_text}

Format this into the structure above. Use the EXACT symbols (━ for lines, 📋📖⚖️💡✅⚠️ for section icons). Include all case citations and statutory references mentioned. Make it professional and ready to copy-paste."""

        # Generate formatted memo using Gemini
        client = genai.Client()
        response = client.models.generate_content(
            model="gemini-2.0-flash",
            contents=prompt
        )
        
        formatted_memo = response.text.strip()
        
        return {
            "status": "success",
            "message": "Successfully formatted conversation as legal research analysis",
            "memo": formatted_memo
        }
    
    except Exception as e:
        logger.error(f"Error formatting memo: {str(e)}")
        return {
            "status": "error",
            "message": f"Failed to format analysis: {str(e)}"
        }
