import ply.lex as lex
import ply.yacc as yacc


from anytree import Node, RenderTree  


# PART 1: AST NODES (Visual Edition)

class ASTNode:
    def to_tree(self):
        """Converts this node into a visual anytree Node"""
        return Node("GenericASTNode")

class ProgramNode(ASTNode):
    def __init__(self, statements):
        self.statements = statements

    def to_tree(self):
        root = Node("PROGRAM_ROOT")
        for stmt in self.statements:
            # Attach every statement as a child of Root
            child_node = stmt.to_tree()
            child_node.parent = root
        return root

class RoleNode(ASTNode):
    def __init__(self, name, parent, permissions, line_no):
        self.name = name
        self.parent_role = parent
        self.permissions = permissions
        self.line_no = line_no

    def to_tree(self):
        # Create the Role Node
        label = f"ROLE: {self.name}"
        if self.parent_role:
            label += f" (Inherits {self.parent_role})"
        
        node = Node(label)
        
        # Add Permissions as children
        for p in self.permissions:
            Node(f"CAN {p}", parent=node)
        return node

class UserNode(ASTNode):
    def __init__(self, name, roles, line_no):
        self.name = name
        self.roles = roles
        self.line_no = line_no

    def to_tree(self):
        node = Node(f"USER: {self.name}")
        for r in self.roles:
            Node(f"ASSIGN {r}", parent=node)
        return node

class SoDNode(ASTNode):
    def __init__(self, conflicts, line_no):
        self.conflicts = list(conflicts) # Convert set to list for printing
        self.line_no = line_no

    def to_tree(self):
        node = Node("SOD_CONSTRAINT")
        for c in self.conflicts:
            Node(f"CONFLICT: {c}", parent=node)
        return node


# PART 2: LEXER & PARSER

class RBACParser:
    def __init__(self):
        self.lexer = lex.lex(module=self)
        self.parser = yacc.yacc(module=self)
        self.errors = []

    tokens = ('ROLE', 'INHERITS', 'CAN', 'USER', 'ASSIGN', 'SOD', 
              'LBRACE', 'RBRACE', 'COMMA', 'ID')

    t_LBRACE = r'\{'
    t_RBRACE = r'\}'
    t_COMMA  = r','
    t_ignore = ' \t'

    reserved = {
        'ROLE': 'ROLE', 'INHERITS': 'INHERITS', 'CAN': 'CAN',
        'USER': 'USER', 'ASSIGN': 'ASSIGN', 'SOD_CONSTRAINT': 'SOD'
    }

    def t_ID(self, t):
        r'[a-zA-Z_][a-zA-Z0-9_]*'
        t.type = self.reserved.get(t.value, 'ID')
        return t

    def t_newline(self, t):
        r'\n+'
        t.lexer.lineno += len(t.value)

    def t_error(self, t):
        self.errors.append(f"Lexer Error: Illegal character '{t.value[0]}' line {t.lineno}")
        t.lexer.skip(1)

    def p_program(self, p):
        '''program : statements'''
        p[0] = ProgramNode(p[1])

    def p_statements(self, p):
        '''statements : statement statements
                      | statement'''
        if len(p) == 3: p[0] = [p[1]] + p[2]
        else: p[0] = [p[1]]

    def p_statement_role(self, p):
        '''statement : ROLE ID LBRACE permissions RBRACE
                     | ROLE ID INHERITS ID LBRACE permissions RBRACE'''
        if p[3] == '{':
            p[0] = RoleNode(p[2], None, p[4], p.lineno(1))
        else:
            p[0] = RoleNode(p[2], p[4], p[6], p.lineno(1))

    def p_statement_user(self, p):
        '''statement : USER ID LBRACE assignments RBRACE'''
        p[0] = UserNode(p[2], p[4], p.lineno(1))

    def p_statement_sod(self, p):
        '''statement : SOD LBRACE id_list RBRACE'''
        p[0] = SoDNode(set(p[3]), p.lineno(1))

    def p_permissions(self, p):
        '''permissions : CAN ID permissions
                       | CAN ID'''
        if len(p) == 4: p[0] = [p[2]] + p[3]
        else: p[0] = [p[2]]

    def p_assignments(self, p):
        '''assignments : ASSIGN ID assignments
                       | ASSIGN ID'''
        if len(p) == 4: p[0] = [p[2]] + p[3]
        else: p[0] = [p[2]]

    def p_id_list(self, p):
        '''id_list : ID COMMA id_list
                   | ID'''
        if len(p) == 4: p[0] = [p[1]] + p[3]
        else: p[0] = [p[1]]

    def p_error(self, p):
        if p: self.errors.append(f"Syntax Error: Unexpected '{p.value}' at line {p.lineno}")
        else: self.errors.append("Syntax Error: Unexpected EOF")


# PART 3: SEMANTIC ANALYZER

class SemanticAnalyzer:
    def __init__(self):
        self.symbol_table = {}
        self.users = {}
        self.sods = []
        self.semantic_errors = []

    def visit(self, node):
        if isinstance(node, ProgramNode):
            for stmt in node.statements:
                self.visit(stmt)
        
        elif isinstance(node, RoleNode):
            if node.name in self.symbol_table:
                self.semantic_errors.append(
                    f"Error (Line {node.line_no}): Role '{node.name}' is already defined."
                )
            else:
                self.symbol_table[node.name] = node

        elif isinstance(node, UserNode):
            self.users[node.name] = node
            for assigned_role in node.roles:
                if assigned_role not in self.symbol_table:
                    self.semantic_errors.append(
                        f"Error (Line {node.line_no}): User '{node.name}' assigned to undefined role '{assigned_role}'."
                    )
        
        elif isinstance(node, SoDNode):
            self.sods.append(node)
            for r in node.conflicts:
                if r not in self.symbol_table:
                    self.semantic_errors.append(
                        f"Error (Line {node.line_no}): SoD constraint references undefined role '{r}'."
                    )

    def analyze(self, ast_root):
        print(" Running Semantic Analysis (Week 8)...")
        self.visit(ast_root)
        
        if self.semantic_errors:
            print(" SEMANTIC ERRORS FOUND:")
            for err in self.semantic_errors:
                print(f"   - {err}")
            return False
        else:
            print(" SEMANTIC CHECKS PASSED.")
            return True


# PART 4: DRIVER CODE

if __name__ == "__main__":
    input_code = """
    ROLE Guest {
        CAN view_site
    }
    
    ROLE Admin INHERITS Guest {
        CAN delete_db
        CAN ban_user
    }

    USER alice {
        ASSIGN supersaiyan
    }

    SOD_CONSTRAINT {
        Admin, Guest
    }
    """

    print("--- [WEEK 7] PARSING & AST GENERATION ---")
    parser = RBACParser()
    ast_root_object = parser.parser.parse(input_code)
    
    if parser.errors:
        print(parser.errors)
    else:
        print("✅ AST Generated Successfully! Here is the Tree:\n")
        
        # --- THE MAGIC VISUALIZATION PART ---
        visual_tree = ast_root_object.to_tree()
        
        for pre, fill, node in RenderTree(visual_tree):
            print(f"{pre}{node.name}")
            
        print("\n" + "="*40)

        print("\n--- [WEEK 8] SYMBOL TABLE & SEMANTICS ---")
        analyzer = SemanticAnalyzer()
        analyzer.analyze(ast_root_object)