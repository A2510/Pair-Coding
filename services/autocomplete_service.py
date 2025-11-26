import re
from typing import List, Dict


class AutocompleteService:
    """
    Mock AI autocomplete service
    Provides simple rule-based suggestions based on code patterns
    """
    
    # Common Python patterns and their completions
    PATTERNS: List[Dict[str, str]] = [
        # Function definitions
        {"pattern": r"def\s+\w+\s*\([^)]*\)\s*:\s*$", "suggestion": "\n    pass"},
        {"pattern": r"def\s+\w+\s*\([^)]*$", "suggestion": "):"},
        
        # Class definitions
        {"pattern": r"class\s+\w+\s*:\s*$", "suggestion": "\n    def __init__(self):"},
        {"pattern": r"class\s+\w+\s*\([^)]*\)\s*:\s*$", "suggestion": "\n    def __init__(self):"},
        
        # Control structures
        {"pattern": r"if\s+.+:\s*$", "suggestion": "\n    "},
        {"pattern": r"for\s+\w+\s+in\s+.+:\s*$", "suggestion": "\n    "},
        {"pattern": r"while\s+.+:\s*$", "suggestion": "\n    "},
        {"pattern": r"else:\s*$", "suggestion": "\n    "},
        {"pattern": r"elif\s+.+:\s*$", "suggestion": "\n    "},
        {"pattern": r"try:\s*$", "suggestion": "\n    "},
        {"pattern": r"except\s*.*:\s*$", "suggestion": "\n    pass"},
        {"pattern": r"finally:\s*$", "suggestion": "\n    "},
        
        # Common imports
        {"pattern": r"import\s+$", "suggestion": "os"},
        {"pattern": r"from\s+\w+\s+import\s+$", "suggestion": "*"},
        
        # Print statements
        {"pattern": r"print\($", "suggestion": "'')"},
        
        # List/Dict comprehensions
        {"pattern": r"\[.*for\s+\w+\s+in\s+$", "suggestion": "range()]"},
        
        # Common methods
        {"pattern": r"\.append\($", "suggestion": ")"},
        {"pattern": r"\.join\($", "suggestion": ")"},
        {"pattern": r"\.split\($", "suggestion": ")"},
        {"pattern": r"\.format\($", "suggestion": ")"},
    ]
    
    # Language-specific keywords
    KEYWORDS = {
        "python": [
            "def", "class", "if", "else", "elif", "for", "while", "try", "except",
            "import", "from", "return", "pass", "break", "continue", "with", "as",
            "lambda", "yield", "async", "await", "raise", "assert", "global", "nonlocal"
        ],
        "javascript": [
            "function", "const", "let", "var", "if", "else", "for", "while", "try", "catch",
            "import", "export", "return", "break", "continue", "async", "await", "class"
        ],
        "typescript": [
            "function", "const", "let", "var", "if", "else", "for", "while", "try", "catch",
            "import", "export", "return", "break", "continue", "async", "await", "class",
            "interface", "type", "enum"
        ]
    }
    
    @staticmethod
    def get_autocomplete_suggestion(code: str, cursor_position: int, language: str = "python") -> str:
        """
        Generate a mocked autocomplete suggestion based on the current code
        
        Args:
            code: The current code in the editor
            cursor_position: The current cursor position
            language: The programming language
            
        Returns:
            A suggestion string
        """
        # Get the code up to the cursor
        code_before_cursor = code[:cursor_position]
        
        # Get the last line before cursor
        lines = code_before_cursor.split('\n')
        current_line = lines[-1] if lines else ""
        
        # Check for pattern matches
        for pattern_dict in AutocompleteService.PATTERNS:
            pattern = pattern_dict["pattern"]
            suggestion = pattern_dict["suggestion"]
            
            if re.search(pattern, code_before_cursor):
                return suggestion
        
        # Check for incomplete keywords
        current_word = current_line.strip().split()[-1] if current_line.strip() else ""
        
        if current_word and language in AutocompleteService.KEYWORDS:
            keywords = AutocompleteService.KEYWORDS[language]
            # Find matching keywords
            matches = [kw for kw in keywords if kw.startswith(current_word) and kw != current_word]
            if matches:
                # Return the first match, completing the current word
                return matches[0][len(current_word):]
        
        # Default suggestions based on context
        if current_line.strip().endswith(':'):
            return "\n    "
        
        if current_line.strip().startswith('def ') and '(' in current_line and ')' not in current_line:
            return "):"
        
        if current_line.strip().startswith('class ') and ':' not in current_line:
            return ":"
        
        # Generic fallback suggestions
        fallbacks = [
            "pass",
            "# TODO: implement this",
            "return",
            "self.",
        ]
        
        # Return a context-aware fallback
        indent = len(current_line) - len(current_line.lstrip())
        if indent > 0:
            return fallbacks[0]
        
        return "# Start coding here"
