import re

def tokenize(input_string):
    tokens = [
        (r'/\*.*?\*/', 'T_MULTILINE_COMMENT'),  # Multiline comment (non-greedy, with DOTALL)
        (r'//[^\n]*', 'T_COMMENT'),             # Single-line comment (explicitly exclude newline)
        (r'\bpackage\b', 'T_PACKAGE'),
        (r'\bfunc\b', 'T_FUNC'),
        (r'\bint\b', 'T_INTTYPE'),
        (r'\bvoid\b', 'T_VOID'),
        (r'\bboolean\b', 'T_BOOLTYPE'),
        (r'\bif\b', 'T_IF'),
        (r'\belse\b', 'T_ELSE'),
        (r'\bwhile\b', 'T_WHILE'),
        (r'\bfor\b', 'T_FOR'),
        (r'\breturn\b', 'T_RETURN'),
        (r'\bbreak\b', 'T_BREAK'),
        (r'\bcontinue\b', 'T_CONTINUE'),
        (r'\bclass\b', 'T_CLASS'),
        (r'\bextends\b', 'T_EXTENDS'),
        (r'\bnew\b', 'T_NEW'),
        (r'\btrue\b', 'T_TRUE'),
        (r'\bfalse\b', 'T_FALSE'),
        (r'[0-9]+', 'T_INTLITERAL'),
        (r'"(\\.|[^"])*"', 'T_STRINGLITERAL'),
        (r'[a-zA-Z_][a-zA-Z0-9_]*', 'T_ID'),
        (r'\{', 'T_LCB'),
        (r'\}', 'T_RCB'),
        (r'\(', 'T_LPAREN'),
        (r'\)', 'T_RPAREN'),
        (r'\[', 'T_LBRACKET'),
        (r'\]', 'T_RBRACKET'),
        (r';', 'T_SEMICOLON'),
        (r',', 'T_COMMA'),
        (r'\.', 'T_DOT'),
        (r':', 'T_COLON'),
        (r'==', 'T_EQ'),        # Moved up
        (r'!=', 'T_NEQ'),       # Moved up
        (r'<=', 'T_LE'),        # Moved up
        (r'>=', 'T_GE'),        # Moved up
        (r'\+', 'T_PLUS'),
        (r'-', 'T_MINUS'),
        (r'\*', 'T_MULTIPLY'),
        (r'/', 'T_DIVIDE'),
        (r'<', 'T_LT'),         # After <=
        (r'>', 'T_GT'),         # After >=
        (r'=', 'T_ASSIGN'),     # After ==, !=
        (r'&&', 'T_AND'),
        (r'\|\|', 'T_OR'),
        (r'!', 'T_NOT'),
        (r'[ \t]+', 'T_WHITESPACE'),  # Spaces and tabs only
        (r'\n', None),                # Ignore newlines okay
        (r'.', 'T_UNKNOWN')
    ]

    token_list = []
    position = 0
    while position < len(input_string):
        for pattern, token_type in tokens:
            regex = re.compile(pattern, re.DOTALL)  # Enable DOTALL for multiline comments
            match = regex.match(input_string, position)
            if match:
                value = match.group(0)
                if token_type and token_type not in ['T_WHITESPACE', 'T_COMMENT', 'T_MULTILINE_COMMENT']:
                    token_list.append((token_type, value))
                position = match.end()
                break
        else:
            print(f"ERROR: Unexpected character '{input_string[position]}' at position {position}")
            position += 1
    return token_list

if __name__ == "__main__":
    sample = """
    package Test;
    /* This is a multiline
       comment */
    func main() int {
        int x = 10; // Single-line comment
        if (x > 5) {
            x = x - 1;
        }
    }
    """
    tokens = tokenize(sample)
    for token in tokens:
        print(token)