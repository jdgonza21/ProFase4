#Jheyson Danilo Gonzalez Ocampo
#Fase 4 - Componente práctico – Práctica simulada
#Ingenieria de Sistemas

from abc import ABC, abstractmethod
from datetime import datetime
import logging

logging.basicConfig(
    filename="software_fj.log",
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    encoding="utf-8"
)

class ErrorSistema(Exception):
    """Clase base para los errores propios del sistema."""


class DatoInvalidoError(ErrorSistema):
    """Se genera cuando un dato no cumple las validaciones."""


class ServicioNoDisponibleError(ErrorSistema):
    """Se genera cuando se intenta reservar un servicio no disponible."""


class ReservaError(ErrorSistema):
    """Se genera cuando una operación de reserva no está permitida."""


class RegistroDuplicadoError(ErrorSistema):
    """Se genera cuando se intenta registrar un elemento repetido."""


class Entidad(ABC):
    """Representa una entidad general del sistema."""

    def __init__(self, identificador):
        identificador = str(identificador).strip()
        if not identificador:
            raise DatoInvalidoError("El identificador no puede estar vacío.")
        self._identificador = identificador

    @property
    def identificador(self):
        return self._identificador

    @abstractmethod
    def obtener_informacion(self):
        """Cada entidad debe definir cómo presenta su información."""
        pass


class Cliente(Entidad):
    """Almacena y valida la información de un cliente."""

    def __init__(self, identificador, nombre, correo, telefono):
        super().__init__(identificador)

        nombre = str(nombre).strip()
        correo = str(correo).strip()
        telefono = str(telefono).strip()

        if len(nombre) < 3:
            raise DatoInvalidoError("El nombre debe tener al menos 3 caracteres.")
        if "@" not in correo or "." not in correo.split("@")[-1]:
            raise DatoInvalidoError("El correo electrónico no tiene un formato válido.")
        if not telefono.isdigit() or len(telefono) < 7:
            raise DatoInvalidoError("El teléfono debe contener al menos 7 dígitos.")

        self.__nombre = nombre
        self.__correo = correo
        self.__telefono = telefono

    @property
    def nombre(self):
        return self.__nombre

    @property
    def correo(self):
        return self.__correo

    @property
    def telefono(self):
        return self.__telefono

    def obtener_informacion(self):
        return (
            f"ID: {self.identificador} | Nombre: {self.nombre} | "
            f"Correo: {self.correo} | Teléfono: {self.telefono}"
        )


class Servicio(Entidad, ABC):
    """Clase base de los servicios ofrecidos por Software FJ."""

    def __init__(self, identificador, nombre, precio_hora, disponible=True):
        super().__init__(identificador)

        nombre = str(nombre).strip()
        if not nombre:
            raise DatoInvalidoError("El nombre del servicio es obligatorio.")
        if not isinstance(precio_hora, (int, float)) or precio_hora <= 0:
            raise DatoInvalidoError("El precio por hora debe ser un número positivo.")

        self._nombre = nombre
        self._precio_hora = float(precio_hora)
        self._disponible = bool(disponible)

    @property
    def nombre(self):
        return self._nombre

    @property
    def precio_hora(self):
        return self._precio_hora

    @property
    def disponible(self):
        return self._disponible

    def cambiar_disponibilidad(self, disponible):
        self._disponible = bool(disponible)
        logging.info(
            "Disponibilidad del servicio %s modificada a %s.",
            self.identificador, self._disponible
        )

    def calcular_costo(self, duracion, *opciones):
        """
        Simula sobrecarga de métodos mediante argumentos variables.

        Variantes:
        calcular_costo(duracion)
        calcular_costo(duracion, impuesto)
        calcular_costo(duracion, impuesto, descuento)
        """
        self.validar_parametros(duracion)

        if len(opciones) > 2:
            raise DatoInvalidoError("Se recibieron demasiados parámetros de costo.")

        impuesto = opciones[0] if len(opciones) >= 1 else 0
        descuento = opciones[1] if len(opciones) == 2 else 0

        if not isinstance(impuesto, (int, float)) or not 0 <= impuesto <= 1:
            raise DatoInvalidoError("El impuesto debe estar entre 0 y 1.")
        if not isinstance(descuento, (int, float)) or not 0 <= descuento <= 1:
            raise DatoInvalidoError("El descuento debe estar entre 0 y 1.")

        subtotal = self._precio_hora * duracion
        total = subtotal * (1 - descuento) * (1 + impuesto)
        return round(total, 2)

    @abstractmethod
    def validar_parametros(self, duracion):
        pass

    @abstractmethod
    def describir_servicio(self):
        pass

    def obtener_informacion(self):
        return (
            f"{self.identificador} - {self.nombre} | "
            f"${self.precio_hora:,.2f}/hora | "
            f"Disponible: {'Sí' if self.disponible else 'No'}"
        )


class ReservaSala(Servicio):
    def __init__(self, identificador, nombre, precio_hora, capacidad, disponible=True):
        super().__init__(identificador, nombre, precio_hora, disponible)
        if not isinstance(capacidad, int) or capacidad <= 0:
            raise DatoInvalidoError("La capacidad de la sala debe ser un entero positivo.")
        self.capacidad = capacidad

    def validar_parametros(self, duracion):
        if not isinstance(duracion, (int, float)) or duracion <= 0:
            raise DatoInvalidoError("La duración de la reserva debe ser positiva.")
        if duracion > 12:
            raise DatoInvalidoError("La sala no se puede reservar por más de 12 horas.")

    def describir_servicio(self):
        return f"Sala de reuniones: {self.nombre}. Capacidad: {self.capacidad} personas."


class AlquilerEquipo(Servicio):
    def __init__(self, identificador, nombre, precio_hora, unidades, disponible=True):
        super().__init__(identificador, nombre, precio_hora, disponible)
        if not isinstance(unidades, int) or unidades <= 0:
            raise DatoInvalidoError("Las unidades del equipo deben ser un entero positivo.")
        self.unidades = unidades

    def validar_parametros(self, duracion):
        if not isinstance(duracion, (int, float)) or duracion <= 0:
            raise DatoInvalidoError("La duración del alquiler debe ser positiva.")
        if duracion > 24:
            raise DatoInvalidoError("El alquiler no puede superar 24 horas.")

    def describir_servicio(self):
        return f"Alquiler de equipo: {self.nombre}. Unidades disponibles: {self.unidades}."


class AsesoriaEspecializada(Servicio):
    def __init__(self, identificador, nombre, precio_hora, especialidad, disponible=True):
        super().__init__(identificador, nombre, precio_hora, disponible)
        especialidad = str(especialidad).strip()
        if not especialidad:
            raise DatoInvalidoError("Debe indicar la especialidad de la asesoría.")
        self.especialidad = especialidad

    def validar_parametros(self, duracion):
        if not isinstance(duracion, (int, float)) or duracion <= 0:
            raise DatoInvalidoError("La duración de la asesoría debe ser positiva.")
        if duracion > 8:
            raise DatoInvalidoError("La asesoría no puede superar 8 horas.")

    def describir_servicio(self):
        return f"Asesoría especializada: {self.nombre}. Área: {self.especialidad}."


class Reserva(Entidad):
    """Relaciona un cliente con un servicio y controla su estado."""

    ESTADOS_VALIDOS = ("Pendiente", "Confirmada", "Cancelada")

    def __init__(self, identificador, cliente, servicio, duracion):
        super().__init__(identificador)

        if not isinstance(cliente, Cliente):
            raise DatoInvalidoError("La reserva requiere un cliente válido.")
        if not isinstance(servicio, Servicio):
            raise DatoInvalidoError("La reserva requiere un servicio válido.")

        servicio.validar_parametros(duracion)

        if not servicio.disponible:
            raise ServicioNoDisponibleError(
                f"El servicio '{servicio.nombre}' no está disponible."
            )

        self.cliente = cliente
        self.servicio = servicio
        self.duracion = duracion
        self.estado = "Pendiente"
        self.fecha_creacion = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def confirmar(self):
        if self.estado != "Pendiente":
            raise ReservaError("Solo se pueden confirmar reservas pendientes.")
        if not self.servicio.disponible:
            raise ServicioNoDisponibleError("El servicio dejó de estar disponible.")
        self.estado = "Confirmada"
        logging.info("Reserva %s confirmada.", self.identificador)

    def cancelar(self):
        if self.estado == "Cancelada":
            raise ReservaError("La reserva ya se encuentra cancelada.")
        self.estado = "Cancelada"
        logging.info("Reserva %s cancelada.", self.identificador)

    def procesar(self, impuesto=0.19, descuento=0):
        try:
            if self.estado != "Confirmada":
                raise ReservaError("La reserva debe estar confirmada para procesarse.")
            total = self.servicio.calcular_costo(
                self.duracion, impuesto, descuento
            )
            logging.info(
                "Reserva %s procesada. Total: $%.2f",
                self.identificador, total
            )
            return total
        except ErrorSistema as error:
            logging.error("Error al procesar reserva %s: %s", self.identificador, error)
            raise

    def obtener_informacion(self):
        return (
            f"Reserva: {self.identificador} | Cliente: {self.cliente.nombre} | "
            f"Servicio: {self.servicio.nombre} | Duración: {self.duracion} horas | "
            f"Estado: {self.estado}"
        )


class SistemaSoftwareFJ:
    """Administra clientes, servicios y reservas mediante listas."""

    def __init__(self):
        self.clientes = []
        self.servicios = []
        self.reservas = []

    def registrar_cliente(self, cliente):
        if not isinstance(cliente, Cliente):
            raise DatoInvalidoError("El objeto recibido no es un cliente.")
        if any(c.identificador == cliente.identificador for c in self.clientes):
            raise RegistroDuplicadoError("Ya existe un cliente con ese identificador.")
        self.clientes.append(cliente)
        logging.info("Cliente registrado: %s.", cliente.identificador)
        return cliente

    def agregar_servicio(self, servicio):
        if not isinstance(servicio, Servicio):
            raise DatoInvalidoError("El objeto recibido no es un servicio válido.")
        if any(s.identificador == servicio.identificador for s in self.servicios):
            raise RegistroDuplicadoError("Ya existe un servicio con ese identificador.")
        self.servicios.append(servicio)
        logging.info("Servicio registrado: %s.", servicio.identificador)
        return servicio

    def crear_reserva(self, identificador, id_cliente, id_servicio, duracion):
        cliente = next(
            (c for c in self.clientes if c.identificador == str(id_cliente)), None
        )
        servicio = next(
            (s for s in self.servicios if s.identificador == str(id_servicio)), None
        )

        if cliente is None:
            raise DatoInvalidoError("No se encontró el cliente indicado.")
        if servicio is None:
            raise DatoInvalidoError("No se encontró el servicio indicado.")
        if any(r.identificador == str(identificador) for r in self.reservas):
            raise RegistroDuplicadoError("Ya existe una reserva con ese identificador.")

        reserva = Reserva(identificador, cliente, servicio, duracion)
        self.reservas.append(reserva)
        logging.info("Reserva %s creada.", identificador)
        return reserva

    def buscar_reserva(self, identificador):
        reserva = next(
            (r for r in self.reservas if r.identificador == str(identificador)), None
        )
        if reserva is None:
            raise DatoInvalidoError("No se encontró la reserva solicitada.")
        return reserva

    def listar_clientes(self):
        return [cliente.obtener_informacion() for cliente in self.clientes]

    def listar_servicios(self):

        return [servicio.describir_servicio() for servicio in self.servicios]

    def listar_reservas(self):
        return [reserva.obtener_informacion() for reserva in self.reservas]


def ejecutar_operacion(descripcion, funcion):
    """Ejecuta una operación sin detener el programa si ocurre un error."""
    print(f"\n{descripcion}")
    try:
        resultado = funcion()
    except ErrorSistema as error:
        logging.error("%s | %s", descripcion, error)
        print(f"  ERROR CONTROLADO: {error}")
    except Exception as error:
        logging.exception("Error inesperado durante: %s", descripcion)
        print(f"  ERROR INESPERADO CONTROLADO: {error}")
    else:
        print(f"  Correcto: {resultado if resultado is not None else 'Operación realizada.'}")
    finally:
        print("  Operación finalizada.")


def demostrar_encadenamiento():
    """Ejemplo de encadenamiento de excepciones con 'raise from'."""
    try:
        try:
            int("dato-no-numerico")
        except ValueError as error_original:
            raise DatoInvalidoError(
                "No fue posible convertir el dato a número."
            ) from error_original
    except DatoInvalidoError as error:
        logging.exception("Ejemplo de excepción encadenada.")
        print(f"Excepción encadenada controlada: {error}")


def ejecutar_demostracion(sistema):
    """Realiza más de diez operaciones para evidenciar el funcionamiento."""

    print("\n" + "=" * 68)
    print(" DEMOSTRACIÓN AUTOMÁTICA - SISTEMA SOFTWARE FJ")
    print("=" * 68)

    ejecutar_operacion(
        "1. Registrar cliente válido",
        lambda: sistema.registrar_cliente(
            Cliente("C001", "Laura Martínez", "laura@email.com", "3001234567")
        ).obtener_informacion()
    )

    ejecutar_operacion(
        "2. Registrar segundo cliente",
        lambda: sistema.registrar_cliente(
            Cliente("C002", "Carlos Ramírez", "carlos@email.com", "3107654321")
        ).obtener_informacion()
    )

    ejecutar_operacion(
        "3. Intentar registrar cliente con correo inválido",
        lambda: sistema.registrar_cliente(
            Cliente("C003", "Ana Torres", "correo_invalido", "3151234567")
        )
    )

    ejecutar_operacion(
        "4. Intentar registrar un cliente con identificador duplicado",
        lambda: sistema.registrar_cliente(
            Cliente("C001", "Otro Cliente", "otro@email.com", "3009876543")
        )
    )

    ejecutar_operacion(
        "5. Crear servicio de reserva de sala",
        lambda: sistema.agregar_servicio(
            ReservaSala("S001", "Sala Ejecutiva", 50000, 12)
        ).describir_servicio()
    )

    ejecutar_operacion(
        "6. Crear servicio de alquiler de equipos",
        lambda: sistema.agregar_servicio(
            AlquilerEquipo("S002", "Video Beam", 25000, 5)
        ).describir_servicio()
    )

    ejecutar_operacion(
        "7. Crear servicio de asesoría especializada",
        lambda: sistema.agregar_servicio(
            AsesoriaEspecializada("S003", "Asesoría de software", 80000, "Desarrollo")
        ).describir_servicio()
    )

    ejecutar_operacion(
        "8. Intentar crear servicio con precio negativo",
        lambda: sistema.agregar_servicio(
            ReservaSala("S004", "Sala inválida", -10000, 10)
        )
    )

    ejecutar_operacion(
        "9. Crear reserva válida para el cliente C001",
        lambda: sistema.crear_reserva("R001", "C001", "S001", 2).obtener_informacion()
    )

    ejecutar_operacion(
        "10. Confirmar reserva R001",
        lambda: sistema.buscar_reserva("R001").confirmar()
    )
    
    ejecutar_operacion(
        "11. Procesar reserva R001 con impuesto del 19 %",
        lambda: f"Total: ${sistema.buscar_reserva('R001').procesar(0.19):,.2f}"
    )

    ejecutar_operacion(
        "12. Intentar reservar con un cliente inexistente",
        lambda: sistema.crear_reserva("R002", "C999", "S002", 1)
    )

    ejecutar_operacion(
        "13. Intentar reservar un servicio no disponible",
        lambda: (
            sistema.servicios[1].cambiar_disponibilidad(False),
            sistema.crear_reserva("R003", "C002", "S002", 2)
        )
    )

    def crear_y_cancelar():
        reserva = sistema.crear_reserva("R004", "C002", "S003", 1)
        reserva.cancelar()
        return reserva.obtener_informacion()

    ejecutar_operacion("14. Crear y cancelar una reserva", crear_y_cancelar)

    ejecutar_operacion(
        "15. Intentar procesar una reserva sin confirmar",
        lambda: sistema.buscar_reserva("R004").procesar()
    )

    ejecutar_operacion(
        "16. Calcular costo con impuesto y descuento",
        lambda: (
            f"Total: ${sistema.servicios[0].calcular_costo(2, 0.19, 0.10):,.2f}"
        )
    )

    print("\n17. Demostrar encadenamiento de excepciones")
    demostrar_encadenamiento()


    print("\nEjemplo de bloques try/except/else/finally")
    try:
        horas = float("2")
        costo = sistema.servicios[0].calcular_costo(horas)
    except (ValueError, ErrorSistema) as error:
        logging.error("Error en cálculo de ejemplo: %s", error)
        print(f"Error controlado: {error}")
    else:
        print(f"  Cálculo correcto: ${costo:,.2f}")
    finally:
        print("  El bloque finally se ejecutó.")

    print("\n" + "=" * 68)
    print(" FIN DE LA DEMOSTRACIÓN. EL SISTEMA CONTINÚA DISPONIBLE.")
    print(" Los eventos y errores se registraron en software_fj.log.")
    print("=" * 68)


# ---------------------------------------------------------------------
# MENÚ INTERACTIVO
# ---------------------------------------------------------------------

def mostrar_menu():
    print("""
============== SOFTWARE FJ ==============
1. Registrar cliente
2. Registrar servicio
3. Listar clientes
4. Listar servicios
5. Crear reserva
6. Confirmar reserva
7. Cancelar reserva
8. Procesar reserva
9. Listar reservas
0. Salir
==========================================
""")


def solicitar_float(mensaje):
    try:
        valor = float(input(mensaje))
        if valor <= 0:
            raise DatoInvalidoError("El valor debe ser mayor que cero.")
        return valor
    except ValueError as error:
        raise DatoInvalidoError("Debe ingresar un valor numérico válido.") from error


def menu_interactivo(sistema):
    while True:
        mostrar_menu()
        opcion = input("Seleccione una opción: ").strip()

        try:
            if opcion == "1":
                cliente = Cliente(
                    input("Identificación: "),
                    input("Nombre completo: "),
                    input("Correo electrónico: "),
                    input("Celular (solo números): ")
                )
                sistema.registrar_cliente(cliente)
                print("Cliente registrado correctamente.")

            elif opcion == "2":
                print("Tipo: 1. Sala  2. Equipo  3. Asesoría")
                tipo = input("Seleccione el tipo: ").strip()
                identificador = input("Código del servicio: ")
                nombre = input("Nombre del servicio: ")
                precio = solicitar_float("Precio por hora: ")

                if tipo == "1":
                    capacidad = int(input("Capacidad de la sala: "))
                    servicio = ReservaSala(identificador, nombre, precio, capacidad)
                elif tipo == "2":
                    unidades = int(input("Unidades disponibles: "))
                    servicio = AlquilerEquipo(identificador, nombre, precio, unidades)
                elif tipo == "3":
                    especialidad = input("Especialidad: ")
                    servicio = AsesoriaEspecializada(
                        identificador, nombre, precio, especialidad
                    )
                else:
                    raise DatoInvalidoError("Tipo de servicio no válido.")

                sistema.agregar_servicio(servicio)
                print("Servicio registrado correctamente.")

            elif opcion == "3":
                print("\n".join(sistema.listar_clientes()) or "No hay clientes.")

            elif opcion == "4":
                print("\n".join(sistema.listar_servicios()) or "No hay servicios.")

            elif opcion == "5":
                reserva = sistema.crear_reserva(
                    input("Código de reserva: "),
                    input("Identificación del cliente: "),
                    input("Código del servicio: "),
                    solicitar_float("Duración en horas: ")
                )
                print("Reserva creada:", reserva.obtener_informacion())

            elif opcion == "6":
                reserva = sistema.buscar_reserva(input("Código de reserva: "))
                reserva.confirmar()
                print("Reserva confirmada.")

            elif opcion == "7":
                reserva = sistema.buscar_reserva(input("Código de reserva: "))
                reserva.cancelar()
                print("Reserva cancelada.")

            elif opcion == "8":
                reserva = sistema.buscar_reserva(input("Código de reserva: "))
                impuesto_texto = input("Impuesto (por ejemplo 0.19): ").strip()
                descuento_texto = input("Descuento (por ejemplo 0.10): ").strip()
                impuesto = float(impuesto_texto) if impuesto_texto else 0
                descuento = float(descuento_texto) if descuento_texto else 0
                total = reserva.procesar(impuesto, descuento)
                print(f"Total de la reserva: ${total:,.2f}")

            elif opcion == "9":
                print("\n".join(sistema.listar_reservas()) or "No hay reservas.")

            elif opcion == "0":
                print("Gracias por utilizar Software FJ.")
                logging.info("El usuario cerró el sistema.")
                break

            else:
                raise DatoInvalidoError("La opción seleccionada no existe.")

        except (ErrorSistema, ValueError) as error:
            logging.error("Error en el menú, opción %s: %s", opcion, error)
            print(f"No se pudo completar la operación: {error}")
        except Exception as error:
            logging.exception("Error inesperado en el menú.")
            print(f"Se presentó un error inesperado controlado: {error}")


def main():
    sistema = SistemaSoftwareFJ()

    # La demostración permite evidenciar las operaciones solicitadas
   
    ejecutar_demostracion(sistema)
    menu_interactivo(sistema)


if __name__ == "__main__":
    main()
