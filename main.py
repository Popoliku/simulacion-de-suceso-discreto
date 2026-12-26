from queue import PriorityQueue
import math
import numpy as np
import matplotlib.pyplot as plt

def simular(tiempo_entre_pedidos = 168, max_p1 = 1000, max_p2 = 1500, seed = 42, registrar = False):
    historial_t = [0]
    historial_p1 = [70]
    historial_p2 = [70]
    pq = PriorityQueue()
    rng = np.random.default_rng(seed)
    lamb = 1.5
    tiempo_llegada_cliente = 0
    tiempo_final = 3600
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

    tiempo_realizar_pedido = 96
    while tiempo_realizar_pedido < tiempo_final:
        if tiempo_realizar_pedido < tiempo_final:
            pq.put((tiempo_realizar_pedido, "solicitud_pedido"))
        tiempo_realizar_pedido += tiempo_entre_pedidos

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
            cantidad_pedido_producto1 = max(max_p1 - stock_producto1, 0)
            cantidad_pedido_producto2 = max(max_p2 - stock_producto2, 0)

            if tiempo_llegada_pedido <= tiempo_final and (cantidad_pedido_producto1 > 0 or cantidad_pedido_producto2 > 0):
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
            descuento = 1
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

        if registrar:
            historial_t.append(evento[0])
            historial_p1.append(stock_producto1)
            historial_p2.append(stock_producto2)
        tiempo_evento_anterior = evento[0]

    if registrar:
        historial_t.append(tiempo_final)
        historial_p1.append(stock_producto1)
        historial_p2.append(stock_producto2)
        return historial_t, historial_p1, historial_p2
    return beneficio, clientes_insatisfechos, total_clientes, t0, t01, t02

resultado = np.zeros((6,))
iteraciones = 100
lista_beneficios = np.zeros((iteraciones,))
lista_clientes = np.zeros((iteraciones,))
lista_satisfechos = np.zeros((iteraciones,))
lista_t0 = np.zeros((iteraciones,))
lista_t1 = np.zeros((iteraciones,))
lista_t2 = np.zeros((iteraciones,))

for i in range(iteraciones):
    output = simular(seed=i)
    resultado += output
    lista_beneficios[i] = output[0]
    lista_clientes[i] = output[2]
    lista_satisfechos[i] = output[2] - output[1]
    lista_t0[i] = output[3]
    lista_t1[i] = output[4]
    lista_t2[i] = output[5]
beneficio_esperado = resultado[0]/iteraciones
media_insatisfechos = resultado[1]/iteraciones
media_clientes = resultado[2]/iteraciones
media_satisfechos = media_clientes - media_insatisfechos
t0_medio = resultado[3]/iteraciones
t01_medio = resultado[4]/iteraciones
t02_medio = resultado[5]/iteraciones
    
def variance(media, lista_datos):
    variance = 0
    for i in lista_datos:
        variance += (i - media)**2
    return variance/len(lista_datos)

desv_beneficio = math.sqrt(variance(beneficio_esperado, lista_beneficios))
desv_clientes = math.sqrt(variance(media_clientes, lista_clientes))
desv_satisfecos = math.sqrt(variance(media_satisfechos, lista_satisfechos))
desv_t0 = math.sqrt(variance(t0_medio, lista_t0))
desv_t1 = math.sqrt(variance(t01_medio, lista_t1))
desv_t2 = math.sqrt(variance(t02_medio, lista_t2))

#intervalos de confianza
z_alpha_div2 = 1.96 #95%
rango_confianza_beneficios = z_alpha_div2 * desv_beneficio * math.sqrt(iteraciones)
rango_confianza_clientes = z_alpha_div2 * desv_clientes * math.sqrt(iteraciones)
rango_confianza_satisfechos = z_alpha_div2 * desv_satisfecos * math.sqrt(iteraciones)
rango_confianza_t0 = z_alpha_div2 * desv_t0 * math.sqrt(iteraciones)
rango_confianza_t1 = z_alpha_div2 * desv_t1 * math.sqrt(iteraciones)
rango_confianza_t2 = z_alpha_div2 * desv_t2 * math.sqrt(iteraciones)

print("a)")
print("Simulacion de 5 meses (intervalos de confianza del 95%)")
print("- Beneficio esperado: ", beneficio_esperado, "±", rango_confianza_beneficios)
print("- Desviación estandar Beneficio esperado:", desv_beneficio) 
print("- Proporcion de clientes cuya demanda se satisface completamente: ", media_satisfechos/media_clientes, "±", 1- rango_confianza_satisfechos/rango_confianza_clientes)
print("- Desviación estandar clientes insatisfechos:", desv_satisfecos)
print("- Porcenataje de tiempo que el nivel del inventario permanece a cero: ", t0_medio/3600, "±", rango_confianza_t0/3600)
print("- Desviación estandar timepo sin stock:", desv_t0)
print("tiempo de stock vacío producto 1: ", t01_medio/3600, "±", rango_confianza_t1/3600)
print("Desviación estandar stock vacio de producto 1:", desv_t1)
print("tiempo de stock vacío producto 2: ", t02_medio/3600, "±", rango_confianza_t2/3600)
print("Desviación estandar stock vacio de producto 2:", desv_t2)

plt.figure()
plt.boxplot(lista_beneficios)
plt.title("beneficios")

plt.figure()
plt.boxplot(lista_satisfechos)
plt.title("insatisfechos")

plt.figure()
plt.boxplot(lista_t0)
plt.title("tiempo sin stock")

plt.figure()
plt.boxplot(lista_t1)
plt.title("tiempo sin stock producto 1")

plt.figure()
plt.boxplot(lista_t2)
plt.title("tiempo sin stock producto 2")



print("\nb)")
historial_t, historial_p1, historial_p2 = simular(registrar=True)
historial_t = np.array(historial_t)
historial_p1 = np.array(historial_p1)
historial_p2 = np.array(historial_p2)

print("Evolución del nivel del inventario durante los 5 meses")
plt.figure()
plt.step(historial_t, historial_p1, where="post", label="Producto 1")
plt.step(historial_t, historial_p2, where="post", label="Producto 2")
plt.xlabel("Tiempo (horas)"); plt.ylabel("Nivel del inventario")
plt.legend(); plt.grid()

print("Evolución del nivel del inventario durante los primeros 5 dias")
mask = historial_t <= 120
plt.figure()
plt.step(historial_t[mask], historial_p1[mask], where="post", label="Producto 1")
plt.step(historial_t[mask], historial_p2[mask], where="post", label="Producto 2")
plt.xlabel("Tiempo (horas)"); plt.ylabel("Nivel del inventario")
plt.xlim(0, 120)
plt.legend(); plt.grid()

#plt.show()


print("c)")
print("Optimizacion segun metaheurística recocido simulado")

def f(t, p1, p2, n): # para sacar el beneficio medio de n iteraciones
    return np.mean([simular(t, p1, p2, seed=s)[0] for s in range(n)])

rng = np.random.default_rng(0)

mejor_tiempo_entre_pedidos = 168
mejor_max_p1 = 1000
mejor_max_p2 = 1200
beneficio_esperado = f(mejor_tiempo_entre_pedidos, mejor_max_p1, mejor_max_p2, 20)
mejor_beneficio = beneficio_esperado

prev_tiempo_entre_pedidos = mejor_tiempo_entre_pedidos
prev_max_p1 = mejor_max_p1
prev_max_p2 = mejor_max_p2
prev_beneficio = mejor_beneficio

T = 5000
lambda_tiempo_entre_pedidos = 24
lambda_max_p1 = 100
lambda_max_p2 = 100
alpha = 0.95
L_it = 5
epsilon1 = 0.1
k1 = 50
max_iter = 2000

referencia = mejor_beneficio
bloques_sin_mejora = 0

# Para seleccion valor de temperatura inicial
x_i = 168 + (rng.uniform(-1,1)*24)
x_i = 144
beneficio_esperado = f(x_i, mejor_max_p1, mejor_max_p2, 20)
p = math.exp((beneficio_esperado - prev_beneficio) / T)
print(f"p for temperature {T} and i {x_i}: {p}")

i = 1

T_historico = np.zeros(max_iter,)
P_historico = np.zeros(max_iter,)
while (i <= max_iter):
    T_historico[i] = T
    
    y_tiempo_entre_pedidos = prev_tiempo_entre_pedidos + (rng.uniform(-1,1)*lambda_tiempo_entre_pedidos)
    y_max_p1 = prev_max_p1 + (rng.uniform(-1,1)*lambda_max_p1)
    y_max_p2 = prev_max_p2 + (rng.uniform(-1,1)*lambda_max_p2)
    beneficio_esperado = f(y_tiempo_entre_pedidos, y_max_p1, y_max_p2, 20)
    
    if beneficio_esperado > prev_beneficio:
        prev_tiempo_entre_pedidos = y_tiempo_entre_pedidos
        prev_max_p1 = y_max_p1
        prev_max_p2 = y_max_p2
        prev_beneficio = beneficio_esperado
        
        if beneficio_esperado > mejor_beneficio:
            mejor_tiempo_entre_pedidos = y_tiempo_entre_pedidos
            mejor_max_p1 = y_max_p1
            mejor_max_p2 = y_max_p2
            mejor_beneficio = beneficio_esperado
    else:
        u = rng.uniform(0,1)
        p = math.exp((beneficio_esperado - prev_beneficio) / T)
        P_historico[i] = p * 10000

        if p > u:
            prev_tiempo_entre_pedidos = y_tiempo_entre_pedidos
            prev_max_p1 = y_max_p1
            prev_max_p2 = y_max_p2
            prev_beneficio = beneficio_esperado

    if (i % L_it == 0):
        T *= alpha # actualizar temperatura

        if mejor_beneficio >= referencia + (epsilon1 / 100) * abs(referencia):
            referencia = mejor_beneficio     # significant improvement
            bloques_sin_mejora = 0
        else:
            bloques_sin_mejora += 1

        if bloques_sin_mejora >= k1:
            print(f"Parada: f* no mejora un {epsilon1}% en {k1} bloques de {L_it} pasos (iteración {i})")
            break

    i+=1

plt.figure()
plt.plot(P_historico, label = "P de accepatión para solución peor a la actual * 10000")
plt.plot(T_historico, label = "temperatura")
plt.xlabel("Iteración"); plt.ylabel("Valor")
plt.legend(); plt.grid()

plt.figure()
plt.plot(P_historico)
plt.xlabel("Iteración"); plt.ylabel("P.robabilidad de accepatión para solución peor a la actual")
plt.legend(); plt.grid() 

plt.figure()
plt.plot(T_historico) 
plt.xlabel("Iteración"); plt.ylabel("Valor de temperatura")
plt.legend(); plt.grid()                              

print(f"mejor_tiempo_entre_pedidos {mejor_tiempo_entre_pedidos}")
print(f"mejor_max_p1 {mejor_max_p1}")
print(f"mejor_max_p2 {mejor_max_p2}")
print(f"mejor_beneficio {mejor_beneficio}")

iteraciones = 100
resultado = np.zeros((6,))
for i in range(iteraciones):    
    output += simular(tiempo_entre_pedidos=mejor_tiempo_entre_pedidos, max_p1=mejor_max_p1, max_p2=mejor_max_p2, seed=i)
    resultado += output
    lista_beneficios[i] = output[0]
    lista_clientes[i] = output[2]
    lista_satisfechos[i] = output[2] - output[1]
    lista_t0[i] = output[3]
    lista_t1[i] = output[4]
    lista_t2[i] = output[5]
beneficio_esperado = resultado[0]/iteraciones
media_insatisfechos = resultado[1]/iteraciones
media_clientes = resultado[2]/iteraciones
media_satisfechos = media_clientes - media_insatisfechos
t0_medio = resultado[3]/iteraciones
t01_medio = resultado[4]/iteraciones
t02_medio = resultado[5]/iteraciones

desv_beneficio = math.sqrt(variance(beneficio_esperado, lista_beneficios))
desv_clientes = math.sqrt(variance(media_clientes, lista_clientes))
desv_satisfecos = math.sqrt(variance(media_satisfechos, lista_satisfechos))
desv_t0 = math.sqrt(variance(t0_medio, lista_t0))
desv_t1 = math.sqrt(variance(t01_medio, lista_t1))
desv_t2 = math.sqrt(variance(t02_medio, lista_t2))

print("Simulacion de 5 meses (intervalos de confianza 95%)")
print("- Beneficio esperado: ", beneficio_esperado, "±", rango_confianza_beneficios)
print("- Desviación estandar Beneficio esperado:", desv_beneficio) 
print("- Proporcion de clientes cuya demanda se satisface completamente: ", media_satisfechos/media_clientes, "±", 1- rango_confianza_satisfechos/rango_confianza_clientes)
print("- Desviación estandar clientes insatisfechos:", desv_satisfecos)
print("- Porcenataje de tiempo que el nivel del inventario permanece a cero: ", t0_medio/3600, "±", rango_confianza_t0/3600)
print("- Desviación estandar timepo sin stock:", desv_t0)
print("tiempo de stock vacío producto 1: ", t01_medio/3600, "±", rango_confianza_t1/3600)
print("Desviación estandar stock vacio de producto 1:", desv_t1)
print("tiempo de stock vacío producto 2: ", t02_medio/3600, "±", rango_confianza_t2/3600)
print("Desviación estandar stock vacio de producto 2:", desv_t2)

historial_t, historial_p1, historial_p2 = simular(tiempo_entre_pedidos=mejor_tiempo_entre_pedidos, max_p1=mejor_max_p1, max_p2=mejor_max_p2, registrar=True)
historial_t = np.array(historial_t)
historial_p1 = np.array(historial_p1)
historial_p2 = np.array(historial_p2)

print("Evolución del nivel del inventario durante los 5 meses")
plt.figure()
plt.step(historial_t, historial_p1, where="post", label="Producto 1")
plt.step(historial_t, historial_p2, where="post", label="Producto 2")
plt.xlabel("Tiempo (horas)"); plt.ylabel("Nivel del inventario")
plt.legend(); plt.grid()

print("Evolución del nivel del inventario durante los primeros 5 dias")
mask = historial_t <= 120
plt.figure()
plt.step(historial_t[mask], historial_p1[mask], where="post", label="Producto 1")
plt.step(historial_t[mask], historial_p2[mask], where="post", label="Producto 2")
plt.xlabel("Tiempo (horas)"); plt.ylabel("Nivel del inventario")
plt.xlim(0, 120)
plt.legend(); plt.grid()

plt.show()