import zmq
import time

NOMBRE_SERVICIO = "TIME"
DIRECCION_SERVICIO = "tcp://localhost:13001"
PUERTO_SERVIDOR_REGISTRO = 13000

def registrar_servicio(nombre_servicio, direccion_servicio):
    """Registra el servicio en el servidor principal."""
    contexto = zmq.Context()
    socket_registro = contexto.socket(zmq.REQ)
    socket_registro.connect(f"tcp://localhost:{PUERTO_SERVIDOR_REGISTRO}")
    socket_registro.send_json({'nombre': nombre_servicio, 'direccion': direccion_servicio})
    print("Registro en proceso...")
    socket_registro.recv_json()
    socket_registro.close()

def publicar_mensajes(nombre_servicio, direccion_servicio):
    """Publica mensajes del servicio continuamente."""
    contexto = zmq.Context()
    socket_publicacion = contexto.socket(zmq.PUB)
    socket_publicacion.bind(direccion_servicio)
    print(f"Publicando en {direccion_servicio}")
    
    while True:
        marca_tiempo = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())
        socket_publicacion.send_string(f"{nombre_servicio} {marca_tiempo}")
        time.sleep(2)

def ejecutar_publicador():
    """Ejecuta el servicio publicador."""
    registrar_servicio(NOMBRE_SERVICIO, DIRECCION_SERVICIO)
    publicar_mensajes(NOMBRE_SERVICIO, DIRECCION_SERVICIO)

if __name__ == "__main__":
    ejecutar_publicador()
