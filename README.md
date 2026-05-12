# Eco-Quest

Eco-Quest est un petit jeu arcade/educatif en `pygame` autour de l'ecologie.  
Le joueur traverse trois mondes, debloque progressivement les niveaux et accomplit des mini-jeux centres sur le nettoyage et la restauration de l'environnement.

## Apercu

- `City` : attraper les dechets qui tombent dans la poubelle.
- `Forest` : lancer des graines pour reverdir le niveau.
- `Ocean` : nettoyer la mer avec un filet sans toucher les poissons.

La progression actuelle suit cet ordre :

1. `City`
2. `Forest`
3. `Ocean`

Chaque monde contient 3 niveaux et attribue de 1 a 3 etoiles selon les performances.

## Lancer le projet

### Prerequis

- Python `3.11+` recommande
- `pygame`

### Installation

```bash
pip install pygame
```

### Execution

```bash
python main.py
```

## Controles

### Menu / navigation

- Souris pour cliquer sur les boutons, les mondes et les niveaux

### Niveau `City`

- `LEFT` / `RIGHT` pour deplacer la poubelle

### Niveau `Forest`

- `SPACE` pour lancer une graine

### Niveau `Ocean`

- Souris pour viser
- Clic gauche pour lancer le filet

## Structure du projet

```text
eco_quest/
├── assets/
│   ├── fonts/
│   ├── images/
│   └── sounds/
├── core/
├── entities/
├── physics/
├── scenes/
├── ui/
├── utils/
└── main.py
```

## Assets visuels

Le dossier `assets/images/` contient deja plusieurs ressources pixel-art utilisees dans le jeu :

- `bg_sky.png` pour les fonds clairs
- `plx-1.png` a `plx-5.png` pour la profondeur/parallaxe du monde forêt
- `ground.png` pour le sol
- `trash1.png`, `trash2.png`, `trash3.png` et `trashbin.png` pour les dechets et accessoiresla poubelle

Les niveaux `forest` et `ocean` reutilisent maintenant ces assets pour offrir une presentation plus riche et plus coherente avec le reste du projet.

## Notes

- L'etat de progression est géré en memoire via `GameState`.
- Le projet est organise autour de scenes (`menu`, selection du monde, selection du niveau, gameplay).
- Les polices pixel du projet sont dans `assets/fonts/`.
