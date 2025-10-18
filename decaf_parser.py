# decaf_parser.py
from decaf import tokenize  # Import the tokenizer from your decaf.py

class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0  # Current position in the token list

    def peek(self):
        """Look at the current token type without consuming it."""
        if self.pos < len(self.tokens):
            return self.tokens[self.pos][0]  # Return token type null
        return None

    def consume(self, expected_type):
        """Consume a token if it matches the expected type, otherwise raise an error."""
        if self.pos >= len(self.tokens):
            raise Exception(f"Syntax error at end of input, expected '{expected_type}'")
        token_type, token_value = self.tokens[self.pos]
        if token_type != expected_type:
            raise Exception(f"Syntax error at position {self.pos}, expected '{expected_type}', got '{token_type}' ('{token_value}')")
        self.pos += 1
        return token_value

    # Grammar Rules
    def program(self):
        """program: T_PACKAGE T_ID T_SEMICOLON declarations"""
        self.consume('T_PACKAGE')
        self.consume('T_ID')
        self.consume('T_SEMICOLON')
        self.declarations()
        if self.pos == len(self.tokens):
            print("Parsing successful!")
        else:
            raise Exception(f"Syntax error at position {self.pos}, unexpected token '{self.tokens[self.pos][0]}'")

    def declarations(self):
        """declarations: empty | declarations declaration"""
        while self.peek() == 'T_FUNC':
            self.declaration()

    def declaration(self):
        """declaration: function_decl"""
        self.function_decl()

    def function_decl(self):
        """function_decl: T_FUNC T_ID T_LPAREN params T_RPAREN return_type T_LCB block T_RCB"""
        self.consume('T_FUNC')
        self.consume('T_ID')
        self.consume('T_LPAREN')
        self.params()
        self.consume('T_RPAREN')
        self.return_type()
        self.consume('T_LCB')
        self.block()
        self.consume('T_RCB')

    def params(self):
        """params: empty | param_list"""
        if self.peek() in ['T_INTTYPE', 'T_BOOLTYPE']:
            self.param_list()

    def param_list(self):
        """param_list: param | param_list T_COMMA param"""
        self.param()
        while self.peek() == 'T_COMMA':
            self.consume('T_COMMA')
            self.param()

    def param(self):
        """param: type T_ID"""
        self.type()
        self.consume('T_ID')

    def return_type(self):
        """return_type: T_INTTYPE | T_VOID | T_BOOLTYPE"""
        if self.peek() not in ['T_INTTYPE', 'T_VOID', 'T_BOOLTYPE']:
            raise Exception(f"Syntax error at position {self.pos}, expected return type, got '{self.peek()}'")
        self.consume(self.peek())

    def type(self):
        """type: T_INTTYPE | T_BOOLTYPE"""
        if self.peek() not in ['T_INTTYPE', 'T_BOOLTYPE']:
            raise Exception(f"Syntax error at position {self.pos}, expected type, got '{self.peek()}'")
        self.consume(self.peek())

    def block(self):
        """block: empty | block statement"""
        while self.peek() in ['T_INTTYPE', 'T_BOOLTYPE', 'T_ID', 'T_IF', 'T_RETURN']:
            self.statement()

    def statement(self):
        """statement: var_decl T_SEMICOLON | assign_stmt T_SEMICOLON | if_stmt | T_RETURN expr T_SEMICOLON"""
        if self.peek() in ['T_INTTYPE', 'T_BOOLTYPE']:
            self.var_decl()
            self.consume('T_SEMICOLON')
        elif self.peek() == 'T_ID':
            self.assign_stmt()
            self.consume('T_SEMICOLON')
        elif self.peek() == 'T_IF':
            self.if_stmt()
        elif self.peek() == 'T_RETURN':
            self.consume('T_RETURN')
            self.expr()
            self.consume('T_SEMICOLON')
        else:
            raise Exception(f"Syntax error at position {self.pos}, unexpected token '{self.peek()}'")

    def var_decl(self):
        """var_decl: type T_ID T_ASSIGN expr"""
        self.type()
        self.consume('T_ID')
        self.consume('T_ASSIGN')
        self.expr()

    def assign_stmt(self):
        """assign_stmt: T_ID T_ASSIGN expr"""
        self.consume('T_ID')
        self.consume('T_ASSIGN')
        self.expr()

    def if_stmt(self):
        """if_stmt: T_IF T_LPAREN expr T_RPAREN T_LCB block T_RCB
                  | T_IF T_LPAREN expr T_RPAREN T_LCB block T_RCB T_ELSE T_LCB block T_RCB"""
        self.consume('T_IF')
        self.consume('T_LPAREN')
        self.expr()
        self.consume('T_RPAREN')
        self.consume('T_LCB')
        self.block()
        self.consume('T_RCB')
        if self.peek() == 'T_ELSE':
            self.consume('T_ELSE')
            self.consume('T_LCB')
            self.block()
            self.consume('T_RCB')

    # Expression handling with precedence
    def expr(self):
        """expr: term (T_OR term | T_AND term | T_EQ term | T_NEQ term | T_LT term
                       | T_LE term | T_GT term | T_GE term)*"""
        self.term()
        while self.peek() in ['T_OR', 'T_AND', 'T_EQ', 'T_NEQ', 'T_LT', 'T_LE', 'T_GT', 'T_GE']:
            self.consume(self.peek())
            self.term()

    def term(self):
        """term: factor (T_PLUS factor | T_MINUS factor)*"""
        self.factor()
        while self.peek() in ['T_PLUS', 'T_MINUS']:
            self.consume(self.peek())
            self.factor()

    def factor(self):
        """factor: primary (T_MULTIPLY primary | T_DIVIDE primary)*"""
        self.primary()
        while self.peek() in ['T_MULTIPLY', 'T_DIVIDE']:
            self.consume(self.peek())
            self.primary()

    def primary(self):
        """primary: T_INTLITERAL | T_ID | T_LPAREN expr T_RPAREN | T_NOT primary"""
        if self.peek() == 'T_INTLITERAL':
            self.consume('T_INTLITERAL')
        elif self.peek() == 'T_ID':
            self.consume('T_ID')
        elif self.peek() == 'T_LPAREN':
            self.consume('T_LPAREN')
            self.expr()
            self.consume('T_RPAREN')
        elif self.peek() == 'T_NOT':
            self.consume('T_NOT')
            self.primary()
        else:
            raise Exception(f"Syntax error at position {self.pos}, expected primary expression, got '{self.peek()}'")

def parse(input_string):
    tokens = tokenize(input_string)
    parser = Parser(tokens)
    try:
        parser.program()
    except Exception as e:
        print(str(e))

if __name__ == "__main__":
    # Test cases
    test_cases = [
        # Valid cases
        "package Test; func main() int { int x = 10; if (x > 5) { x = x - 1; } }",
        "package Cond; func test() int { int x = 7; if (x <= 10) { x = x + 1; } else { x = 0; } return x; }",
        "package Math; func calc() int { int x = (5 + 3) * 2; return x; }",
        # Invalid cases
        "package Test; func main() int { int x = 10 if (x > 5) { x = x - 1; } }",  # Missing semicolon
        "package Test; func main() int { int x = (5 + 3; return x; }"  # Unmatched parenthesis
    ]
    for i, test in enumerate(test_cases, 1):
        print(f"\nTest case {i}:")
        print(f"Input: {test}")
        parse(test)