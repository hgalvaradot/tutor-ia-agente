materia: Programación
# Fundamentos de programación (con ejemplos en Python)

## Algoritmo
Un algoritmo es una secuencia finita y ordenada de pasos para resolver un problema. Se puede representar con pseudocódigo o diagramas de flujo antes de programarlo.

## Variables y tipos de datos
Una variable es un nombre que guarda un valor en memoria.
- Entero (int): edad = 17
- Decimal (float): promedio = 8.5
- Texto (str): nombre = "Ana"
- Booleano (bool): aprobado = True

## Operadores
- Aritméticos: + − * / // (división entera) % (residuo) ** (potencia)
- Comparación: == != > < >= <=
- Lógicos: and, or, not

## Entrada y salida
nombre = input("¿Cómo te llamas? ")
print("Hola", nombre)
input() siempre regresa texto; para números se convierte: edad = int(input("Edad: ")).

## Condicionales
Permiten tomar decisiones:
if calificacion >= 6:
    print("Aprobado")
elif calificacion >= 5:
    print("Extraordinario")
else:
    print("Reprobado")

## Ciclos
- for: repite un número conocido de veces.
  for i in range(1, 6):
      print(i)        # imprime 1, 2, 3, 4, 5
- while: repite mientras una condición sea verdadera.
  contador = 0
  while contador < 3:
      contador = contador + 1
Cuidado con los ciclos infinitos: la condición del while debe volverse falsa en algún momento.

## Listas
Guardan varios valores en orden: calificaciones = [8, 9, 7]. El primer elemento es calificaciones[0]. len(calificaciones) da el número de elementos.

## Funciones
Una función agrupa código reutilizable y puede recibir parámetros y regresar un valor:
def area_rectangulo(base, altura):
    return base * altura

resultado = area_rectangulo(4, 3)   # 12

## Errores comunes
- Error de sintaxis: falta de dos puntos, paréntesis o indentación incorrecta.
- Error de tipo: sumar texto con número, como "5" + 3.
- Error de lógica: el programa corre pero da un resultado incorrecto.
