materia: Cálculo diferencial
# La derivada

## Definición
La derivada de una función mide su razón de cambio instantánea respecto a su variable. Geométricamente, la derivada en un punto es la pendiente de la recta tangente a la gráfica en ese punto.

Definición formal (por límite): f'(x) = lim (h→0) [f(x+h) − f(x)] / h.

Notaciones equivalentes: f'(x), dy/dx, d/dx f(x).

## Reglas de derivación
- Constante: d/dx (c) = 0
- Potencia: d/dx (xⁿ) = n·xⁿ⁻¹
- Constante por función: d/dx (c·f) = c·f'
- Suma y resta: d/dx (f ± g) = f' ± g'
- Producto: d/dx (f·g) = f'·g + f·g'
- Cociente: d/dx (f/g) = (f'·g − f·g') / g²
- Regla de la cadena: d/dx f(g(x)) = f'(g(x))·g'(x)

## Derivadas de funciones comunes
- d/dx sen(x) = cos(x)
- d/dx cos(x) = −sen(x)
- d/dx eˣ = eˣ
- d/dx ln(x) = 1/x

## Ejemplos
- f(x) = 3x² → f'(x) = 6x. En x = 2 la pendiente de la tangente es 12.
- f(x) = x³ − 4x + 7 → f'(x) = 3x² − 4.
- f(x) = (2x + 1)⁵ → por regla de la cadena, f'(x) = 5(2x + 1)⁴ · 2 = 10(2x + 1)⁴.
- f(x) = x·sen(x) → por regla del producto, f'(x) = sen(x) + x·cos(x).

## Aplicaciones
- Velocidad: es la derivada de la posición respecto al tiempo. Aceleración: derivada de la velocidad.
- Máximos y mínimos: se buscan los puntos críticos donde f'(x) = 0. Si f'' > 0 es mínimo; si f'' < 0 es máximo.
- Crecimiento: si f'(x) > 0 la función crece; si f'(x) < 0 decrece.
- Recta tangente en x = a: y − f(a) = f'(a)(x − a).
