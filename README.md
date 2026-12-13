# repodoctor

> Auditez un dépôt open source et générez les fichiers de maintenance qui lui manquent : README, LICENSE, CONTRIBUTING, CODE_OF_CONDUCT, SECURITY, CHANGELOG et .gitignore.

Beaucoup de projets open source perdent des contributeurs parce que l'essentiel manque : pas de licence, pas de guide de contribution, aucun moyen de signaler une faille de sécurité. **repodoctor** vous dit en une commande ce qui manque, note votre dépôt sur 100 et crée des fichiers de départ sans jamais écraser les vôtres.

- Aucune dépendance, un seul fichier Python
- Fonctionne sur n'importe quel dépôt, quel que soit le langage
- Adapté à la CI : `--min-score` et `--json`
- Sûr : `init` n'écrase jamais un fichier existant et propose un mode `--dry-run`

## Installation

```bash
git clone https://github.com/khalilbouriche10-ui/repodoctor.git
cd repodoctor
python repodoctor.py --help
```

Ou installez-le comme une commande :

```bash
pip install .
repodoctor --help
```

Nécessite Python 3.8 ou plus récent.

## Utilisation

Auditer un dépôt :

```bash
repodoctor check chemin/vers/depot
```

```
repodoctor report for /chemin/vers/depot

  [OK  ] README           README.md
  [OK  ] LICENSE          LICENSE
  [MISS] CONTRIBUTING     Tell newcomers how to propose changes.
  ...

Score: 50/100
```

Créer les fichiers manquants (les fichiers existants ne sont jamais touchés) :

```bash
repodoctor init chemin/vers/depot --name "Mon Projet" --author "Prénom Nom"
repodoctor init --dry-run          # simulation uniquement
```

L'utiliser en CI pour garder un niveau minimum :

```bash
repodoctor check . --min-score 80   # code de sortie 1 sous 80
repodoctor check . --json           # rapport lisible par une machine
```

### Barème

| Fichier | Points |
|---------|--------|
| README | 25 |
| LICENSE | 25 |
| CONTRIBUTING | 15 |
| CODE_OF_CONDUCT | 10 |
| SECURITY | 10 |
| CHANGELOG | 10 |
| .gitignore | 5 |

repodoctor signale aussi un README trop court ou qui ne mentionne ni l'installation, ni l'utilisation, ni la licence.

## Développement

```bash
python -m unittest -v
```

## Feuille de route

- Modèles d'issues et de pull requests
- Détection des badges obsolètes et des liens cassés dans le README
- GitHub Action
- Plus de choix de licences (Apache-2.0, GPL-3.0)
- Rapports et fichiers générés en français

## Contribuer

Les contributions sont les bienvenues. Lisez d'abord [CONTRIBUTING.md](CONTRIBUTING.md).

## Licence

[MIT](LICENSE)
