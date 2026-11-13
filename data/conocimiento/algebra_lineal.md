materia: Álgebra lineal
# Introducción al álgebra lineal

## Vectores
Un vector es una cantidad con magnitud y dirección. En el plano se escribe v = (x, y).
- Suma: (a, b) + (c, d) = (a + c, b + d)
- Producto por escalar: k·(a, b) = (k·a, k·b)
- Magnitud: |v| = √(x² + y²). Ejemplo: |(3, 4)| = 5.
- Producto punto: (a, b)·(c, d) = a·c + b·d. Si el producto punto es 0, los vectores son perpendiculares.

## Matrices
Una matriz es un arreglo rectangular de números con m filas y n columnas (orden m×n).
- Suma: se suman elemento a elemento; solo si tienen el mismo orden.
- Multiplicación A·B: solo es posible si el número de columnas de A es igual al número de filas de B. Cada elemento es el producto punto de una fila de A por una columna de B. En general A·B ≠ B·A.
- Matriz identidad I: tiene 1 en la diagonal y 0 en el resto; A·I = A.
- Transpuesta Aᵀ: se intercambian filas por columnas.

Ejemplo de multiplicación 2×2:
[1 2] · [5 6] = [1·5+2·7  1·6+2·8] = [19 22]
[3 4]   [7 8]   [3·5+4·7  3·6+4·8]   [43 50]

## Determinante
Para una matriz 2×2 [a b; c d], el determinante es det = a·d − b·c.
Ejemplo: det [2 3; 1 4] = 2·4 − 3·1 = 5.
Si el determinante es 0, la matriz no tiene inversa.

## Matriz inversa (2×2)
Si det ≠ 0: A⁻¹ = (1/det) · [d −b; −c a]. Cumple A·A⁻¹ = I.

## Sistemas de ecuaciones lineales
Un sistema como
2x + y = 5
x − y = 1
se puede resolver por:
1. Sustitución o igualación.
2. Eliminación (Gauss): sumando las ecuaciones, 3x = 6, entonces x = 2 y y = 1.
3. Regla de Cramer: x = det(Aₓ)/det(A), y = det(A_y)/det(A).
Un sistema puede tener solución única, infinitas soluciones o ninguna solución.
