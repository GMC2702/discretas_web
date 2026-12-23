"""
Módulo del Analizador Léxico (Lexer).

¿Qué hace este archivo?
Toma una cadena de texto sin formato (como "A and not (B or C)") y la convierte
en una lista de "Tokens" (fichas clasificadas con un tipo y un valor).

Esto le ahorra al Parser tener que lidiar con espacios en blanco y caracteres individuales.
"""

import re
from dataclasses import dataclass
from typing import List, Optional

class TokenType:
    """
    Constantes para identificar cada tipo de token soportado.
    Tener nombres simbólicos evita errores tipográficos en el código.
    """
    VAR = "VAR"          # Variables proposicionales: A, B, p, q, etc.
    NOT = "NOT"          # Negación: not, ~, !
    AND = "AND"          # Conjunción: and, ^, &
    OR = "OR"            # Disyunción: or, v, |
    IMPLIES = "IMPLIES"  # Condicional / Implicación: ->, implies
    IFF = "IFF"          # Bicondicional / Doble implicación: <->, iff
    LPAREN = "LPAREN"    # Paréntesis que abre: (
    RPAREN = "RPAREN"    # Paréntesis que cierra: )
    EOF = "EOF"          # End Of File: marca que llegamos al final del texto


@dataclass
class Token:
    """
    Estructura de datos que representa una ficha léxica individual.
    Ejemplo: Token(type='VAR', value='A') o Token(type='AND', value='^')
    """
    type: str
    value: str


def lexer(expression: str) -> List[Token]:
    """
    Analizador Léxico: Escanea la cadena de texto de izquierda a derecha.
    
    Parámetros:
        expression (str): La expresión booleana ingresada por el usuario.
        
    Retorna:
        List[Token]: Lista ordenada de tokens terminada en un token EOF.
    """
    # IMPORTANTE: El orden de los patrones importa.
    # Por ejemplo, '<->' debe evaluarse ANTES de '->' porque '->' es un subconjunto de '<->'.
    patterns = [
        # (Expresión Regular, Tipo de Token asignado)
        (r'\s+', None),                                     # 1. Ignorar cualquier espacio en blanco
        (r'<->|iff', TokenType.IFF),                        # 2. Bicondicional
        (r'->|implies', TokenType.IMPLIES),                 # 3. Implicación condicional
        (r'not|~|!', TokenType.NOT),                        # 4. Negación
        (r'and|\^|&', TokenType.AND),                       # 5. Conjunción (AND)
        (r'or|v|\|', TokenType.OR),                         # 6. Disyunción (OR)
        (r'\(', TokenType.LPAREN),                          # 7. Paréntesis abre
        (r'\)', TokenType.RPAREN),                          # 8. Paréntesis cierra
        (r'[A-Za-z][A-Za-z0-9_]*', TokenType.VAR),         # 9. Nombres de variables (ej. A, B, x1, p_2)
    ]
    
    tokens: List[Token] = []
    idx = 0
    length = len(expression)
    
    while idx < length:
        match = None
        for pattern, token_type in patterns:
            # re.IGNORECASE permite escribir 'AND', 'and', 'Or', 'NOT', etc.
            regex = re.compile(pattern, re.IGNORECASE)
            match = regex.match(expression, idx)
            
            if match:
                # Si el token_type es None (por ejemplo, espacios en blanco), no lo guardamos
                if token_type is not None:
                    tokens.append(Token(type=token_type, value=match.group(0)))
                
                # Avanzamos el cursor de lectura hasta el final del patrón coincidente
                idx = match.end()
                break
        
        # Si ningún patrón coincidió, significa que hay un símbolo inválido (ej: @, $, %)
        if not match:
            raise ValueError(
                f"Símbolo no reconocido en la posición {idx + 1}: '{expression[idx]}'"
            )
            
    # Añadimos un token especial al final para avisarle al parser que no hay más datos
    tokens.append(Token(TokenType.EOF, ""))
    return tokens
