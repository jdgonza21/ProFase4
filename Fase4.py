peso_payaso_de_tela = 112
peso_muñeca_clasica = 75

# ingrese la cantidad de juguetes que solicitan

print ()
print ("A continuacion ingrese la informacion del pedido")
print()
cantidad_payasos = int(input("cantidad solicitada de payasos de tela: "))
cantidad_muñeca = int(input("cantidad solicitada de muñeca clasica: "))

# peso total del pedido "gramos"
peso_total = (cantidad_payasos * peso_payaso_de_tela) + (cantidad_muñeca * peso_muñeca_clasica)

# Mostrar resultado
print()
print("DETALLE DEL PEDIDO")
print()
print("El peso total del pedido es:" , peso_total, "gramos")
print()
print("¡Campaña Sonrisas por Correo!")
