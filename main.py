from queue import PriorityQueue
import numpy as np

def simular():
    pq = PriorityQueue()
    rng = np.random.default_rng()
    lamb = 1.5
    tiempo_llegada_cliente = 0
    tiempo_final = 3624
    tiempo_evento_anterior = 0
    stock_producto1 = 70
    stock_producto2 = 70
    t0 = 0
    t01 = 0
    t02 = 0
    coste_almacenamiento = 0
    clientes_insatisfechos = 0
    beneficio = 0

    while(tiempo_llegada_cliente < tiempo_final):
        tiempo_llegada_cliente += rng.exponential(scale=1/lamb)
        if tiempo_llegada_cliente <= tiempo_final:
            pq.put((tiempo_llegada_cliente, "cliente"))

    total_clientes = pq.qsize()

    tiempo_realizar_pedido = 0
    while tiempo_realizar_pedido < tiempo_final:
        if tiempo_realizar_pedido < tiempo_final:
            pq.put((tiempo_realizar_pedido, "solicitud_pedido"))
        tiempo_realizar_pedido += 168

    while not pq.empty():
        evento = pq.get()
        if evento[1] == "cliente":
            tiempo_trascurrido = evento[0] - tiempo_evento_anterior
            beneficio -= (stock_producto1 + stock_producto2) * tiempo_trascurrido * 0.0002
            if(stock_producto1 == 0 and stock_producto2 == 0):
                t0 += tiempo_trascurrido
            if(stock_producto1 == 0):
                t01 += tiempo_trascurrido
            if(stock_producto2 == 0):
                t02 += tiempo_trascurrido
            cantidad_prodcuto1 = 0
            cantidad_prodcuto2 = 0

            u1 = rng.uniform(0,1)
            if u1 <= 0.3:
                cantidad_prodcuto1 = 1
            elif u1 <= 0.7:
                cantidad_prodcuto1 = 2
            elif u1 <= 0.9:
                cantidad_prodcuto1 = 3
            else:
                cantidad_prodcuto1 = 4

            u2 = rng.uniform(0,1)
            if u2 <= 0.2:
                cantidad_prodcuto2 = 1
            elif u2 <= 0.4:
                cantidad_prodcuto2 = 2
            elif u2 <= 0.8:
                cantidad_prodcuto2 = 3
            else:
                cantidad_prodcuto2 = 4

            if(cantidad_prodcuto1 <= stock_producto1 and cantidad_prodcuto2 <= stock_producto2):
                stock_producto1 -= cantidad_prodcuto1
                stock_producto2 -= cantidad_prodcuto2
                beneficio += (cantidad_prodcuto1 * 2.5 + cantidad_prodcuto2 * 3.5)
            elif(cantidad_prodcuto1 > stock_producto1 and cantidad_prodcuto2 <= stock_producto2):
                beneficio += (stock_producto1 * 2.5 + cantidad_prodcuto2 * 3.5)
                stock_producto1 = 0
                stock_producto2 -= cantidad_prodcuto2
                clientes_insatisfechos += 1
            elif(cantidad_prodcuto1 <= stock_producto1 and cantidad_prodcuto2 > stock_producto2):
                beneficio += (cantidad_prodcuto1 * 2.5 + stock_producto2 * 3.5)
                stock_producto1 -= cantidad_prodcuto1
                stock_producto2 = 0
                clientes_insatisfechos += 1
            else:
                beneficio += (stock_producto1 * 2.5 + stock_producto2 * 3.5)
                stock_producto1 = 0
                stock_producto2 = 0
                clientes_insatisfechos += 1

        elif evento[1] == "solicitud_pedido":
            tiempo_trascurrido = evento[0] - tiempo_evento_anterior
            beneficio -= (stock_producto1 + stock_producto2) * tiempo_trascurrido * 0.0002
            if(stock_producto1 == 0 and stock_producto2 == 0):
                t0 += tiempo_trascurrido
            if(stock_producto1 == 0):
                t01 += tiempo_trascurrido
            if(stock_producto2 == 0):
                t02 += tiempo_trascurrido
            tiempo_entrega = rng.normal(loc=48, scale=3.5)
            tiempo_llegada_pedido = evento[0] + tiempo_entrega
            cantidad_pedido_producto1 = 1000 - stock_producto1
            cantidad_pedido_producto2 = 1500 - stock_producto2
            if(tiempo_llegada_pedido <= tiempo_final):
                pq.put((tiempo_llegada_pedido, "llegada_pedido", cantidad_pedido_producto1, cantidad_pedido_producto2, tiempo_entrega))

        else:
            tiempo_trascurrido = evento[0] - tiempo_evento_anterior
            beneficio -= (stock_producto1 + stock_producto2) * tiempo_trascurrido * 0.0002
            if(stock_producto1 == 0 and stock_producto2 == 0):
                t0 += tiempo_trascurrido
            if(stock_producto1 == 0):
                t01 += tiempo_trascurrido
            if(stock_producto2 == 0):
                t02 += tiempo_trascurrido
            descuento = 1;
            if(evento[4] > 51):
                descuento = 0.9997
            elif(evento[4] < 45):
                descuento = 1.0003

            precio_producto1 = 1
            if(evento[2] > 600):
                precio_producto1 = 0.75
            precio_producto2 = 1.5
            if(evento[3] > 800):
                precio_producto2 = 1.25

            beneficio -= 100 + (evento[2] * precio_producto1 + evento[3] * precio_producto2) * descuento
            stock_producto1 += evento[2]    
            stock_producto2 += evento[3]

        tiempo_evento_anterior = evento[0]
    return beneficio, clientes_insatisfechos, total_clientes, t0, t01, t02

resultado = np.zeros(6,)
iteraciones = 1000
for i in range(iteraciones):
    resultado += simular()
beneficio_esperado = resultado[0]/iteraciones
media_insatisfechos = resultado[1]/iteraciones
media_clientes = resultado[2]/iteraciones
media_satisfechos = media_clientes - media_insatisfechos
t0_medio = resultado[3]/iteraciones
t01_medio = resultado[4]/iteraciones
t02_medio = resultado[5]/iteraciones

print("beneficio: ", beneficio_esperado)
print("porcentaje de clientes satisfechos: ", media_satisfechos/media_clientes)
print("tiempo de stock vacío: ", t0_medio/3624)
print("tiempo de stock vacío producto 1: ", t01_medio/3624)
print("tiempo de stock vacío producto 2: ", t02_medio/3624)
