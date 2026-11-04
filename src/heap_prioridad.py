from src.ticket import PRIORIDADES_VALIDAS
class HeapVacioError(Exception):
    """Se lanza al intentar sacar o ver el máximo de un heap vacío."""


class NodoHeap:
    """Entrada del heap: el ticket, su peso de prioridad y su orden de llegada."""

    __slots__ = ("ticket", "peso", "orden")

    def __init__(self, ticket, peso, orden):
        self.ticket = ticket
        self.peso = peso
        self.orden = orden


class HeapPrioridad:
    """Max-heap binario (guardado en un arreglo) para atender tickets por prioridad.

    Criterio: sale primero el ticket de mayor prioridad (ALTA > MEDIA > BAJA).
    Si hay empate, sale el que llegó antes (se conserva el espíritu FIFO de la v1).
    """

    def __init__(self):
        self._datos = []
        self._contador = 0 

    # ---------- utilidades internas ----------
    @staticmethod
    def _peso(prioridad):
        # BAJA=1, MEDIA=2, ALTA=3 
        return PRIORIDADES_VALIDAS.index(prioridad) + 1

    def _antes(self, i, j):
        """True si el nodo i debe salir antes que el nodo j."""
        a, b = self._datos[i], self._datos[j]
        if a.peso != b.peso:
            return a.peso > b.peso
        return a.orden < b.orden

    def _intercambiar(self, i, j):
        self._datos[i], self._datos[j] = self._datos[j], self._datos[i]

    def _subir(self, i):
        while i > 0:
            padre = (i - 1) // 2
            if self._antes(i, padre):
                self._intercambiar(i, padre)
                i = padre
            else:
                break

    def _bajar(self, i):
        n = len(self._datos)
        while True:
            izq, der, mejor = 2 * i + 1, 2 * i + 2, i
            if izq < n and self._antes(izq, mejor):
                mejor = izq
            if der < n and self._antes(der, mejor):
                mejor = der
            if mejor == i:
                break
            self._intercambiar(i, mejor)
            i = mejor

    # ---------- operaciones públicas ----------
    def insertar(self, ticket):
        """Agrega un ticket al heap. O(log n)."""
        self._contador += 1
        nodo = NodoHeap(ticket, self._peso(ticket.prioridad), self._contador)
        self._datos.append(nodo)
        self._subir(len(self._datos) - 1)

    def extraer_maximo(self):
        """Saca y devuelve el ticket más urgente. O(log n)."""
        if self.esta_vacio():
            raise HeapVacioError("No hay tickets pendientes en el heap de prioridad.")
        raiz = self._datos[0]
        ultimo = self._datos.pop()
        if self._datos:
            self._datos[0] = ultimo
            self._bajar(0)
        return raiz.ticket

    def ver_maximo(self):
        """Devuelve el ticket más urgente sin sacarlo. O(1)."""
        if self.esta_vacio():
            raise HeapVacioError("No hay tickets pendientes en el heap de prioridad.")
        return self._datos[0].ticket

    def eliminar(self, ticket):
        """Quita un ticket concreto (por identidad). Devuelve True si estaba. O(n)."""
        for i, nodo in enumerate(self._datos):
            if nodo.ticket is ticket:
                ultimo = self._datos.pop()
                if i < len(self._datos):
                    self._datos[i] = ultimo
                    self._subir(i)
                    self._bajar(i)
                return True
        return False

    def listar_por_prioridad(self):
        """Lista de tickets de más a menos urgente, sin alterar el heap. O(n log n)."""
        copia = HeapPrioridad()
        copia._datos = list(self._datos)
        copia._contador = self._contador
        return [copia.extraer_maximo() for _ in range(len(copia))]

    def esta_vacio(self):
        return len(self._datos) == 0

    def __len__(self):
        return len(self._datos)