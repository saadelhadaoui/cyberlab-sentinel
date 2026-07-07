# Cahier Des Charges - CyberLab Sentinel

## 1. Presentation Du Projet

**Nom du projet :** CyberLab Sentinel  
**Type de projet :** Plateforme web de supervision cybersecurite pour laboratoires informatiques  
**Objectif general :** fournir une interface centralisee permettant de surveiller l'etat de securite des machines d'un laboratoire, analyser des logs SSH, detecter des alertes, lancer des audits et proposer des recommandations correctives.

CyberLab Sentinel est une solution defensive destinee aux environnements pedagogiques ou techniques contenant plusieurs machines informatiques. La plateforme aide l'administrateur a suivre la posture de securite du laboratoire, identifier les risques et prioriser les actions de correction.

## 2. Contexte

Les laboratoires informatiques comportent souvent plusieurs postes, serveurs ou machines virtuelles utilises pour les travaux pratiques, les tests reseau, le developpement ou l'apprentissage de la cybersecurite.

Ces machines peuvent presenter plusieurs risques :

- configurations systeme faibles ;
- services exposes ;
- tentatives de connexion SSH suspectes ;
- headers de securite web manquants ;
- absence de suivi centralise ;
- manque de visibilite sur l'etat global du laboratoire.

CyberLab Sentinel repond a ce besoin en proposant une application web simple, claire et orientee supervision defensive.

## 3. Objectifs Du Projet

Les objectifs principaux du projet sont :

- centraliser la supervision des machines du laboratoire ;
- afficher un score global de posture securite ;
- detecter et presenter les alertes de securite ;
- analyser des logs SSH afin d'identifier des comportements suspects ;
- realiser des audits de securite web ;
- realiser des audits de configuration Linux ;
- proposer des recommandations correctives ;
- consulter des rapports de securite ;
- fournir une interface ergonomique pour l'administrateur.

## 4. Utilisateurs Cibles

La plateforme est destinee aux profils suivants :

- administrateur systeme ;
- responsable securite ;
- enseignant ou encadrant de laboratoire ;
- etudiant charge d'audit ou de supervision ;
- equipe technique responsable de la maintenance du laboratoire.

## 5. Perimetre Fonctionnel

### 5.1 Tableau De Bord

Le tableau de bord doit permettre a l'utilisateur d'avoir une vue globale de l'etat du laboratoire.

Fonctionnalites attendues :

- affichage du score global de securite ;
- affichage du nombre de machines supervisees ;
- affichage du nombre d'alertes actives ;
- affichage du nombre d'alertes critiques ;
- affichage de l'etat de connexion avec l'API backend ;
- acces rapide aux modules d'analyse et de rapport.

### 5.2 Gestion Des Machines

Ce module permet de consulter l'inventaire des machines suivies par la plateforme.

Fonctionnalites attendues :

- affichage de la liste des machines ;
- affichage du nom, adresse IP, systeme d'exploitation, statut, dernier controle et niveau de risque ;
- filtrage des machines selon leur statut ;
- indication visuelle des machines actives, en attention ou hors ligne.

### 5.3 Gestion Des Alertes

Ce module permet de consulter les alertes de securite detectees.

Fonctionnalites attendues :

- affichage de la liste des alertes ;
- classification par severite : critical, high, medium, low, info ;
- affichage de la machine concernee ;
- consultation du detail d'une alerte ;
- affichage de la description, des preuves et de la recommandation associee ;
- distinction entre alertes ouvertes et resolues.

### 5.4 Analyse Des Logs SSH

Ce module permet d'analyser des journaux SSH afin de detecter des activites suspectes.

Fonctionnalites attendues :

- saisie ou collage du contenu des logs SSH ;
- envoi des logs au backend pour analyse ;
- extraction des evenements detectes ;
- detection d'alertes telles que tentatives de brute force, utilisateurs suspects ou adresses IP repetitives ;
- affichage des resultats sous forme lisible.

### 5.5 Audit Web

Ce module permet d'auditer la configuration de securite d'une application ou d'un service web.

Fonctionnalites attendues :

- saisie d'une URL cible ;
- lancement d'un audit ;
- verification des headers de securite HTTP ;
- calcul d'un score ;
- affichage des headers presents ;
- affichage des headers manquants ;
- statut global de l'audit.

### 5.6 Audit Linux

Ce module permet d'analyser des preuves ou elements de configuration Linux.

Fonctionnalites attendues :

- saisie du nom de la machine ;
- saisie ou collage d'elements de configuration systeme ;
- analyse des controles de securite ;
- classement des controles par statut : pass, warn, fail ;
- affichage d'un score global ;
- affichage d'un resume du nombre de controles reussis, en avertissement ou echoues.

### 5.7 Recommandations

Ce module permet d'afficher les actions correctives recommandees.

Fonctionnalites attendues :

- affichage de la liste des recommandations ;
- classement par priorite ;
- affichage de la categorie ou zone concernee ;
- description du probleme ;
- explication de la correction proposee.

### 5.8 Rapports

Ce module permet de consulter les rapports de securite disponibles.

Fonctionnalites attendues :

- affichage de la liste des rapports ;
- affichage du type, statut, score, date et taille ;
- preparation au telechargement ou partage des rapports ;
- suivi historique des audits et analyses.

### 5.9 Parametres

Ce module permet de consulter la configuration generale de l'application.

Fonctionnalites attendues :

- verification de l'etat de l'API backend ;
- affichage de l'URL API utilisee ;
- options de notification ;
- configuration de la frequence d'audit ;
- affichage de l'etat d'integration avec le backend.

## 6. Perimetre Technique

### 6.1 Frontend

Technologies utilisees :

- React ;
- TypeScript ;
- TanStack Router ;
- TanStack Query ;
- Vite ;
- Tailwind CSS ;
- composants UI reutilisables.

### 6.2 Backend Attendu

Le frontend communique avec une API REST. Par defaut, l'URL backend est :

```text
http://localhost:8000
```

Cette URL peut etre configuree avec la variable d'environnement :

```text
VITE_API_BASE_URL
```

### 6.3 Endpoints API Prevus

Les principaux endpoints utilises sont :

```text
GET  /health
GET  /api/dashboard/
GET  /api/machines/
GET  /api/alerts/
GET  /api/recommendations/
GET  /api/reports/
GET  /api/linux-audits/
POST /api/logs/analyze
POST /api/web-audits/headers
POST /api/web-audits/scan
POST /api/linux-audits/analyze
```

### 6.4 Routes Frontend

Les routes principales de l'application sont :

```text
/                 Tableau de bord
/machines         Machines
/alerts           Alertes
/log-analysis     Analyse des logs SSH
/web-audit        Audit web
/linux-audit      Audit Linux
/recommendations  Recommandations
/reports          Rapports
/settings         Parametres
```

## 7. Exigences Non Fonctionnelles

La plateforme doit respecter les exigences suivantes :

- interface responsive pour desktop et tablette ;
- navigation claire et coherente ;
- temps de chargement raisonnable ;
- gestion des etats de chargement ;
- gestion des erreurs lorsque le backend est indisponible ;
- affichage de messages clairs en cas d'absence de donnees ;
- code maintenable, structure et type ;
- separation claire entre interface utilisateur et appels API ;
- design professionnel adapte a un outil de supervision ;
- usage exclusivement defensif.

## 8. Contraintes De Securite

Les contraintes suivantes doivent etre respectees :

- ne pas exposer de secrets dans le frontend ;
- utiliser une variable d'environnement pour configurer l'URL API ;
- valider les donnees sensibles cote backend ;
- limiter l'affichage aux informations utiles a l'administrateur ;
- eviter toute action destructive automatique sur les machines ;
- prevoir une authentification dans une version future si la plateforme est deployee ;
- journaliser les actions importantes cote backend dans une future evolution.

## 9. Livrables

Les livrables attendus sont :

- application frontend fonctionnelle ;
- integration avec l'API backend ;
- logo et identite visuelle CyberLab Sentinel ;
- documentation technique minimale ;
- cahier des charges ;
- rapport de projet ;
- demonstration fonctionnelle ;
- eventuellement un guide d'installation et d'utilisation.

## 10. Criteres D'acceptation

Le projet est considere valide si :

- le tableau de bord affiche les indicateurs de securite ;
- les machines sont recuperees et affichees depuis l'API ;
- les alertes sont recuperees et consultables ;
- les recommandations sont affichees avec leur priorite ;
- l'analyse SSH fonctionne a partir d'un contenu de logs ;
- l'audit web retourne un score et les headers manquants ;
- l'audit Linux retourne des controles classes ;
- les rapports sont visibles dans l'interface ;
- l'application reste utilisable si le backend est indisponible ;
- le build frontend s'execute sans erreur.

## 11. Planning Previsionnel

| Phase | Description | Duree estimee |
| --- | --- | --- |
| Analyse | Etude du besoin et definition des modules | 1 semaine |
| Conception | Architecture frontend/backend et maquettes | 1 semaine |
| Developpement frontend | Interfaces, navigation et integration API | 2 semaines |
| Developpement backend | Endpoints, analyse logs, audits et donnees | 2 semaines |
| Tests | Tests fonctionnels et correction des erreurs | 1 semaine |
| Documentation | Rapport, cahier des charges et guide d'utilisation | 1 semaine |
| Presentation | Preparation de la demonstration finale | 2 a 3 jours |

## 12. Evolutions Possibles

Les evolutions futures possibles sont :

- authentification administrateur ;
- gestion des roles utilisateurs ;
- gestion multi-laboratoires ;
- export PDF des rapports ;
- notifications temps reel ;
- historique detaille des audits ;
- agents installes sur les machines Linux ;
- graphiques avances pour les statistiques ;
- integration avec SIEM ou outils de monitoring ;
- scan reseau automatise ;
- tableau de bord personnalisable.

## 13. Conclusion

CyberLab Sentinel est une plateforme de supervision cybersecurite orientee laboratoire informatique. Elle permet de centraliser la visibilite sur les machines, les alertes, les audits et les recommandations.

Le projet repond a un besoin concret : aider un administrateur ou un encadrant a suivre l'etat de securite d'un environnement technique, identifier rapidement les problemes et appliquer des corrections prioritaires.
