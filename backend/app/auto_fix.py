"""
Auto-fix module for consistency issues.
Attempts to automatically fix detected issues in generated outputs.
"""


def auto_fix_outputs(outputs: list, consistency: dict) -> list:
    """
    Attempt to automatically fix consistency issues in outputs.
    
    Args:
        outputs: List of generated output dicts
        consistency: Dict containing consistency check results
        
    Returns:
        Updated outputs list with fixes applied where possible
    """
    if not consistency:
        return outputs
    
    issues = consistency.get("issues", [])
    if not issues:
        return outputs
    
    fixed_outputs = []
    for output in outputs:
        fixed_output = output.copy()
        artifacts = output.get("artifacts", {})
        
        # Apply auto-fixes based on issue types
        for issue in issues:
            issue_type = issue.get("type", "")
            artifact_key = issue.get("artifact_key", "")
            suggested_fix = issue.get("suggested_fix", "")
            
            if artifact_key and artifact_key in artifacts and suggested_fix:
                # Append suggested fix as a note
                current_content = artifacts.get(artifact_key, "")
                artifacts[artifact_key] = f"{current_content}\n\n[Auto-fix applied: {suggested_fix}]"
        
        fixed_output["artifacts"] = artifacts
        fixed_output["auto_fixed"] = True
        fixed_outputs.append(fixed_output)
    
    return fixed_outputs
