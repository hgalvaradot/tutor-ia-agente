materia: Cálculo diferencial
# Límites y continuidad

## Idea de límite
El límite de una función f(x) cuando x tiende a un valor a es el valor L al que se acerca f(x) conforme x se aproxima a a, sin que x tenga que ser igual a a. Se escribe: lim (x→a) f(x) = L.

## Límites laterales
- Límite por la izquierda: lim (x→a⁻) f(x), cuando x se acerca a a con valores menores.
- Límite por la derecha: lim (x→a⁺) f(x), cuando x se acerca a a con valores mayores.
El límite existe solo si ambos límites laterales existen y son iguales.

## Métodos para calcular límites
1. Sustitución directa: si la función es continua en a, el límite es f(a). Ejemplo: lim (x→3) (2x + 1) = 7.
2. Factorización: si la sustitución da la indeterminación 0/0, se factoriza y se simplifica. Ejemplo: lim (x→2) (x² − 4)/(x − 2) = lim (x→2) (x − 2)(x + 2)/(x − 2) = lim (x→2) (x + 2) = 4.
3. Racionalización: cuando hay raíces, se multiplica por el conjugado. Ejemplo: lim (x→0) (√(x+1) − 1)/x = lim (x→0) 1/(√(x+1) + 1) = 1/2.
4. Límites al infinito: se divide entre la mayor potencia de x del denominador. Ejemplo: lim (x→∞) (3x² + 1)/(x² − 5) = 3.

## Límites notables
- lim (x→0) sen(x)/x = 1
- lim (x→∞) (1 + 1/x)^x = e

## Continuidad
Una función f es continua en x = a si se cumplen tres condiciones:
1. f(a) existe.
2. lim (x→a) f(x) existe.
3. lim (x→a) f(x) = f(a).

Tipos de discontinuidad:
- Evitable: el límite existe pero es distinto de f(a) o f(a) no existe (un "hueco" en la gráfica).
- De salto: los límites laterales existen pero son diferentes.
- Infinita: la función crece o decrece sin límite cerca de a (asíntota vertical), como 1/x en x = 0.

Los polinomios son continuos en todos los reales. Las funciones racionales son continuas excepto donde el denominador vale cero.
