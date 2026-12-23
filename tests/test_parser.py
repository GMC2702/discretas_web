"""
Pruebas unitarias para verificar el funcionamiento del Lexer, Parser y Evaluador.
"""

from app.core.truth_table import generate_truth_table_data

def test_tautology():
    # P or not P debe ser siempre verdadera
    data = generate_truth_table_data("P or not P")
    assert data["classification"] == "Tautología"
    assert len(data["rows"]) == 2
    assert all(r["result"] == 1 for r in data["rows"])

def test_contradiction():
    # P and not P debe ser siempre falsa
    data = generate_truth_table_data("P and not P")
    assert data["classification"] == "Contradicción"
    assert all(r["result"] == 0 for r in data["rows"])

def test_contingency():
    # A and B depende de los valores
    data = generate_truth_table_data("A and B")
    assert data["classification"] == "Contingencia"
    assert data["total_rows"] == 4

def test_implication():
    # (A and (A -> B)) -> B (Modus Ponens) es una tautología clásica
    data = generate_truth_table_data("(A and (A -> B)) -> B")
    assert data["classification"] == "Tautología"

def test_de_morgan():
    # not (A and B) <-> (not A or not B) es una ley lógica fundamental (Tautología)
    data = generate_truth_table_data("not (A and B) <-> (not A or not B)")
    assert data["classification"] == "Tautología"

if __name__ == "__main__":
    print("Ejecutando pruebas unitarias...")
    test_tautology()
    test_contradiction()
    test_contingency()
    test_implication()
    test_de_morgan()
    print("¡Todas las pruebas pasaron exitosamente! (5/5)")
