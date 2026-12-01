# Exercice : complexité de huit fragments

Pour chaque méthode de `src/Fragments.java`, donner la complexité en temps en fonction de `n`
**avant** de lire la correction ci-dessous. Puis exécuter `TestsFragments` qui compte les opérations.

| Méthode | Structure | Correction |
|---|---|---|
| `f1` | boucle de n tours contenant une boucle de 10 tours | 10n opérations : **O(n)** (la constante 10 ne compte pas) |
| `f2` | `i` multiplié par 2 jusqu'à n | environ log₂(n) tours : **O(log n)** |
| `f3` | `j` de 0 à i, pour i de 0 à n | 0 + 1 + … + (n−1) = n(n−1)/2 : **O(n²)** |
| `f4` | boucle de n tours contenant une boucle multiplicative | n × log₂(n) : **O(n log n)** |
| `f5` | trois boucles imbriquées de n tours | n³ : **O(n³)** |
| `f6` | `f6(n/2)` + travail constant | un appel par division par 2 : **O(log n)** temps, **O(log n)** pile |
| `f7` | deux appels `f7(n-1)` | 2ⁿ⁺¹ − 1 appels : **O(2ⁿ)** temps, mais pile **O(n)** seulement |
| `f8` | deux indices qui se rapprochent | chaque tour rapproche i et j de 1 : **O(n)** malgré le `while` |

Remarques :
- On ne garde que le terme dominant et on supprime les constantes : 3n² + 5n + 2 est O(n²).
- Deux boucles **successives** de n tours donnent O(n) + O(n) = O(n) ; **imbriquées**, O(n²).
- La mémoire (pile d'appels) se compte séparément du temps : voir `f7`.
