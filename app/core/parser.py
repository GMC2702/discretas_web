"""
Módulo del Analizador Sintáctico (Parser de Descenso Recursivo).

¿Qué hace este archivo?
Toma la lista de tokens producida por el lexer y verifica que cumpla con las
reglas gramaticales de la lógica proposicional, respetando la precedencia de operadores:

    Nivel 1 (Mayor prioridad): Paréntesis y Variables
    Nivel 2: Negación (NOT / ~)
    Nivel 3: Conjunción (AND / ^)
    Nivel 4: Disyunción (OR / v)
    Nivel 5 & 6 (Menor prioridad): Implicación (->) y Bicondicional (<->)

¿Por qué se llama "Descenso Recursivo"?
Porque cada nivel de la gramática es una función que llama a la función del nivel
de mayor precedencia de forma descendente.
"""

from typing import List
from .lexer import Token, TokenType
from .ast_nodes import Node, VarNode, NotNode, BinaryOpNode

class Parser:
    def __init__(self, tokens: List[Token]):
        self.tokens = tokens
        self.pos = 0  # Índice del token que estamos analizando actualmente

    def current_token(self) -> Token:
        """Devuelve el token bajo el cursor actual sin avanzar."""
        return self.tokens[self.pos]

    def consume(self, expected_type: str) -> Token:
        """
        Verifica que el token actual coincida con el tipo esperado y avanza el cursor.
        Si no coincide, lanza un error de sintaxis descriptivo.
        """
        token = self.current_token()
        if token.type == expected_type:
            self.pos += 1
            return token
        
        token_val = f"'{token.value}'" if token.value else token.type
        raise ValueError(
            f"Error de sintaxis: Se esperaba '{expected_type}', pero se encontró {token_val}."
        )

    def parse(self) -> Node:
        """Punto de entrada principal para iniciar el análisis sintáctico."""
        # Comenzamos por la regla de menor precedencia (expr)
        root_node = self.expr()
        
        # Al terminar de armar el árbol, debemos haber llegado obligatoriamente al final del texto (EOF)
        if self.current_token().type != TokenType.EOF:
            extra = self.current_token().value
            raise ValueError(f"Sintaxis incompleta o elementos sobrantes cerca de: '{extra}'")
            
        return root_node

    # -------------------------------------------------------------
    # REGLAS GRAMATICALES (Ordenadas de menor a mayor precedencia)
    # -------------------------------------------------------------

    def expr(self) -> Node:
        """
        Regla: expr -> or_expr ( ('->' | '<->') or_expr )*
        Maneja los operadores con menor precedencia: Implicación (->) y Bicondicional (<->).
        """
        node = self.or_expr()

        # Mientras encontremos operadores de implicación o equivalencia encadenados
        while self.current_token().type in (TokenType.IMPLIES, TokenType.IFF):
            op_token = self.consume(self.current_token().type)
            right_node = self.or_expr()
            node = BinaryOpNode(op=op_token.type, left=node, right=right_node)

        return node

    def or_expr(self) -> Node:
        """
        Regla: or_expr -> and_expr ( 'OR' and_expr )*
        Maneja la disyunción lógica.
        """
        node = self.and_expr()

        while self.current_token().type == TokenType.OR:
            op_token = self.consume(TokenType.OR)
            right_node = self.and_expr()
            node = BinaryOpNode(op=op_token.type, left=node, right=right_node)

        return node

    def and_expr(self) -> Node:
        """
        Regla: and_expr -> not_expr ( 'AND' not_expr )*
        Maneja la conjunción lógica (mayor precedencia que OR).
        """
        node = self.not_expr()

        while self.current_token().type == TokenType.AND:
            op_token = self.consume(TokenType.AND)
            right_node = self.not_expr()
            node = BinaryOpNode(op=op_token.type, left=node, right=right_node)

        return node

    def not_expr(self) -> Node:
        """
        Regla: not_expr -> 'NOT' not_expr | primary
        Maneja la negación unaria.
        Permite negaciones encadenadas de forma natural (ej: 'not not A').
        """
        if self.current_token().type == TokenType.NOT:
            self.consume(TokenType.NOT)
            # Llamada recursiva a not_expr para admitir dobles negaciones: ¬(¬A)
            child_node = self.not_expr()
            return NotNode(child=child_node)

        # Si no hay operador NOT, pasamos al nivel atómico más alto
        return self.primary()

    def primary(self) -> Node:
        """
        Regla: primary -> VAR | '(' expr ')'
        Maneja las unidades fundamentales: variables proposicionales o subexpresiones entre paréntesis.
        """
        token = self.current_token()

        # Caso 1: Es una variable lógica (ej. P, Q, A)
        if token.type == TokenType.VAR:
            self.consume(TokenType.VAR)
            return VarNode(name=token.value)

        # Caso 2: Es una subexpresión agrupada entre paréntesis (expr)
        elif token.type == TokenType.LPAREN:
            self.consume(TokenType.LPAREN)
            # Volvemos a empezar el ciclo completo de precedencia dentro del paréntesis
            node = self.expr()
            self.consume(TokenType.RPAREN)
            return node

        # Si no es ninguna de las anteriores, la expresión está mal formada
        if token.type == TokenType.EOF:
            raise ValueError("Expresión incompleta: se esperaba una variable o un paréntesis.")
        
        raise ValueError(f"Símbolo inesperado '{token.value}'. Se esperaba una variable o '('")
