from collections import deque


class GrafoTickets:
    """Grafo dirigido para modelar dependencias, bloqueos o derivaciones entre tickets."""

    def __init__(self) -> None:
        self._adyacencia: dict[str, list[str]] = {}

    def esta_vacio(self) -> bool:
        return len(self._adyacencia) == 0

    def agregar_ticket(self, ticket_id: str) -> None:
        if ticket_id not in self._adyacencia:
            self._adyacencia[ticket_id] = []

    def agregar_conexion(self, origen: str, destino: str) -> None:
        """Registra una arista dirigida: origen -> destino."""
        self.agregar_ticket(origen)
        self.agregar_ticket(destino)
        if destino not in self._adyacencia[origen]:
            self._adyacencia[origen].append(destino)

    def vecinos(self, ticket_id: str) -> list[str]:
        return list(self._adyacencia.get(ticket_id, []))

    def hay_camino(self, inicio: str, objetivo: str) -> bool:
        """Indica si existe un camino dirigido desde inicio hasta objetivo."""
        if inicio not in self._adyacencia or objetivo not in self._adyacencia:
            return False
        if inicio == objetivo:
            return True

        visitados: set[str] = {inicio}
        cola: deque[str] = deque([inicio])

        while cola:
            actual = cola.popleft()
            for siguiente in self._adyacencia.get(actual, []):
                if siguiente == objetivo:
                    return True
                if siguiente not in visitados:
                    visitados.add(siguiente)
                    cola.append(siguiente)

        return False

    def tiene_ciclo(self) -> bool:
        """Detecta si existe al menos un ciclo (por ejemplo, devoluciones entre tickets/etapas)."""
        # 0 = no visitado, 1 = visitando (en pila actual), 2 = terminado
        estado: dict[str, int] = {nodo: 0 for nodo in self._adyacencia}

        def dfs(nodo: str) -> bool:
            estado[nodo] = 1
            for siguiente in self._adyacencia.get(nodo, []):
                if estado[siguiente] == 1:
                    return True
                if estado[siguiente] == 0 and dfs(siguiente):
                    return True
            estado[nodo] = 2
            return False

        return any(estado[nodo] == 0 and dfs(nodo) for nodo in self._adyacencia)