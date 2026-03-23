"""
FIRST y FOLLOW - CC3071 Diseño de Lenguajes de Programación
Actividad: Cálculo de conjuntos FIRST y FOLLOW sobre una gramática.

Formato de gramática esperado (diccionario Python):
    - Clave: símbolo no terminal (str)
    - Valor: lista de producciones, cada producción es una lista de símbolos
    - 'ε' representa la cadena vacía (epsilon)
    - El primer no terminal del diccionario se toma como símbolo inicial

Ejemplo:
    grammar = {
        'E':  [['T', "E'"]],
        "E'": [['+', 'T', "E'"], ['ε']],
        'T':  [['F', "T'"]],
        "T'": [['*', 'F', "T'"], ['ε']],
        'F':  [['(', 'E', ')'], ['id']],
    }
"""

EPSILON = 'ε'
END_OF_INPUT = '$'


def compute_first(grammar: dict) -> dict:
    """
    Calcula FIRST(X) para todos los no terminales de la gramática.

    FIRST(X) = conjunto de terminales con los que puede comenzar
               cualquier cadena derivada de X.
               Si X =>* ε, entonces ε ∈ FIRST(X).
    """
    non_terminals = set(grammar.keys())

    # Inicializar FIRST vacío para cada no terminal
    first = {nt: set() for nt in non_terminals}

    changed = True
    while changed:
        changed = False
        for nt, productions in grammar.items():
            for production in productions:
                # Caso base: producción epsilon directa
                if production == [EPSILON]:
                    if EPSILON not in first[nt]:
                        first[nt].add(EPSILON)
                        changed = True
                    continue

                # Recorrer los símbolos de la producción
                for symbol in production:
                    if symbol not in non_terminals:
                        # Es terminal: agregar y detener
                        if symbol not in first[nt]:
                            first[nt].add(symbol)
                            changed = True
                        break
                    else:
                        # Es no terminal: agregar FIRST(symbol) - {ε}
                        before = len(first[nt])
                        first[nt].update(first[symbol] - {EPSILON})
                        if len(first[nt]) != before:
                            changed = True

                        # Solo continuar si FIRST(symbol) contiene ε
                        if EPSILON not in first[symbol]:
                            break
                else:
                    # Todos los símbolos pueden derivar ε
                    if EPSILON not in first[nt]:
                        first[nt].add(EPSILON)
                        changed = True

    return first


def first_of_string(symbols: list, first: dict, non_terminals: set) -> set:
    """
    Calcula FIRST de una cadena de símbolos (útil para FOLLOW).
    """
    result = set()
    for symbol in symbols:
        if symbol not in non_terminals:
            result.add(symbol)
            break
        else:
            result.update(first[symbol] - {EPSILON})
            if EPSILON not in first[symbol]:
                break
    else:
        result.add(EPSILON)
    return result


def compute_follow(grammar: dict, first: dict) -> dict:
    """
    Calcula FOLLOW(A) para todos los no terminales de la gramática.

    FOLLOW(A) = conjunto de terminales que pueden aparecer
                inmediatamente a la derecha de A en alguna forma sentencial.
    """
    non_terminals = set(grammar.keys())
    start_symbol = next(iter(grammar))  # Primer no terminal = símbolo inicial

    # Inicializar FOLLOW vacío; agregar $ al símbolo inicial
    follow = {nt: set() for nt in non_terminals}
    follow[start_symbol].add(END_OF_INPUT)

    changed = True
    while changed:
        changed = False
        for nt, productions in grammar.items():
            for production in productions:
                for i, symbol in enumerate(production):
                    if symbol not in non_terminals:
                        continue

                    # β = lo que sigue después de symbol en esta producción
                    beta = production[i + 1:]

                    if beta:
                        # FIRST(β) - {ε} va a FOLLOW(symbol)
                        first_beta = first_of_string(beta, first, non_terminals)
                        before = len(follow[symbol])
                        follow[symbol].update(first_beta - {EPSILON})
                        if len(follow[symbol]) != before:
                            changed = True

                        # Si ε ∈ FIRST(β), agregar FOLLOW(nt) a FOLLOW(symbol)
                        if EPSILON in first_beta:
                            before = len(follow[symbol])
                            follow[symbol].update(follow[nt])
                            if len(follow[symbol]) != before:
                                changed = True
                    else:
                        # symbol está al final: FOLLOW(nt) → FOLLOW(symbol)
                        before = len(follow[symbol])
                        follow[symbol].update(follow[nt])
                        if len(follow[symbol]) != before:
                            changed = True

    return follow


def print_sets(first: dict, follow: dict):
    """Imprime los conjuntos FIRST y FOLLOW de forma legible."""
    print("=" * 45)
    print(f"{'No Terminal':<12} {'FIRST':<20} {'FOLLOW'}")
    print("=" * 45)
    for nt in first:
        f1 = "{ " + ", ".join(sorted(first[nt])) + " }"
        f2 = "{ " + ", ".join(sorted(follow[nt])) + " }"
        print(f"{nt:<12} {f1:<20} {f2}")
    print("=" * 45)


# ─────────────────────────────────────────────
#  Ejemplo de uso — Gramática de expresiones
# ─────────────────────────────────────────────
if __name__ == "__main__":

    # Gramática clásica de expresiones aritméticas (sin recursión izquierda)
    grammar = {
        'E':  [['T', "E'"]],
        "E'": [['+', 'T', "E'"], [EPSILON]],
        'T':  [['F', "T'"]],
        "T'": [['*', 'F', "T'"], [EPSILON]],
        'F':  [['(', 'E', ')'], ['id']],
    }

    print("\n── Gramática ──")
    for nt, prods in grammar.items():
        for p in prods:
            print(f"  {nt} → {' '.join(p)}")

    first  = compute_first(grammar)
    follow = compute_follow(grammar, first)

    print("\n── Resultados ──")
    print_sets(first, follow)

    # ── Segunda gramática de prueba ──────────────
    print("\n── Segunda gramática (con epsilon y ambigüedad resuelta) ──")
    grammar2 = {
        'S': [['A', 'B', 'C']],
        'A': [['a'], [EPSILON]],
        'B': [['b'], [EPSILON]],
        'C': [['c']],
    }
    for nt, prods in grammar2.items():
        for p in prods:
            print(f"  {nt} → {' '.join(p)}")

    first2  = compute_first(grammar2)
    follow2 = compute_follow(grammar2, first2)

    print()
    print_sets(first2, follow2)