# MiniPython Programming Language

![MiniPython Logo](Codes Sources/assests/images/logo.png)

---

## 1. Introduction

**MiniPython** est un mini-langage de programmation pédagogique conçu pour l’enseignement des bases de la compilation. Il s’inspire des principes fondamentaux du langage Python et vise à faciliter l’apprentissage des concepts essentiels liés à la conception, à l’analyse et à l’implémentation des compilateurs.

Ce projet permet d’illustrer concrètement les différentes phases de compilation, notamment l’analyse lexicale, syntaxique et sémantique, à travers un langage simple, structuré et volontairement limité.

---

## 3. Présentation du langage MiniPython

MiniPython prend en charge un ensemble restreint mais représentatif de constructions syntaxiques courantes dans les langages impératifs.

### 3.1 Types de données supportés

* `int` : entier
* `float` : nombre réel
* `bool` : valeur booléenne (`true`, `false`)
* `string` : chaîne de caractères
* Tableaux unidimensionnels et multidimensionnels

Exemples :

```minipython
int x;
float a;
bool b;
string s;
int T[10];
float M[2][3];
```

---

### 3.2 Instructions et expressions

#### Affectation

```minipython
x = 3;
```

#### Expressions arithmétiques

* Addition (`+`)
* Soustraction (`-`)
* Multiplication (`*`)
* Division (`/`)

#### Expressions booléennes

* ET logique (`&&`)
* OU logique (`||`)
* Négation (`!`)

#### Opérateurs de comparaison

* `<`, `>`, `==`, `!=`

---

### 3.3 Structures de contrôle

#### Conditionnelle

```minipython
if (x > 0) {
    print(x);
} else {
    print(0);
}
```

#### Boucle

```minipython
while (x < 10) {
    x = x + 1;
}
```

---

### 3.4 Procédures

```minipython
def procedure afficherMessage(string msg) {
    print(msg);
    return;
}
```

---

### 3.5 Entrées / Sorties

```minipython
print(x);
```

---

### 3.6 Commentaires

```minipython
/* Ceci est un commentaire */
```

---

## 4. Installation

### 4.1 Prérequis

* Python version **3.8** ou supérieure
* Un éditeur de texte ou IDE (Visual Studio Code recommandé)
* Git (optionnel, pour la récupération du projet)

### 4.2 Installation du projet

```bash
git clone https://github.com/imaneBey1/minipythom
cd minipythom
```

---

## 5. Utilisation

Après l’installation, il est possible de tester le langage MiniPython en fournissant un fichier source au parseur ou compilateur.

Exemple :

```bash
python main.py exemple.minipy
```

---

## 6. Organisation du projet

```
MiniPython/
│── assets/
│   └── images/
│       └── logo.png
│── Coudes Sources
│   └── (code source du parseur / compilateur)
│── 
│   └── (code source du parseur / compilateur)
│── Version_lark/
│   └── (code source du parseur / compilateur)
│── VersionManuelle/
│   └── (code source du parseur / compilateur)
│── README.md
│── LICENSE
```

---

## 7. Auteurs et contributeurs

* **Bey Imane** — Étudiante en 4ᵉ année Ingénieur Informatique (Génie Logiciel)

* **Daoud Douaa** — Étudiante en 4ᵉ année Ingénieur Informatique (Génie Logiciel)

Université Abou Bekr Belkaid – Tlemcen

---

## 9. Remarque finale

Ce projet est réalisé exclusivement à des fins pédagogiques dans le cadre universitaire. Il n’a pas vocation à être utilisé dans un contexte industriel ou de production.
