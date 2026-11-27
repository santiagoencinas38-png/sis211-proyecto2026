from src.cola_soporte import ColaSoporte
from src.heap_prioridad import HeapPrioridad
from src.tabla_hash_tickets import TablaHashTickets
from src.ticket import Ticket
from src.grafo_tickets import GrafoTickets


class SistemaSoporte:
    def __init__(self):
        self._pendientes = ColaSoporte()
        self._indice = TablaHashTickets()
        self._urgentes = HeapPrioridad() 
        self._historial = []
        self._contador = 0
        self._grafo_dependencias = GrafoTickets()  # v3

    def vincular_dependencia(self, ticket_bloqueado: str, ticket_bloqueante: str) -> None:
        """Registra que ticket_bloqueado depende de ticket_bloqueante (o es bloqueado por él)."""
        self._grafo_dependencias.agregar_conexion(ticket_bloqueado, ticket_bloqueante)

    def puede_cerrar_ticket(self, ticket_id: str, tickets_resueltos: set[str]) -> bool:
        """Verifica si todas las dependencias directas del ticket ya están resueltas."""
        for bloqueante in self._grafo_dependencias.vecinos(ticket_id):
            if bloqueante not in tickets_resueltos:
                return False
        return True

    def hay_ruta_entre_tickets(self, origen: str, destino: str) -> bool:
        """Indica si existe un camino dirigido entre origen y destino en el grafo."""
        return self._grafo_dependencias.hay_camino(origen, destino)

    def hay_ciclo_en_tickets(self) -> bool:
        """Detecta ciclos de bloqueo o devoluciones entre tickets."""
        return self._grafo_dependencias.tiene_ciclo()
        
     

    def _generar_id(self):
        self._contador += 1
        return f"TCK-{self._contador:04d}"

    def crear_ticket(self, titulo, descripcion, solicitante, prioridad="MEDIA"):
        ticket = Ticket(self._generar_id(), titulo, descripcion, solicitante, prioridad)
        self._pendientes.encolar(ticket)
        self._indice.insertar(ticket.id_ticket, ticket)
        self._urgentes.insertar(ticket)
        return ticket

    def atender_siguiente(self):
        ticket = self._pendientes.desencolar()
        self._urgentes.eliminar(ticket)  # v2: mantener el heap sincronizado
        ticket.iniciar_atencion()
        return ticket

    def atender_por_prioridad(self):
        """Flujo nuevo v2: atiende el ticket más urgente (ALTA > MEDIA > BAJA).

        A igual prioridad se atiende el que llegó primero. Lanza HeapVacioError
        si no hay tickets pendientes.
        """
        ticket = self._urgentes.extraer_maximo()
        self._pendientes.eliminar(ticket)  # sale también de la cola FIFO
        ticket.iniciar_atencion()
        return ticket

    def ver_proximo_por_prioridad(self):
        """Devuelve el ticket más urgente sin atenderlo."""
        return self._urgentes.ver_maximo()

    def listar_pendientes_por_prioridad(self):
        return self._urgentes.listar_por_prioridad()

    def resolver_ticket(self, id_ticket, solucion):
        ticket = self._indice.buscar(id_ticket)
        if ticket is None:
            raise KeyError(f"No existe el ticket {id_ticket}.")
        ticket.cerrar(solucion)
        self._historial.append(ticket)
        return ticket

    def buscar_ticket(self, id_ticket):
        return self._indice.buscar(id_ticket)

    def ver_proximo(self):
        return self._pendientes.frente()

    def listar_pendientes(self):
        return list(self._pendientes)

    def listar_historial(self):
        return list(self._historial)

    def estadisticas(self):
        return {
            "total": len(self._indice),
            "pendientes": len(self._pendientes),
            "resueltos": len(self._historial),
        }


def _demo():
    sistema = SistemaSoporte()
    sistema.crear_ticket("No enciende el PC", "Pantalla negra", "Ana Pérez", "ALTA")
    sistema.crear_ticket("Olvidé mi contraseña", "Correo institucional", "Luis Rojas", "BAJA")
    sistema.crear_ticket("Sin internet", "Laboratorio 3", "María Gómez", "MEDIA")

    print("Pendientes:")
    for t in sistema.listar_pendientes():
        print("  ", t)

    atendido = sistema.atender_siguiente()
    print("\nAtendiendo (FIFO):", atendido)
    sistema.resolver_ticket(atendido.id_ticket, "Se reemplazó la fuente de poder.")

    print("\n[v2] Pendientes por prioridad:")
    for t in sistema.listar_pendientes_por_prioridad():
        print("  ", t)
    sistema.crear_ticket("Servidor caído", "Producción sin servicio", "Jefe TI", "ALTA")
    urgente = sistema.atender_por_prioridad()
    print("[v2] Atendiendo por prioridad:", urgente)
    sistema.resolver_ticket(urgente.id_ticket, "Se reinició el servicio.")

    print("\nBúsqueda por ID TCK-0002:", sistema.buscar_ticket("TCK-0002"))
    print("\nHistorial:")
    for t in sistema.listar_historial():
        print("  ", t, "->", t.solucion)
    print("\nEstadísticas:", sistema.estadisticas())


if __name__ == "__main__":
    _demo()