import zmq

PUERTO_SERVIDOR_PRINCIPAL = 14000
PUERTO_SERVIDOR_REPLICA = 20000
TIMEOUT_CONEXION = 2000

def obtener_nombre_servicio():
    """Obtiene el nombre del servicio del usuario."""
    return input("Ingrese el nombre del servicio a suscribirse: ")

def conectar_servidor_principal(nombre_servicio):
    """Intenta conectarse al servidor principal."""
    contexto = zmq.Context()
    solicitud = contexto.socket(zmq.REQ)
    solicitud.connect(f"tcp://localhost:{PUERTO_SERVIDOR_PRINCIPAL}")
    poller = zmq.Poller()
    poller.register(solicitud, zmq.POLLIN)
    
    solicitud.send_json({'nombre': nombre_servicio})
    sockets = dict(poller.poll(TIMEOUT_CONEXION))
    
    if solicitud in sockets:
        respuesta = solicitud.recv_json()
        if 'direccion' in respuesta:
            print("Dirección obtenida del servidor principal")
            return respuesta['direccion'], contexto
        else:
            print("Servicio no encontrado en el servidor principal.")
            return None, contexto
    return None, contexto

def conectar_servidor_replica(nombre_servicio, contexto):
    """Se conecta al servidor réplica como fallback."""
    print("Timeout. Falló el primario, intentando con réplica...")
    solicitud = contexto.socket(zmq.REQ)
    solicitud.connect(f"tcp://localhost:{PUERTO_SERVIDOR_REPLICA}")
    solicitud.send_json({'nombre': nombre_servicio})
    respuesta = solicitud.recv_json()
    
    if 'direccion' in respuesta:
        print("Dirección obtenida del servidor réplica")
        return respuesta['direccion']
    else:
        print("Servicio no encontrado en la réplica.")
        return None

def suscribirse_servicio(direccion, nombre_servicio, contexto):
    """Se suscribe al servicio y recibe mensajes."""
    suscriptor = contexto.socket(zmq.SUB)
    suscriptor.connect(direccion)
    suscriptor.setsockopt_string(zmq.SUBSCRIBE, nombre_servicio)
    print(f"Conectado a {direccion}")
    
    contador = 0
    while contador < 5:
        mensaje = suscriptor.recv_string()
        print("Recibido:", mensaje)
        contador += 1

def ejecutar_suscriptor():
    """Ejecuta el cliente suscriptor."""
    nombre_servicio = obtener_nombre_servicio()
    
    direccion, contexto = conectar_servidor_principal(nombre_servicio)
    
    if not direccion:
        direccion = conectar_servidor_replica(nombre_servicio, contexto)
        if not direccion:
            exit(1)
    
    suscribirse_servicio(direccion, nombre_servicio, contexto)

if __name__ == "__main__":
    ejecutar_suscriptor()

