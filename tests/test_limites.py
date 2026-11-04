import unittest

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


if __name__ == "__main__":
    unittest.main()