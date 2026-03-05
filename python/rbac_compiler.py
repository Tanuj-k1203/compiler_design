import ply.lex as lex
import ply.yacc as yacc
import sys

class RBACCompiler:
    def __init__(self):
        self.lexer = None
        self.parser = None
        self.roles = {}      
        self.users = {}      
        self.sod_constraints = [] 
        self.errors = []      

       
        self.tokens = (
            'ROLE', 'INHERITS', 'CAN', 'USER', 'ASSIGN', 'SOD',
            'LBRACE', 'RBRACE', 'COMMA', 'ID'
        )

        self.t_LBRACE = r'\{'
        self.t_RBRACE = r'\}'
        self.t_COMMA  = r','
        self.t_ignore = ' \t'

        self.reserved = {
            'ROLE': 'ROLE', 'INHERITS': 'INHERITS', 'CAN': 'CAN',
            'USER': 'USER', 'ASSIGN': 'ASSIGN', 'SOD_CONSTRAINT': 'SOD'
        }

        # Build Lexer & Parser on initialization
        self.build_lexer()
        self.build_parser()

    # --- LEXER RULES ---
    def t_ID(self, t):
        r'[a-zA-Z_][a-zA-Z0-9_]*'
        t.type = self.reserved.get(t.value, 'ID')
        return t

    def t_newline(self, t):
        r'\n+'
        t.lexer.lineno += len(t.value)

    def t_error(self, t):
        err = f"Illegal character '{t.value[0]}' at line {t.lexer.lineno}"
        self.errors.append(err)
        t.lexer.skip(1)

    def build_lexer(self):
        self.lexer = lex.lex(module=self)

    
    def p_program(self, p):
        '''program : statements'''
        pass

    def p_statements(self, p):
        '''statements : statement statements
                      | statement'''
        pass

    def p_statement_role(self, p):
        '''statement : ROLE ID LBRACE permissions RBRACE'''
        role_name = p[2]
        self.roles[role_name] = {'inherits': None, 'permissions': p[4]}

    def p_statement_role_inherits(self, p):
        '''statement : ROLE ID INHERITS ID LBRACE permissions RBRACE'''
        role_name = p[2]
        parent_name = p[4]
        self.roles[role_name] = {'inherits': parent_name, 'permissions': p[6]}

    def p_statement_sod(self, p):
        '''statement : SOD LBRACE id_list RBRACE'''
        self.sod_constraints.append(set(p[3]))

    def p_statement_user(self, p):
        '''statement : USER ID LBRACE assignments RBRACE'''
        self.users[p[2]] = p[4]

    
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
        if p:
            err = f"Syntax error at token '{p.value}' (Line {p.lineno})"
            self.errors.append(err)
        else:
            self.errors.append("Syntax error at EOF")

    def build_parser(self):
        self.parser = yacc.yacc(module=self)

 
    def compile(self, source_code):
        print(f"\n{'='*40}\n STARTING COMPILATION... \n{'='*40}")
        self.roles = {}
        self.users = {}
        self.errors = []
        
        self.parser.parse(source_code, lexer=self.lexer)

        if self.errors:
            print(" COMPILATION FAILED:")
            for e in self.errors: print(f"  - {e}")
            return False
        else:
            print(" COMPILATION SUCCESSFUL!")
            self.print_symbol_table()
            return True

    def print_symbol_table(self):
        print("\n--- [SYMBOL TABLE DUMP] ---")
        print(f" ROLES DEFINED: {len(self.roles)}")
        for r, data in self.roles.items():
            parent = f"(Inherits {data['inherits']})" if data['inherits'] else ""
            print(f"   • {r:<15} {parent}")
            for perm in data['permissions']:
                print(f"       +-- CAN {perm}")
        
        print(f"\n USERS DEFINED: {len(self.users)}")
        for u, roles in self.users.items():
            print(f"   • {u:<15} ASSIGNED: {roles}")

        print(f"\n  SOD CONSTRAINTS: {len(self.sod_constraints)}")
        for sod in self.sod_constraints:
            print(f"   • Conflict Set: {sod}")


if __name__ == "__main__":
    
    sample_policy = """
    ROLE StandardUser {
        CAN post_photo
        CAN like_post
        CAN delete_DB
    }

    ROLE Admin INHERITS StandardUser {
        CAN ban_user
        CAN view_logs
    }

    SOD_CONSTRAINT {
        Admin, BannedUser
    }

    USER mark_zuckerberg {
        ASSIGN Admin
    }
    """
    
    compiler = RBACCompiler()
    compiler.compile(sample_policy)