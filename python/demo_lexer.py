import re

source_code = """
ROLE StandardUser {
    CAN post_photo
}
ROLE Admin INHERITS StandardUser {
    CAN ban_user
}
"""

token_patterns = [
    ('KEYWORD_ROLE', r'ROLE'),
    ('KEYWORD_INHERITS', r'INHERITS'),
    ('KEYWORD_CAN', r'CAN'),
    ('LBRACE', r'\{'),
    ('RBRACE', r'\}'),
    ('IDENTIFIER', r'[a-zA-Z_][a-zA-Z0-9_]*'),
    ('WHITESPACE', r'\s+'),
]

def analyze_code(code):
    print(f"{'TOKEN TYPE':<25} | {'VALUE':<20}")
    print("-" * 50)
    
    pos = 0
    while pos < len(code):
        match = None
        for token_type, pattern in token_patterns:
            regex = re.compile(pattern)
            match = regex.match(code, pos)
            if match:
                text = match.group(0)
                if token_type != 'WHITESPACE': 
                    print(f"{token_type:<25} | {text:<20}")
                pos = match.end(0)
                break
        if not match:
            pos += 1

if __name__ == "__main__":
    print("--- RBAC COMPILER: PRELIMINARY LEXER DEMO ---")
    print("Input Source: Instagram Internal Policy\n")
    analyze_code(source_code)
    print("\n[SUCCESS] Lexical Analysis Complete. Tokens generated.")