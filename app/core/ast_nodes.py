"""
Módulo del Árbol de Sintaxis Abstracta (AST - Abstract Syntax Tree).

¿Qué hace este archivo?
Define las clases que representan los nodos del árbol lógico.
Un AST es una estructura jerárquica en memoria donde:
  - Las hojas del árbol son las variables (ej: A, B).
  - Los nodos intermedios son los operadores (ej: NOT, AND, OR).

Cada nodo sabe cómo evaluarse a sí mismo dado un entorno de valores (ej: {'A': True, 'B': False}).
"""

from dataclasses import dataclass
from typing import Dict
from .lexer import TokenType

class Node:
    """Clase base abstracta para todos los nodos del árbol sintáctico."""
    def evaluate(self, env: Dict[str, bool]) -> bool:
        """
        Calcula el valor de verdad del nodo según los valores asignados a cada variable.
        
        Parámetros:
            env: Diccionario con la asignación booleana de cada variable, por ejemplo: {'A': True, 'B': False}
        """
        raise NotImplementedError("Cada nodo hijo debe implementar el método evaluate().")


@dataclass
class VarNode(Node):
    """
    Representa una variable lógica (un nodo hoja del árbol).
    Ejemplo: La variable 'A' o 'p'.
    """
    name: str

    def evaluate(self, env: Dict[str, bool]) -> bool:
        # Busca el valor de verdad actual de la variable en el diccionario
        if self.name not in env:
            raise KeyError(f"La variable '{self.name}' no tiene un valor asignado en el entorno.")
        return env[self.name]


@dataclass
class NotNode(Node):
    """
    Representa un operador unario de negación: ¬X o NOT(X).
    Tiene un único hijo que puede ser una variable u otra subexpresión.
    """
    child: Node

    def evaluate(self, env: Dict[str, bool]) -> bool:
        # Evalúa primero al hijo y luego invierte su resultado booleano
        return not self.child.evaluate(env)


@dataclass
class BinaryOpNode(Node):
    """
    Representa una operación binaria (con dos operandos: izquierdo y derecho).
    Ejemplos: (A AND B), (X OR Y), (P -> Q), (P <-> Q).
    """
    op: str       # Tipo de operador (TokenType.AND, TokenType.OR, etc.)
    left: Node    # Subárbol operando izquierdo
    right: Node   # Subárbol operando derecho

    def evaluate(self, env: Dict[str, bool]) -> bool:
        # Evaluamos recursivamente el operando izquierdo y el derecho
        left_val = self.left.evaluate(env)
        right_val = self.right.evaluate(env)

        if self.op == TokenType.AND:
            # Conjunción lógica: Verdadero sólo si ambos son verdaderos
            return left_val and right_val

        elif self.op == TokenType.OR:
            # Disyunción lógica: Verdadero si al menos uno es verdadero
            return left_val or right_val

        elif self.op == TokenType.IMPLIES:
            # Implicación material (P -> Q):
            # Es falsa ÚNICAMENTE cuando el antecedente es Verdadero y el consecuente es Falso.
            # Equivale lógicamente a: (not P) or Q
            return (not left_val) or right_val

        elif self.op == TokenType.IFF:
            # Bicondicional / Equivalencia (P <-> Q):
            # Es verdadero cuando ambos tienen el mismo valor de verdad (ambos V o ambos F).
            return left_val == right_val

        raise ValueError(f"Operador binario no soportado: {self.op}")
