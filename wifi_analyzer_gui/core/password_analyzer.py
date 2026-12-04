"""Password analyzer - educational tool to evaluate password strength."""

import re

def evaluate_password(password: str) -> dict:
    """Evaluate password strength and return feedback."""
    score = 0
    feedback = []
    
    # Length check
    if len(password) < 8:
        feedback.append("Too short (minimum 8 characters recommended).")
    elif len(password) >= 12:
        score += 2
        feedback.append("Good length (12+ characters).")
    else:
        score += 1
        
    # Complexity checks
    if re.search(r"[a-z]", password):
        score += 1
    else:
        feedback.append("Missing lowercase letters.")
        
    if re.search(r"[A-Z]", password):
        score += 1
    else:
        feedback.append("Missing uppercase letters.")
        
    if re.search(r"[0-9]", password):
        score += 1
    else:
        feedback.append("Missing numbers.")
        
    if re.search(r"[^a-zA-Z0-9]", password):
        score += 1
    else:
        feedback.append("Missing special characters.")
        
    # Common patterns
    common_patterns = ["123", "password", "qwerty", "admin", "wifi"]
    for pattern in common_patterns:
        if pattern in password.lower():
            score -= 2
            feedback.append(f"Contains common pattern '{pattern}'.")
            
    # Final rating
    score = max(0, min(6, score))
    
    if score <= 2:
        rating = "Weak"
        color = "#FF3C5A" # Red
        time_to_crack = "Seconds to minutes"
    elif score <= 4:
        rating = "Moderate"
        color = "#FF8C00" # Orange
        time_to_crack = "Hours to days"
    else:
        rating = "Strong"
        color = "#00FF9C" # Green
        time_to_crack = "Years to centuries"
        
    return {
        "score": score,
        "max_score": 6,
        "rating": rating,
        "color": color,
        "time_to_crack": time_to_crack,
        "feedback": feedback if feedback else ["Password looks strong!"]
    }
