"""
Módulo del Generador de Tablas de Verdad.

¿Qué hace este archivo?
1. Extrae todas las variables únicas de la expresión.
2. Genera las 2^N combinaciones de valores de verdad (True/False).
3. Evalúa el árbol sintáctico (AST) para cada combinación.
4. Clasifica el resultado en:
   - Tautología (todas las salidas son 1 / Verdadero).
   - Contradicción (todas las salidas son 0 / Falso).
   - Contingencia (mezcla de 1 y 0).
5. Genera la representación en formato LaTeX para KaTeX.
"""

import itertools
from typing import Set, List, Dict, Any
from .lexer import lexer
from .parser import Parser
from .ast_nodes import Node, VarNode, NotNode, BinaryOpNode

def extract_variables(node: Node) -> Set[str]:
    """
    Recorre recursivamente el árbol AST para extraer todos los nombres
    únicos de las variables presentes en la fórmula.
    """
    if isinstance(node, VarNode):
        return {node.name}
    elif isinstance(node, NotNode):
        return extract_variables(node.child)
    elif isinstance(node, BinaryOpNode):
        return extract_variables(node.left) | extract_variables(node.right)
    return set()

def to_latex(expression: str) -> str:
    """
    Convierte una expresión de texto a sintaxis matemática LaTeX
    para que KaTeX la renderice con tipografía profesional.
    """
    expr = expression
    # Reemplazos de operadores a comandos de LaTeX
    replacements = [
        (r'\biff\b|<->', r'\\leftrightarrow '),
        (r'\bimplies\b|->', r'\\rightarrow '),
        (r'\bnot\b|~|!', r'\\neg '),
        (r'\band\b|\^|&', r'\\land '),
        (r'\bor\b|v|\|', r'\\lor '),
    ]
    import re
    for pattern, rep in replacements:
        expr = re.sub(pattern, rep, expr, flags=re.IGNORECASE)
    return expr

def generate_truth_table_data(expression: str) -> Dict[str, Any]:
    """
    Toma la fórmula en texto, la procesa a través del Lexer y el Parser,
    y retorna los datos estructurados listos para ser consumidos por la API y la vista web.
    """
    expr_clean = expression.strip()
    if not expr_clean:
        raise ValueError("La expresión no puede estar vacía.")

    # 1. Análisis léxico y sintáctico
    tokens = lexer(expr_clean)
    parser = Parser(tokens)
    ast = parser.parse()

    # 2. Obtener lista ordenada de variables
    variables = sorted(list(extract_variables(ast)))
    if not variables:
        raise ValueError("La expresión debe contener al menos una variable proposicional (ej: A, B, p).")

    num_vars = len(variables)
    if num_vars > 10:
        raise ValueError("Por rendimiento en la web, el límite máximo es de 10 variables (1024 filas).")

    # 3. Generar combinaciones booleanas (True = 1, False = 0)
    # itertools.product([True, False], repeat=num_vars) genera la tabla canónica:
    # (1, 1), (1, 0), (0, 1), (0, 0)
    rows: List[Dict[str, Any]] = []
    results: List[bool] = []

    for combination in itertools.product([True, False], repeat=num_vars):
        # Mapeamos cada variable con su valor booleano en esta fila
        env = dict(zip(variables, combination))
        
        # Evaluamos el árbol sintáctico con estos valores
        res = ast.evaluate(env)
        results.append(res)

        rows.append({
            "values": {var: (1 if env[var] else 0) for var in variables},
            "result": 1 if res else 0
        })

    # 4. Clasificación lógica del resultado
    if all(results):
        classification = "Tautología"
        classification_desc = "La expresión es siempre VERDADERA para cualquier combinación de valores."
        badge_color = "green"
    elif not any(results):
        classification = "Contradicción"
        classification_desc = "La expresión es siempre FALSA para cualquier combinación de valores."
        badge_color = "red"
    else:
        classification = "Contingencia"
        classification_desc = "El valor de verdad depende de los valores asignados a sus variables."
        badge_color = "yellow"

    return {
        "success": True,
        "expression": expr_clean,
        "latex": to_latex(expr_clean),
        "variables": variables,
        "total_variables": num_vars,
        "total_rows": len(rows),
        "classification": classification,
        "classification_desc": classification_desc,
        "badge_color": badge_color,
        "rows": rows
    }
