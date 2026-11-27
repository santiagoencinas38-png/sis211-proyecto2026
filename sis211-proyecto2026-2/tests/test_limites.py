import unittest

from src.grafo_tickets import GrafoTickets
from src.heap_prioridad import HeapPrioridad, HeapVacioError
from src.sistema_soporte import SistemaSoporte


class TestCasoLimite(unittest.TestCase):
    """Caso límite de la v2: heap vacío (no hay tickets pendientes)."""

    def test_heap_vacio_extraer(self):
        with self.assertRaises(HeapVacioError):
            HeapPrioridad().extraer_maximo()

    def test_heap_vacio_ver_maximo(self):
        with self.assertRaises(HeapVacioError):
            HeapPrioridad().ver_maximo()

    def test_sistema_sin_pendientes_por_prioridad(self):
        with self.assertRaises(HeapVacioError):
            SistemaSoporte().atender_por_prioridad()

    def test_heap_vacio_despues_de_atender_todo(self):
        s = SistemaSoporte()
        s.crear_ticket("A", "d", "u", "BAJA")
        s.atender_por_prioridad()
        with self.assertRaises(HeapVacioError):
            s.atender_por_prioridad()


class TestLimitesGrafoV3(unittest.TestCase):
    """Casos límite de la v3: grafo vacío, sin bloqueos, destino sin camino y ciclos."""

    def test_grafo_vacio_y_sin_camino(self):
        grafo = GrafoTickets()
        self.assertTrue(grafo.esta_vacio())
        self.assertFalse(grafo.hay_camino("T-1", "T-2"))
        self.assertFalse(grafo.tiene_ciclo())

    def test_ticket_sin_dependencias_puede_cerrarse(self):
        sistema = SistemaSoporte()
        self.assertTrue(sistema.puede_cerrar_ticket("T-10", set()))

    def test_destino_al_que_no_se_llega_y_multiples_bloqueos(self):
        sistema = SistemaSoporte()
        sistema.vincular_dependencia("T-1", "T-2")
        sistema.vincular_dependencia("T-1", "T-3")
        sistema.vincular_dependencia("T-4", "T-5")

    
        self.assertFalse(sistema.puede_cerrar_ticket("T-1", {"T-2"}))
        self.assertTrue(sistema.puede_cerrar_ticket("T-1", {"T-2", "T-3"}))

        self.assertFalse(sistema.hay_ruta_entre_tickets("T-1", "T-5"))

    def test_ciclo_por_devolucion_entre_tickets(self):
        sistema = SistemaSoporte()
        sistema.vincular_dependencia("T-1", "T-2")
        sistema.vincular_dependencia("T-2", "T-1")
        self.assertTrue(sistema.hay_ciclo_en_tickets())


if __name__ == "__main__":
    unittest.main()