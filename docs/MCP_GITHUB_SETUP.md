# Configuration MCP pour GitHub

## 🎯 Objectif

Ce fichier configure un serveur Model Context Protocol (MCP) pour interagir avec votre dépôt GitHub directement depuis VS Code et les outils IA.

## 📋 Configuration

### 1. Installer Node.js

Le serveur MCP GitHub nécessite Node.js. Vérifiez l'installation :

```powershell
node --version
npm --version
```

### 2. Obtenir un Token GitHub

1. Allez sur GitHub : https://github.com/settings/tokens
2. Cliquez sur "Generate new token (classic)"
3. Sélectionnez les scopes :
   - `repo` (accès complet aux dépôts)
   - `workflow` (pour GitHub Actions)
   - `read:org` (lire les organisations)
   - `gist` (gérer les gists)
4. Générez le token et copiez-le

### 3. Configurer le MCP

Éditez `.vscode/mcp-settings.json` et remplacez `YOUR_GITHUB_TOKEN_HERE` par votre token :

```json
{
  "mcpServers": {
    "coupon-plus-api": {
      "env": {
        "GITHUB_PERSONAL_ACCESS_TOKEN": "ghp_votre_token_ici"
      }
    }
  }
}
```

### 4. Configurer VS Code

Le serveur MCP GitHub sera automatiquement disponible dans VS Code avec GitHub Copilot.

## 🚀 Utilisation

Une fois configuré, vous pouvez utiliser le MCP pour :

### Commandes disponibles

- **Créer des issues** : `@github create issue "Titre" "Description"`
- **Créer des branches** : `@github create branch "feature/nouvelle-fonctionnalite"`
- **Créer des PRs** : `@github create pr "develop" "master" "Titre PR"`
- **Lister les issues** : `@github list issues`
- **Lister les PRs** : `@github list prs`
- **Obtenir le contenu** : `@github get file "app/main.py"`
- **Rechercher du code** : `@github search "async def"`

### Exemples d'utilisation avec Copilot

```
@github create issue "Implémenter la persistance en base de données" "Ajouter SQLAlchemy async pour stocker les coupons"

@github create branch "feature/database-persistence"

@github list issues --state open

@github create pr "develop" "master" "Release v1.0.0"
```

## 🔧 Alternative : GitHub CLI

Vous avez également GitHub CLI (`gh`) installé et configuré :

```powershell
# Créer une issue
gh issue create --title "Titre" --body "Description"

# Créer une branche et PR
gh pr create --base master --head develop --title "Release"

# Voir les issues
gh issue list

# Voir les PRs
gh pr list

# Ouvrir le dépôt dans le navigateur
gh repo view --web
```

## 📝 Configuration actuelle

- **Dépôt** : `Moubarakdev/coupon-plus-api`
- **URL** : https://github.com/Moubarakdev/coupon-plus-api
- **Branches** :
  - `master` : Branche principale (production)
  - `develop` : Branche de développement (active)
- **Remote** : `origin` → https://github.com/Moubarakdev/coupon-plus-api.git

## 🔐 Sécurité

⚠️ **IMPORTANT** : Ne commitez JAMAIS votre token GitHub !

- Le token est dans `.vscode/mcp-settings.json` (non tracké par git)
- Ajoutez `.vscode/mcp-settings.json` à `.gitignore` si nécessaire
- Utilisez des variables d'environnement pour les tokens en production

## 📚 Ressources

- [GitHub MCP Server](https://github.com/modelcontextprotocol/servers/tree/main/src/github)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [GitHub CLI Documentation](https://cli.github.com/manual/)
