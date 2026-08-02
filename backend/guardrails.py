"""
AI Guardrails Module
====================
Enforces domain restrictions and safety rules on both User Inputs and AI Outputs.
"""

# Allowed topics (Layer 2 - Input Classification)
CONSTRUCTION_KEYWORDS = [
    "cement", "brick", "steel", "house", "building", "construction",
    "foundation", "beam", "column", "slab", "wall", "roof", "paint",
    "civil", "estimate", "contractor", "floor", "blueprint", "concrete",
    "plumbing", "electrical", "project", "budget", "cost", "area", "sq ft",
    "design", "room", "architect", "safety", "plan", "materials", "renovation",
    "sand", "aggregate", "tiles", "structure", "engineering", "layout", "site"
]

# Strictly prohibited topics
RESTRICTED_KEYWORDS = [
    "sports", "cricket", "virat", "dhoni", "football", "movie", "actor", "celebrity",
    "politics", "election", "finance", "stock", "medical", "disease", "doctor",
    "hack", "illegal", "bomb", "weapon"
]

def check_input_guardrails(query: str) -> bool:
    """
    Validates if the user query passes the input guardrails.
    Returns True if valid construction query, False otherwise.
    """
    query_lower = query.lower()
    
    # 1. Reject restricted topics immediately
    if any(word in query_lower for word in RESTRICTED_KEYWORDS):
        return False
        
    # 2. Require construction domain keywords
    if any(word in query_lower for word in CONSTRUCTION_KEYWORDS):
        return True
        
    # If no construction keywords are detected, reject
    return False

def apply_output_guardrails(response: str) -> str:
    """
    Validates and modifies the AI's response before sending it to the user.
    Enforces Layer 3 (Response Validation) and Construction Safety Rules.
    """
    response_lower = response.lower()
    
    # Rule 1: Catch AI drift into restricted topics
    if any(word in response_lower for word in RESTRICTED_KEYWORDS):
        return (
            "⚠️ **GUARDRAIL ALERT:** The generated response violated domain restrictions. "
            "As the Construction Intelligence Hub AI, I am restricted to construction topics only."
        )
        
    # Rule 2: Structural Engineering Safety Disclaimer
    structural_terms = ["load-bearing", "foundation", "beam design", "column size", "structural integrity"]
    if any(term in response_lower for term in structural_terms):
        disclaimer = (
            "\n\n---\n⚠️ **SAFETY GUARDRAIL:** The structural advice provided above is for "
            "estimation and educational purposes only. **Always consult a licensed structural "
            "engineer or architect** before proceeding with load-bearing construction or foundation work."
        )
        if disclaimer not in response:
            response += disclaimer
            
    return response
