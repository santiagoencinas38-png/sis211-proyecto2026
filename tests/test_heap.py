import unittest

from src.cola_soporte import ColaSoporte
from src.heap_prioridad import HeapPrioridad
from src.sistema_soporte import SistemaSoporte
from src.ticket import Ticket


def crear(id_ticket, prioridad="MEDIA"):
    return Ticket(id_ticket, "Titulo", "Desc", "Usuario", prioridad)


class TestHeapPrioridad(unittest.TestCase):
    def test_sale_primero_la_mayor_prioridad(self):
        h = HeapPrioridad()
        h.insertar(crear("B", "BAJA"))
        h.insertar(crear("A", "ALTA"))
        h.insertar(crear("M", "MEDIA"))
        self.assertEqual([h.extraer_maximo().id_ticket for _ in range(3)],
                         ["A", "M", "B"])

    def test_empate_respeta_orden_de_llegada(self):
        h = HeapPrioridad()
        for i in range(1, 6):
            h.insertar(crear(f"T{i}", "ALTA"))
        self.assertEqual([h.extraer_maximo().id_ticket for _ in range(5)],
                         [f"T{i}" for i in range(1, 6)])

    def test_ver_maximo_no_extrae(self):
        h = HeapPrioridad()
        h.insertar(crear("A", "ALTA"))
        self.assertEqual(h.ver_maximo().id_ticket, "A")
        self.assertEqual(len(h), 1)

    def test_eliminar_intermedio_conserva_orden(self):
        h = HeapPrioridad()
        tickets = [crear(f"T{i}", p) for i, p in
                   enumerate(["BAJA", "ALTA", "MEDIA", "ALTA", "BAJA", "MEDIA"])]
        for t in tickets:
            h.insertar(t)
        self.assertTrue(h.eliminar(tickets[2]))
        self.assertFalse(h.eliminar(tickets[2]))
        ids = [h.extraer_maximo().id_ticket for _ in range(len(h))]
        self.assertEqual(ids, ["T1", "T3", "T5", "T0", "T4"])

    def test_listar_no_altera_el_heap(self):
        h = HeapPrioridad()
        h.insertar(crear("B", "BAJA"))
        h.insertar(crear("A", "ALTA"))
        self.assertEqual([t.id_ticket for t in h.listar_por_prioridad()], ["A", "B"])
        self.assertEqual(len(h), 2)


class TestColaEliminar(unittest.TestCase):
    def test_eliminar_frente_medio_y_final(self):
        c = ColaSoporte()
        ts = [crear(f"T{i}") for i in range(4)]
        for t in ts:
            c.encolar(t)
        self.assertTrue(c.eliminar(ts[3]))   # final
        self.assertTrue(c.eliminar(ts[1]))   # medio
        self.assertTrue(c.eliminar(ts[0]))   # frente
        self.assertFalse(c.eliminar(ts[0]))
        self.assertEqual([t.id_ticket for t in c], ["T2"])
        c.encolar(crear("T9"))
        self.assertEqual([t.id_ticket for t in c], ["T2", "T9"])


class TestSistemaV2(unittest.TestCase):
    def setUp(self):
        self.s = SistemaSoporte()

    def test_atiende_por_prioridad_no_por_llegada(self):
        self.s.crear_ticket("Primero", "d", "u", "BAJA")
        self.s.crear_ticket("Segundo", "d", "u", "ALTA")
        self.assertEqual(self.s.atender_por_prioridad().titulo, "Segundo")

    def test_estructuras_sincronizadas(self):
        a = self.s.crear_ticket("A", "d", "u", "BAJA")
        b = self.s.crear_ticket("B", "d", "u", "ALTA")
        c = self.s.crear_ticket("C", "d", "u", "MEDIA")
        self.s.atender_por_prioridad()                 # sale B
        self.assertEqual([t.id_ticket for t in self.s.listar_pendientes()],
                         [a.id_ticket, c.id_ticket])
        self.s.atender_siguiente()                      # FIFO: sale A
        self.assertEqual([t.id_ticket for t in self.s.listar_pendientes_por_prioridad()],
                         [c.id_ticket])
        self.assertEqual(self.s.ver_proximo_por_prioridad().id_ticket, c.id_ticket)
        self.assertEqual(self.s.estadisticas()["pendientes"], 1)

    def test_flujo_completo_por_prioridad(self):
        self.s.crear_ticket("A", "d", "u", "BAJA")
        t = self.s.crear_ticket("B", "d", "u", "ALTA")
        at = self.s.atender_por_prioridad()
        self.s.resolver_ticket(at.id_ticket, "Listo")
        self.assertEqual(self.s.buscar_ticket(t.id_ticket).estado, "RESUELTO")
        self.assertEqual(self.s.estadisticas(),
                         {"total": 2, "pendientes": 1, "resueltos": 1})


if __name__ == "__main__":
    unittest.main()