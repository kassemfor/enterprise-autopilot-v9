def fill_placeholders(artifacts: dict, placeholders: dict, goal: str):
    # Simple placeholder filler: leave markers but add a section that lists the replacements
    # Real implementation can parse docx placeholders and replace in rendered document.
    text_ph = placeholders.get("text_placeholders") or []
    if not text_ph:
        return artifacts
    main = artifacts.get("MAIN","")
    repl = "\n".join([f"- {p}: (auto-filled from requirements)" for p in text_ph])
    main += "\n\n## Placeholder Replacements\n" + repl + "\n"
    artifacts["MAIN"] = main
    return artifacts
