# Inventaire des API Izly consultées

**Date de consultation :** 28 octobre 2026  
**Documentation :** [Izly.Logica2.API — Swagger](https://periph-pp.izly.fr/rest/swagger/ui/index)  
**Document OpenAPI chargé :** /rest/swagger/docs/v1-1

## Résultat pour Satellys

La documentation expose 39 opérations REST. L’interface Swagger demande une clé API dans l’en-tête Authorization ; les opérations de caisse demandent aussi des en-têtes d’identification du logiciel et de transaction.

Ce catalogue est une API d’intégration Izly côté CROUS, point d’encaissement ou logiciel marchand. Il décrit entre autres les supports, les comptes ayants droit, les transactions, crédits et débits. Il ne présente pas de parcours OAuth ou de connexion destiné à un étudiant, ni d’opération pour demander ou générer son QR temporaire de paiement.

Les routes QR documentées servent à rechercher un compte à partir d’un QR reçu ou à effectuer un débit de caisse avec une valeur QR. Elles ne créent pas le QR personnel de paiement. Leur présence ne suffit donc pas à autoriser Satellys à se connecter au compte Izly d’un étudiant. La clé et les identifiants logiciels attendus doivent être délivrés à un intégrateur habilité ; aucune clé n’est disponible dans Satellys.

**Accès au solde et à l’historique :** la [FAQ officielle Izly du CROUS de Paris](https://help.izly.fr/crous_paris/index.html) indique que le solde est consultable depuis l’accueil de l’espace personnel et que les opérations sont consultables dans l’historique ou les relevés PDF. Le portail propose notamment la route de connexion avec retour vers l’historique : [ouvrir Izly → Historique](https://mon-espace.izly.fr/Home/Logon?ReturnUrl=%2FHistory).

L’intégration dans une iframe n’est pas possible : la page de connexion officielle répond avec l’en-tête HTTP X-Frame-Options: SAMEORIGIN, ce qui bloque son affichage depuis Satellys. Satellys propose donc les liens directs vers les pages officielles et l’import local du relevé PDF.

**Distinction importante :** Satellys n’utilise pas ces routes marchandes pour le compte étudiant. L’automatisation locale est basée sur le client iOS non officiel [Zeru](https://github.com/yannouuuu/Zeru), sous GPL-3.0. Son adaptation appelle les endpoints SOAP/REST non documentés suivants : Logon/activation, IsSessionValid (solde), GetHomePageOperations (opérations), LogonLight (renouvellement OTP). Le mot de passe et les jetons restent uniquement en mémoire dans le proxy local pour renouveler la session ; aucune donnée ne part vers un backend Satellys distant. Cette voie peut casser si Izly change son service, et l’utilisation est à tes risques.

Le PDF de relevé et le QR importé restent également disponibles localement. Satellys ne génère pas de QR et ne peut pas confirmer sa validité ou son expiration.

## Familles d’opérations documentées

Les routes ci-dessous sont recopiées depuis le schéma Swagger consulté. Le serveur indiqué est periph-pp.izly.fr ; le suffixe pp suggère un environnement de préproduction, ce qui reste une inférence tirée de son nom d’hôte.

## Comptes ayants droit (Rightolders)

| Méthode | Route | Fonction documentée |
|---|---|---|
| GET | /api/rightolders/search | Rechercher un client |
| GET | /api/rightolders/searchQRCode | Récupérer les infos d'un AD par son QR Code |
| GET | /api/rightolders/sendActivationEmail | Renvoyer l'email d'activation |
| GET | /api/rightolders/statuts | Permet d’obtenir la liste des comptes ayants changés de statut pour les dates et crous indiqués. |
| GET | /api/rightolders | Permet de récupérer une liste d’ayant droit répondant aux critères de recherche nom, rneetablissment et code crous |
| POST | /api/rightolders | Permet de créer un ayant droit dans le BO Izly, sans affectation de support. codeClient et courriel doivent être unique. |
| PATCH | /api/rightolders/{identifiantClient} | Permet de modifier l’ensemble des informations d’un ayant droit. |
| PUT | /api/rightolders/{codeClient}/counter/{idCompteur} | Permet la mise à jour des compteurs à partir d’un des identifiants du client. |
| POST | /api/rightolders/{identifiantClient}/cards | Permet d’associer un support à un client déjà existant. Cette ressource REST est différente de l’équivalent SOAP car elle présuppose que le client existe, en soap, elle permettait aussi de créer le client. |
| POST | /api/rightolders/transfert-cartes | Gère la demande de transfert de l’ensemble des cartes d’un compte B vers un compte A. |
| GET | /api/rightolders/searchHl | Permet de rechercher des opérations hors ligne via le UserPublicId ou le ApplicationNumber. |
| GET | /api/rightolders/sendRegularizationHLEmail | Envoi e-mail information paiements hors ligne. |

## Paiements et transactions (Payments)

| Méthode | Route | Fonction documentée |
|---|---|---|
| POST | /api/payments/debit/cards/{code} | Effectuer un débit |
| POST | /api/payments/debit/{type} | Effectuer un débit |
| POST | /api/payments/deferreddebit/{type} | Effectuer un débit différé |
| POST | /api/payments/debit/{idTransactionDebitIzly}/refund | Annulation d'un debit |
| POST | /api/payments/credit/cards/{idSupport} | Effectuer un crédit |
| POST | /api/payments/credit/{idTransactionCreditIzly}/refund | Annuler un crédit |
| GET | /api/payments/operations | Récupérer les opérations par point d'encaissement |
| GET | /api/payments/transactions/{idTransactionIzly} | Récupérer le contenu d’une transaction |
| GET | /api/payments/getcredit | Permet d’obtenir le détail des crédits des bornes de rechargement |
| GET | /api/payments/getventesperiph | Permet pour un intervalle de deux dates, pour un crous et pour un numéro d’automates, ou tous, de récupérer l’ensemble des ventes |
| GET | /api/payments/getventeshl | Permet de savoir si les ventes hors lignes ont été payées |
| POST | /api/payments/hl | Permet d’envoyer les ventes hors lignes. |
| GET | /api/payments/operationsBySupport | Permet savoir les operations dans un point d'encaissement par supports. |

## Supports et cartes (Cards)

| Méthode | Route | Fonction documentée |
|---|---|---|
| GET | /api/cards/{idSupport} | Récupérer un support |
| PUT | /api/cards/{idSupport} | Cette méthode permet de lever une opposition. |
| DELETE | /api/cards/{idSupport} | Permet de mettre un support en opposition. |
| GET | /api/cards/search/opposition | Rechercher cartes en opposition |
| PUT | /api/cards/{idSupport}/counter/{idCompteur} | Modifier un compteur |

## Points d’encaissement (CashingPoint)

| Méthode | Route | Fonction documentée |
|---|---|---|
| GET | /api/cashingPoint/{idCrous}/{idUg}/{idRu}/{idUd}/{idCaisse} | Récupérer les informations du point d’encaissement |
| GET | /api/cashingPoint/{idCrous} | Récupérer la liste des points de collecte d'un Crous |
| GET | /api/cashingPoint/getreconciliation | Permet de récupérer des cumuls de ventes par jour et par point d’encaissement |
| GET | /api/cashingPoint/GetReconciliationByCashingPoint | Permet de récupérer des cumuls de ventes par jour et par point d’encaissement |
| GET | /CashingPoint | Récupérer le point d'encaissement |

## Commerçants

| Méthode | Route | Fonction documentée |
|---|---|---|
| GET | /merchants/{numeroCrous} | Permet d’obtenir le détail des comptes commerçants. |

## Notifications

| Méthode | Route | Fonction documentée |
|---|---|---|
| POST | /Notifications | Permet d'envoyer des notifications push. |

## Paramètres et date serveur

| Méthode | Route | Fonction documentée |
|---|---|---|
| GET | /Date | Récupérer la date du serveur |
| GET | /Parameters | Récupérer les parametres |

## Portée et limites

- La documentation consultée ne décrit pas d’API publique destinée aux applications étudiantes pour récupérer le solde ou produire le QR de paiement du titulaire.
- Les comptes ayants droit et les transactions apparaissent dans des opérations métier nécessitant une clé et des identifiants logiciels. Certaines routes peuvent modifier des comptes, enregistrer des débits/crédits ou mettre des cartes en opposition.
- Une intégration d’encaissement du CROUS est différente d’une intégration dans l’application personnelle d’un étudiant.
- La documentation consultée est un Swagger de l’API Logica2. Elle ne permet pas de conclure qu’aucune API privée n’existe en interne ; elle ne fournit toutefois pas de contrat d’accès à ces API privées pour Satellys.

## Parcours pris en charge actuellement

1. Satellys ouvre le site Izly officiel dans un nouvel onglet.
2. L’utilisateur génère son QR dans l’application ou l’espace officiel Izly.
3. L’utilisateur importe dans Satellys le PDF ou une image exportés.
4. Satellys affiche ce fichier localement, sans le transmettre au proxy, et rappelle que la validité doit être vérifiée dans Izly.

Aucun identifiant Izly, mot de passe, OTP, jeton ou QR n’est envoyé au serveur Satellys.