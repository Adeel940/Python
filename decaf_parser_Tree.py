# decaf_parser.py
from decaf import tokenize  # Import the tokenizer from your decaf.py

class Node:
    def __init__(self, type, value=None, children=None):
        self.type = type
        self.value = value  # Token value (e.g., 'int', 'x', '10') or None for non-terminals
        self.children = children or []  # List of child nodes

    def __str__(self, level=0):
        """Pretty-print the parse tree with indentation."""
        indent = "  " * level
        result = f"{indent}{self.type}"
        if self.value:
            result += f" ({self.value})"
        for child in self.children:
            result += "\n" + child.__str__(level + 1)
        return result

class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0  # Current position in the token list

    def peek(self):
        """Look at the current token type without consuming it."""
        if self.pos < len(self.tokens):
            return self.tokens[self.pos][0]  # Return token type
        return None

    def consume(self, expected_type):
        """Consume a token if it matches the expected type, otherwise raise an error."""
        if self.pos >= len(self.tokens):
            raise Exception(f"Syntax error at end of input, expected '{expected_type}'")
        token_type, token_value = self.tokens[self.pos]
        if token_type != expected_type:
            raise Exception(f"Syntax error at position {self.pos}, expected '{expected_type}', got '{token_type}' ('{token_value}')")
        self.pos += 1
        return token_type, token_value  # Return both type and value for tree construction

    # Grammar Rules with Parse Tree Construction
    def program(self):
        """program: T_PACKAGE T_ID T_SEMICOLON declarations"""
        _, package_val = self.consume('T_PACKAGE')
        _, id_val = self.consume('T_ID')
        self.consume('T_SEMICOLON')
        decls = self.declarations()
        if self.pos != len(self.tokens):
            raise Exception(f"Syntax error at position {self.pos}, unexpected token '{self.tokens[self.pos][0]}'")
        
        # Build and print the parse tree
        tree = Node("Program", children=[
            Node("T_PACKAGE", package_val),
            Node("T_ID", id_val),
            Node("T_SEMICOLON", ";"),
            decls
        ])
        print("Parsing successful!")
        print("Parse Tree:")
        print(tree)

    def declarations(self):
        """declarations: empty | declarations declaration"""
        children = []
        while self.peek() == 'T_FUNC':
            children.append(self.declaration())
        return Node("Declarations", children=children)

    def declaration(self):
        """declaration: function_decl"""
        return Node("Declaration", children=[self.function_decl()])

    def function_decl(self):
        """function_decl: T_FUNC T_ID T_LPAREN params T_RPAREN return_type T_LCB block T_RCB"""
        _, func_val = self.consume('T_FUNC')
        _, id_val = self.consume('T_ID')
        self.consume('T_LPAREN')
        params_node = self.params()
        self.consume('T_RPAREN')
        return_type_node = self.return_type()
        self.consume('T_LCB')
        block_node = self.block()
        _, rcb_val = self.consume('T_RCB')
        return Node("FunctionDecl", children=[
            Node("T_FUNC", func_val),
            Node("T_ID", id_val),
            Node("T_LPAREN", "("),
            params_node,
            Node("T_RPAREN", ")"),
            return_type_node,
            Node("T_LCB", "{"),
            block_node,
            Node("T_RCB", rcb_val)
        ])

    def params(self):
        """params: empty | param_list"""
        if self.peek() in ['T_INTTYPE', 'T_BOOLTYPE']:
            return self.param_list()
        return Node("Params")  # Empty params

    def param_list(self):
        """param_list: param | param_list T_COMMA param"""
        children = [self.param()]
        while self.peek() == 'T_COMMA':
            _, comma_val = self.consume('T_COMMA')
            children.append(Node("T_COMMA", comma_val))
            children.append(self.param())
        return Node("ParamList", children=children)

    def param(self):
        """param: type T_ID"""
        type_node = self.type()
        _, id_val = self.consume('T_ID')
        return Node("Param", children=[
            type_node,
            Node("T_ID", id_val)
        ])

    def return_type(self):
        """return_type: T_INTTYPE | T_VOID | T_BOOLTYPE"""
        if self.peek() not in ['T_INTTYPE', 'T_VOID', 'T_BOOLTYPE']:
            raise Exception(f"Syntax error at position {self.pos}, expected return type, got '{self.peek()}'")
        token_type, token_value = self.consume(self.peek())
        return Node(token_type, token_value)

    def type(self):
        """type: T_INTTYPE | T_BOOLTYPE"""
        if self.peek() not in ['T_INTTYPE', 'T_BOOLTYPE']:
            raise Exception(f"Syntax error at position {self.pos}, expected type, got '{self.peek()}'")
        token_type, token_value = self.consume(self.peek())
        return Node(token_type, token_value)

    def block(self):
        """block: empty | block statement"""
        children = []
        while self.peek() in ['T_INTTYPE', 'T_BOOLTYPE', 'T_ID', 'T_IF', 'T_RETURN', 'T_LCB']:
            children.append(self.statement())
        return Node("Block", children=children)

    def statement(self):
        """statement: var_decl T_SEMICOLON | assign_stmt T_SEMICOLON | if_stmt | T_RETURN expr T_SEMICOLON | T_LCB block T_RCB"""
        # Updated to support nested blocks as statements
        # This fixes parsing of test case: "package Empty; func main() int { {} return 0; }"
        if self.peek() in ['T_INTTYPE', 'T_BOOLTYPE']:
            var_decl_node = self.var_decl()
            _, semi_val = self.consume('T_SEMICOLON')
            return Node("Statement", children=[var_decl_node, Node("T_SEMICOLON", semi_val)])
        elif self.peek() == 'T_ID':
            assign_node = self.assign_stmt()
            _, semi_val = self.consume('T_SEMICOLON')
            return Node("Statement", children=[assign_node, Node("T_SEMICOLON", semi_val)])
        elif self.peek() == 'T_IF':
            return Node("Statement", children=[self.if_stmt()])
        elif self.peek() == 'T_RETURN':
            _, return_val = self.consume('T_RETURN')
            expr_node = self.expr()
            _, semi_val = self.consume('T_SEMICOLON')
            return Node("Statement", children=[
                Node("T_RETURN", return_val),
                expr_node,
                Node("T_SEMICOLON", semi_val)
            ])
        elif self.peek() == 'T_LCB':
            _, lcb_val = self.consume('T_LCB')
            block_node = self.block()
            _, rcb_val = self.consume('T_RCB')
            return Node("Statement", children=[
                Node("T_LCB", lcb_val),
                block_node,
                Node("T_RCB", rcb_val)
            ])
        else:
            raise Exception(f"Syntax error at position {self.pos}, unexpected token '{self.peek()}'")

    def var_decl(self):
        """var_decl: type T_ID T_ASSIGN expr"""
        type_node = self.type()
        _, id_val = self.consume('T_ID')
        _, assign_val = self.consume('T_ASSIGN')
        expr_node = self.expr()
        return Node("VarDecl", children=[
            type_node,
            Node("T_ID", id_val),
            Node("T_ASSIGN", assign_val),
            expr_node
        ])

    def assign_stmt(self):
        """assign_stmt: T_ID T_ASSIGN expr"""
        _, id_val = self.consume('T_ID')
        _, assign_val = self.consume('T_ASSIGN')
        expr_node = self.expr()
        return Node("AssignStmt", children=[
            Node("T_ID", id_val),
            Node("T_ASSIGN", assign_val),
            expr_node
        ])

    def if_stmt(self):
        """if_stmt: T_IF T_LPAREN expr T_RPAREN T_LCB block T_RCB
                  | T_IF T_LPAREN expr T_RPAREN T_LCB block T_RCB T_ELSE T_LCB block T_RCB"""
        _, if_val = self.consume('T_IF')
        _, lparen_val = self.consume('T_LPAREN')
        expr_node = self.expr()
        _, rparen_val = self.consume('T_RPAREN')
        _, lcb_val = self.consume('T_LCB')
        block_node = self.block()
        _, rcb_val = self.consume('T_RCB')
        children = [
            Node("T_IF", if_val),
            Node("T_LPAREN", lparen_val),
            expr_node,
            Node("T_RPAREN", rparen_val),
            Node("T_LCB", lcb_val),
            block_node,
            Node("T_RCB", rcb_val)
        ]
        if self.peek() == 'T_ELSE':
            _, else_val = self.consume('T_ELSE')
            _, lcb_val2 = self.consume('T_LCB')
            else_block_node = self.block()
            _, rcb_val2 = self.consume('T_RCB')
            children.extend([
                Node("T_ELSE", else_val),
                Node("T_LCB", lcb_val2),
                else_block_node,
                Node("T_RCB", rcb_val2)
            ])
        return Node("IfStmt", children=children)

    # Expression handling with precedence
    def expr(self):
        """expr: term (T_OR term | T_AND term | T_EQ term | T_NEQ term | T_LT term
                       | T_LE term | T_GT term | T_GE term)*"""
        left = self.term()
        while self.peek() in ['T_OR', 'T_AND', 'T_EQ', 'T_NEQ', 'T_LT', 'T_LE', 'T_GT', 'T_GE']:
            _, op_val = self.consume(self.peek())
            right = self.term()
            left = Node("BinaryExpr", op_val, [left, right])
        return left

    def term(self):
        """term: factor (T_PLUS factor | T_MINUS factor)*"""
        left = self.factor()
        while self.peek() in ['T_PLUS', 'T_MINUS']:
            _, op_val = self.consume(self.peek())
            right = self.factor()
            left = Node("BinaryExpr", op_val, [left, right])
        return left

    def factor(self):
        """factor: primary (T_MULTIPLY primary | T_DIVIDE primary)*"""
        left = self.primary()
        while self.peek() in ['T_MULTIPLY', 'T_DIVIDE']:
            _, op_val = self.consume(self.peek())
            right = self.primary()
            left = Node("BinaryExpr", op_val, [left, right])
        return left

    def primary(self):
        """primary: T_INTLITERAL | T_ID | T_LPAREN expr T_RPAREN | T_NOT primary"""
        # Updated to support T_TRUE and T_FALSE for boolean literals
        # This fixes parsing of test case: "package Cond; func test() boolean { boolean b = true; if (b) { b = false; } return b; }"
        if self.peek() == 'T_INTLITERAL':
            _, val = self.consume('T_INTLITERAL')
            return Node("T_INTLITERAL", val)
        elif self.peek() == 'T_TRUE':
            _, val = self.consume('T_TRUE')
            return Node("T_TRUE", val)
        elif self.peek() == 'T_FALSE':
            _, val = self.consume('T_FALSE')
            return Node("T_FALSE", val)
        elif self.peek() == 'T_ID':
            _, val = self.consume('T_ID')
            return Node("T_ID", val)
        elif self.peek() == 'T_LPAREN':
            _, lparen_val = self.consume('T_LPAREN')
            expr_node = self.expr()
            _, rparen_val = self.consume('T_RPAREN')
            return Node("ParenExpr", children=[
                Node("T_LPAREN", lparen_val),
                expr_node,
                Node("T_RPAREN", rparen_val)
            ])
        elif self.peek() == 'T_NOT':
            _, not_val = self.consume('T_NOT')
            primary_node = self.primary()
            return Node("UnaryExpr", not_val, [primary_node])
        else:
            raise Exception(f"Syntax error at position {self.pos}, expected primary expression, got '{self.peek()}'")

def parse(input_string):
    tokens = tokenize(input_string)
    parser = Parser(tokens)
    try:
        parser.program()
    except Exception as e:
        print(str(e))

# if __name__ == "__main__":
#     # Test cases
#     test_cases = [
#         # Valid cases
#         "package Test; func main() int { int x = 10; if (x > 5) { x = x - 1; } }",
#         "package Cond; func test() int { int x = 7; if (x <= 10) { x = x + 1; } else { x = 0; } return x; }",
#         "package Math; func calc() int { int x = (5 + 3) * 2; return x; }",
#         """
#     package Test;
#     /* This is a multiline
#        comment */
#     func main() int {
#         int x = 10; // Single-line comment
#         if (x > 5) {
#             x = x - 1;
#         }
#     }
#     """,
#         "package Cond; func test() boolean { boolean b = true; if (b) { b = false; } return b; }",
#         # Invalid cases
#         "package Test; func main() int { int x = 10 if (x > 5) { x = x - 1; } }",  # Missing semicolon
#         "package Test; func main() int { int x = (5 + 3; return x; }"  # Unmatched parenthesis
#     ]
#     for i, test in enumerate(test_cases, 1):
#         print(f"\nTest case {i}:")
#         print(f"Input: {test}")
#         parse(test)


if __name__ == "__main__":
    # Test cases
    test_cases = [
    #     # Valid cases
    #     "package Test; func main() int { int x = 10; if (x > 5) { x = x - 1; } }",
    #     "package Cond; func test() int { int x = 7; if (x <= 10) { x = x + 1; } else { x = 0; } return x; }",
    #     "package Math; func calc() int { int x = (5 + 3) * 2; return x; }",
    #     """
    # package Test;
    # /* This is a multiline
    #    comment */
    # func main() int {
    #     int x = 10; // Single-line comment
    #     if (x > 5) {
    #         x = x - 1;
    #     }
    # }
    # """,
    #     "package Cond; func test() boolean { boolean b = true; if (b) { b = false; } return b; }",
    #     # Invalid cases
    #     "package Test; func main() int { int x = 10 if (x > 5) { x = x - 1; } }",  # Missing semicolon
    #     "package Test; func main() int { int x = (5 + 3; return x; }"  # Unmatched parenthesis



    # # Additional Valid Cases
    # "package Logic; func test() boolean { boolean b = false; if (!b) { b = true; } return b; }",  # Test T_NOT operator
    # "package Ops; func compute() int { int x = 5; x = (x + 3) * (10 - 2); return x; }",  # Test nested arithmetic expressions
    # "package Compare; func check() boolean { int x = 5; return x != 3; }",  # Test T_NEQ operator
    # "package AndOr; func logic() boolean { boolean a = true; boolean b = false; return a && !b; }",  # Test T_AND and T_NOT
    # "package Empty; func main() int { {} return 0; }",  # - Test empty block and simple return
    # "package NestedIf; func test() int { int x = 10; if (x > 5) { if (x < 15) { x = x - 1; } } return x; }",  # Test nested if statements
    # "package Params; func add(int a, int b) int { return a + b; }",  # Test function with parameters
    # "package NoInit; func test() int { int x; x = 42; return x; }",  # - Test variable declaration without initializer
    # """
    # package Comments;
    # // Single-line comment
    # /* Multiline
    #    comment */
    # func main() int { /* Inline */ int x = 10; // End-of-line
    #     return x;
    # }
    # """,  # Test various comment placements
    # "package Complex; func test() boolean { boolean b = true; if (b || false) { b = !b && true; } return b; }",  # Test T_OR, T_AND, T_NOT combinations

    # # Additional Invalid Cases
    # "package Error; func main() int { int x = 10; x = x + ; }",  # Missing operand after operator
    # "package Error; func main() int { int x = 10; if (x > 5) { x = x - 1; }",  # Missing closing brace
    # "package Error; func main() int { boolean b = 42; }",  # Invalid initializer type (int for boolean)
    # "package Error; func main() int { int x = 10; return x }",  # Missing semicolon after return
    # "package Error; func main() int { if (x > 5) { x = 1; } }",  # Undeclared variable x
    # "package Error; func main() int { int x = (5 * 3; return x; }",  # Unclosed parenthesis in expression
    # "package Error; func main() int { /* Unterminated comment }",  # Unterminated multiline comment
    # "package Error; func main() int { int x = 10; x = x * * 2; }",  # Invalid double operator
    # "package Error; func main() boolean { return 42; }",  # Return type mismatch (int for boolean)
    # "package Error; func main() int { int x = 10; if (x) { x = 1; } }",  # Non-boolean if condition


    # Additional Valid Cases
            """ 
        package ComplexExpr;
        func compute(int a, int b) int {
            int result = (a + b) * (a - b);
            boolean flag = result > 0 && a != b;
            if (flag) {
                return result;
            }
            return 0;
        }
        """,
    "package Logic; func test() boolean { boolean b = false; if (!b) { b = true; } return b; }",  # Test T_NOT operator in if condition
    "package Ops; func compute() int { int x = 5; x = (x + 3) * (10 - 2); return x; }",  # Test nested arithmetic expressions with parentheses
    "package Empty; func main() int { {} return 0; }",  # -- Test empty block and simple integer return
    "package NestedIf; func test() int { int x = 10; if (x > 5) { if (x < 15) { x = x - 1; } } return x; }",  # Test nested if statements
    "package Params; func add(int a, int b) int { return a + b; }",  # Test function with multiple parameters
    """
    package Comments;
    // Single-line comment
    /* Multiline
       comment */
    func main() int { /* Inline */ int x = 10; // End-of-line
        return x;
    }
    """,  # Test various comment placements (single-line, multiline, inline)
    "package LogicOps; func test() boolean { boolean a = true; boolean b = false; if (a && !b) { return true; } return false; }",  # Test T_AND and T_NOT in condition
    "package OrTest; func test() boolean { boolean b = false; if (b || true) { b = true; } return b; }",  # Test T_OR operator
    "package Minimal; func main() void { }",  # Test void function with empty body
    "package ParenExpr; func test() int { int x = ((5 + 3) * 2); return x; }",  # Test deeply nested parentheses in expression

    # Additional Invalid Cases
    "package Error; func main() int { int x = 10; x = x + ; }",  # Missing operand after operator
    "package Error; func main() int { int x = 10; if (x > 5) { x = x - 1; }",  # Missing closing brace
    "package Error; func main() int { int x = 10; return x }",  # Missing semicolon after return
    "package Error; func main() int { int x = (5 * 3; return x; }",  # Unclosed parenthesis in expression
    "package Error; func main() int { /* Unterminated comment }",  # Unterminated multiline comment
    "package Error; func main() int { int x = 10; x = x * * 2; }",  # Invalid double operator
    "package Error; func main() int { if (x > 5 { x = 1; } }",  # Missing parenthesis in if condition
    "package Error; func main() int { int x = 10; if (x > 5) x = 1; }",  # Missing braces around if body
    "package Error; func main() int { int x = ; }",  # Missing expression in variable initialization
    "package Error; func main() int { int x = 10; x = x + 5 }",  # Missing semicolon after assignment
    ]
    for i, test in enumerate(test_cases, 1):
        print(f"\nTest case {i}:")
        print(f"Input: {test}")
        parse(test)