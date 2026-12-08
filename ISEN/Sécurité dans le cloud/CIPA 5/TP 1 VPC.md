<div style="height: 86vh; display: flex; flex-direction: column; justify-content: space-between; text-align: center;">

<div>

![](Logo%20ISEN%20Ouest.png)

<p style="font-size: 1.1em; text-transform: uppercase; letter-spacing: 2px; color: #555; margin-top: 15px; margin-bottom: 0;">ISEN Yncréa Ouest</p>
<p style="font-size: 0.95em; color: #777; margin-top: 5px;">Majeure Cybersécurité - Sécurité dans le cloud</p>
</div>

  <div style="margin: auto 0; padding: 20px 0;">
    <h1 style="font-size: 2.6em; font-weight: 800; border-bottom: none; margin-bottom: 15px;">Rapport de Travaux Pratiques</h1>
    <h3 style="font-size: 1.45em; font-weight: normal; color: #444; border-bottom: none; margin-top: 0;">TP 1 - Architecture et Sécurisation d'un VPC AWS</h3>
    <hr style="width: 35%; margin: 25px auto; border: 1px solid #999;">
    <p style="font-size: 1.05em; color: #666; font-style: italic;">Segmentation réseau (Public / Privé) • Routage, IGW & NAT Gateway • Groupes de sécurité • Rebond SSH • Traffic Mirroring (IDS) • Déploiement DVWA</p>
  </div>

  <div style="border-top: 1px solid #ccc; padding-top: 20px;">
    <table style="width: 100%; border: none; border-collapse: collapse; margin: auto;">
      <tr style="border: none;">
        <td style="text-align: left; border: none; vertical-align: top;">
          <span style="color: #666; font-size: 0.9em; text-transform: uppercase;">Auteur :</span><br>
          <strong style="font-size: 1.15em;">Félix MARQUET</strong><br>
          <span style="color: #666;">FISA 5</span>
        </td>
        <td style="text-align: right; border: none; vertical-align: top;">
          <span style="color: #666; font-size: 0.9em; text-transform: uppercase;">Date :</span><br>
          <strong style="font-size: 1.1em;">08 décembre 2026</strong><br>
          <span style="color: #666;">Année académique 2026-2027</span>
        </td>
      </tr>
    </table>
  </div>

</div>

<div style="page-break-after: always; break-after: page;"></div>

```table-of-contents
title: Sommaire
style: nestedList # TOC style (nestedList|nestedOrderedList|inlineFirstLevel)
minLevel: 0 # Include headings from the specified level
maxLevel: 0 # Include headings up to the specified level
include: 
exclude: 
includeLinks: true # Make headings clickable
hideWhenEmpty: false # Hide TOC if no headings are found
debugInConsole: false # Print debug info in Obsidian console
```

<div style="page-break-after: always; break-after: page;"></div>

# Introduction

L'objectif de ce premier TP est de concevoir, déployer et sécuriser une architecture réseau isolée dans AWS à l'aide d'un **VPC (*Virtual Private Cloud*)**. L'ensemble de l'infrastructure est déployé dans la région **`us-east-1` (Virginie du Nord)**.

L'architecture mise en place sépare les ressources en deux zones distinctes :
- Un **sous-réseau public**, exposé sur Internet pour héberger un serveur web (`web`) servant également de bastion SSH.
- Un **sous-réseau privé**, sans exposition directe depuis Internet, destiné aux ressources sensibles comme la base de données (`bdd`), avec un accès sortant contrôlé via une passerelle NAT.

À cela s'ajoutent un cloisonnement strict par **groupes de sécurité (*Security Groups*)**, la mise en place d'une sonde **IDS** recevant une copie du trafic via **Traffic Mirroring**, ainsi que le déploiement de l'application web **DVWA (*Damn Vulnerable Web Application*)** pour valider l'architecture de bout en bout.

# Mise en place de l'architecture réseau du VPC

## Création du VPC

On commence par créer un VPC dédié nommé **`VPC-TP1`** avec le bloc d'adresses IPv4 **`10.0.0.0/24`**.

![](Pasted%20image%2020261208100750.png)

## Découpage en sous-réseaux

À l'intérieur de `VPC-TP1`, on crée deux sous-réseaux distincts afin de séparer la surface exposée des ressources internes :

| Nom du sous-réseau    | Rôle                                                                           |    État     |
| :-------------------- | :----------------------------------------------------------------------------- | :---------: |
| `PUBLIC-SUB-VPC-TP1`  | Hébergement des ressources exposées (`web`, passerelle NAT)                    | `Available` |
| `PRIVATE-SUB-VPC-TP1` | Hébergement des ressources internes non exposées (`bdd`, plage `10.0.0.16/28`) | `Available` |

![](Pasted%20image%2020261208100804.png)

## Tables de routage et passerelle Internet

Pour différencier le comportement réseau des deux sous-réseaux, deux tables de routage dédiées sont créées en plus de la table principale par défaut :

| Table de routage          | Sous-réseau associé                                | Principale |
| :------------------------ | :------------------------------------------------- | :--------: |
| `PUBLIC-ROOTING-VPC-TP1`  | `subnet-0142bd770f8a10c0a` (`PUBLIC-SUB-VPC-TP1`)  |    Non     |
| `PRIVATE-ROOTING-VPC-TP1` | `subnet-0ab0b78e51d1478c9` (`PRIVATE-SUB-VPC-TP1`) |    Non     |
| *(Table par défaut)*      | Aucune association explicite                       |    Oui     |

![](Pasted%20image%2020261208100814.png)

On crée ensuite une passerelle Internet (**Internet Gateway**) nommée **`INTERNET-GATEWAY-VPC-TP1`** et on l'attache à `VPC-TP1`. C'est elle qui assure le routage entre le sous-réseau public et Internet via la table `PUBLIC-ROOTING-VPC-TP1`.

![](Pasted%20image%2020261208100824.png)

# Déploiement des instances et accès SSH par rebond

## Création initiale des groupes de sécurité

Avant de lancer les instances EC2, on crée deux groupes de sécurité dans `VPC-TP1` (en plus du groupe `default`) afin d'appliquer le principe du moindre privilège :
- **`GPB-VPC-TP1`** pour les ressources du sous-réseau public.
- **`GPR-VPC-TP1`** pour les ressources du sous-réseau privé.

![](Pasted%20image%2020261208101004.png)

## Lancement des instances `web` et `bdd`

On déploie deux instances EC2 de type `t3.micro` dans la zone de disponibilité `us-east-1a` :
- **`web`**, placée dans le sous-réseau public avec l'adresse IP privée `10.0.0.4` et une IPv4 publique (`54.205.122.159`).
- **`bdd`**, placée dans le sous-réseau privé `PRIVATE-SUB-VPC-TP1` avec l'adresse IP privée **`10.0.0.24`** et aucune adresse IPv4 publique.

![](Pasted%20image%2020261208100848.png)

## Validation du rebond SSH vers le sous-réseau privé

L'instance `bdd` n'ayant pas d'IP publique, elle n'est pas joignable directement depuis Internet. On utilise donc l'instance `web` comme bastion SSH :
1. Connexion SSH depuis le poste local vers l'instance publique `web` :
```bash
ssh ubuntu@54.205.122.159 -i VPC-TP1.pem
```
2. Depuis `web` (`10.0.0.4`), rebond SSH vers l'instance privée `bdd` (`10.0.0.24`) :
```bash
ssh -i ~/.ssh/VPC-TP1.pem ubuntu@10.0.0.24
```

![](Pasted%20image%2020261208100900.png)

**Constat :** La connexion SSH sur `ubuntu@ip-10-0-0-24` (Ubuntu 26.04.1 LTS) fonctionne bien depuis `10.0.0.4`. En revanche, le message d'accueil affiche l'erreur suivante :

```text
Failed to connect to https://changelogs.ubuntu.com/meta-release-lts. Check your Internet connection or proxy settings
```

Cela confirme que le sous-réseau privé est bien isolé : l'instance `bdd` ne dispose d'aucun accès sortant vers Internet tant qu'une passerelle NAT n'est pas configurée.

# Accès sortant du sous-réseau privé (NAT Gateway)

Pour permettre à `bdd` d'accéder à Internet en sortie (mises à jour système, installation de paquets) sans jamais l'exposer aux connexions entrantes, on déploie une **passerelle NAT** publique dans le sous-réseau public :
- **Nom** : `NAT-GATEWAY-VPC-TP1`
- **Type de connectivité** : `Public`
- **Mode de disponibilité** : `Zonal`

![](Pasted%20image%2020261208100836.png)

On met ensuite à jour la table de routage **`PRIVATE-ROOTING-VPC-TP1`** pour router tout le trafic hors VPC (`0.0.0.0/0`) vers la passerelle NAT :

| Destination | Cible | Statut | Rôle |
| :--- | :--- | :---: | :--- |
| `10.0.0.0/24` | `local` | `Actif` | Communications internes au VPC |
| `0.0.0.0/0` | `nat-042eb879d729f3ab8` | `Actif` | Trafic sortant vers Internet via la NAT Gateway |

![](Pasted%20image%2020261208101458.png)

# Surveillance du trafic par IDS (Traffic Mirroring)

## Déploiement de l'instance `ids`

Afin d'analyser le trafic réseau circulant sur l'infrastructure sans se placer en coupure, on déploie une instance dédiée **`ids`**.

![](Pasted%20image%2020261208102652.png)

## Configuration de `Snort` sur l'instance `ids`

Afin de pouvoir détecter les attaques par injection SQL, on installe `Snort` sur l'instance `ids`.

```bash
sudo apt update
sudo apt install build-essential libpcap-dev libpcre3-dev libdumbnet-dev bison flex zlib1g-dev liblzma-dev openssl libssl-dev
sudo DEBIAN_FRONTEND=noninteractive apt install oinkmaster snort snort-rules-default
sudo systemctl enable --now snort
echo 'alert ip any any -> any 80 (msg: "Error Based SQL Injection Detected"; content: "%27"; sid:100000001;)' | sudo tee -a /etc/snort/rules/local.rules
sudo systemctl restart snort
```


## Configuration de la session de mise en miroir

Dans la section **Mise en miroir du trafic (*Traffic Mirroring*)** du VPC, on configure une session permettant de dupliquer le trafic de l'interface réseau de l'instance source vers une cible associée à l'IDS :

| Paramètre                    | Valeur relevée            |
| :--------------------------- | :------------------------ |
| **Nom de la session**        | `TRAFFIC-MONITORING-W...` |
| **Identifiant de session**   | `tms-0fdd0e409d3755b29`   |
| **Source (ENI)**             | `eni-0dc313f562ea5ec14`   |
| **Cible (*Mirror Target*)**  | `tmt-0af3ba8bdba8aa76c`   |
| **Numéro de session**        | `1`                       |
| **Filtre (*Mirror Filter*)** | `tmf-025c669d4499d69...`  |

![](Pasted%20image%2020261208103116.png)

**Remarque sur le filtre (`tmf-025c669d4499d698d`) :** les règles entrantes doivent bien filtrer sur la **plage de ports de destination** (`80` et `443`) et laisser le port source libre (`0.0.0.0/0`), car les requêtes HTTP des clients arrivent depuis un port source éphémère vers le port destination `80` de `web`.

Ce mécanisme permet à la sonde IDS de recevoir une copie passive des paquets définis par le filtre sans impacter la latence ni la disponibilité du trafic applicatif.

# Durcissement des groupes de sécurité

On affine les règles entrantes et sortantes des deux groupes de sécurité (`GPB-VPC-TP1` et `GPR-VPC-TP1`) pour ne laisser passer que les flux strictement nécessaires.

## Groupe de sécurité public : `GPB-VPC-TP1`

### Règles entrantes

| Type    | Protocole | Plage de ports | Source              | Justification                                                            |
| :------ | :-------: | :------------: | :------------------ | :----------------------------------------------------------------------- |
| `SSH`   |   `TCP`   |      `22`      | `185.185.119.35/32` | Administration SSH restreinte à une IP publique autorisée (IP de l'ISEN) |
| `HTTP`  |   `TCP`   |      `80`      | `0.0.0.0/0`         | Accès public au serveur web                                              |
| `HTTPS` |   `TCP`   |     `443`      | `0.0.0.0/0`         | Accès public chiffré au serveur web                                      |

![](Pasted%20image%2020261208104009.png)

### Règles sortantes

| Type | Protocole | Plage de ports | Destination | Justification |
| :--- | :---: | :---: | :--- | :--- |
| `HTTPS` | `TCP` | `443` | `0.0.0.0/0` | Flux sortants HTTPS (téléchargement de paquets, mises à jour) |
| `SSH` | `TCP` | `22` | `10.0.0.16/28` | Rebond SSH autorisé uniquement vers le sous-réseau privé |
| `HTTP` | `TCP` | `80` | `0.0.0.0/0` | Flux sortants HTTP |

**Remarque :** Les règles sortantes HTTP/HTTPS doivent bien cibler `0.0.0.0/0` (et non `GPR-VPC-TP1`) afin que l'instance `web` puisse résoudre et télécharger les paquets nécessaires depuis Internet lors de l'installation du serveur web.

![](Pasted%20image%2020261208105808.png)

## Groupe de sécurité privé : `GPR-VPC-TP1`

### Règles entrantes

| Type | Protocole | Plage de ports | Source | Justification |
| :--- | :---: | :---: | :--- | :--- |
| `SSH` | `TCP` | `22` | `GPB-VPC-TP1` | Seules les instances du groupe public peuvent initier du SSH vers le privé |
| `UDP personnalisé` | `UDP` | `4789` | `GPB-VPC-TP1` | Réception du trafic VXLAN (*Traffic Mirroring*) vers l'instance `ids` |

![](Pasted%20image%2020261208104024.png)

### Règles sortantes

| Type | Protocole | Plage de ports | Destination | Justification |
| :--- | :---: | :---: | :--- | :--- |
| `HTTPS` | `TCP` | `443` | `0.0.0.0/0` | Accès sortant HTTPS via la NAT Gateway |
| `HTTP` | `TCP` | `80` | `0.0.0.0/0` | Accès sortant HTTP via la NAT Gateway |

![](Pasted%20image%2020261208104027.png)

# Configuration des Network ACLs (NACL)

En complément des groupes de sécurité (qui opèrent au niveau des instances et sont *stateful*), on associe une **NACL (*Network Access Control List*)** dédiée à chaque sous-réseau afin de filtrer le trafic à la frontière du sous-réseau.

Les NACL étant **stateless**, il faut autoriser explicitement le trafic retour sur les **ports éphémères (`1024-65535` TCP)** ainsi que le flux **VXLAN (`UDP 4789`)** utilisé par le *Traffic Mirroring*.

## NACL publique : `PUBLIC-NACL-VPC-TP1` (`PUBLIC-SUB-VPC-TP1`)

### Règles entrantes

| Règle | Protocole | Plage de ports | Source | Action | Justification |
| :---: | :---: | :---: | :--- | :---: | :--- |
| `100` | `TCP` | `80` | `0.0.0.0/0` | `Allow` | Trafic HTTP entrant vers `web` |
| `110` | `TCP` | `443` | `0.0.0.0/0` | `Allow` | Trafic HTTPS entrant vers `web` |
| `120` | `TCP` | `22` | `185.185.119.35/32` | `Allow` | Administration SSH depuis l'IP autorisée |
| `130` | `TCP` | `1024-65535` | `0.0.0.0/0` | `Allow` | Trafic retour des connexions sortantes (`web`, NAT Gateway) |
| `140` | `Tout` | `Tout` | `10.0.0.16/28` | `Allow` | Flux sortants du sous-réseau privé transitant par la NAT Gateway |
| `150` | `UDP` | `4789` | `10.0.0.0/24` | `Allow` | Trafic VXLAN (*Traffic Mirroring*) |

### Règles sortantes

| Règle | Protocole | Plage de ports | Destination    | Action  | Justification                                                     |
| :---: | :-------: | :------------: | :------------- | :-----: | :---------------------------------------------------------------- |
| `100` |   `TCP`   |      `80`      | `0.0.0.0/0`    | `Allow` | Requêtes HTTP sortantes (`web` et NAT Gateway)                    |
| `110` |   `TCP`   |     `443`      | `0.0.0.0/0`    | `Allow` | Requêtes HTTPS sortantes (`web` et NAT Gateway)                   |
| `120` |   `TCP`   |      `22`      | `10.0.0.16/28` | `Allow` | Rebond SSH vers le sous-réseau privé                              |
| `130` |   `TCP`   |  `1024-65535`  | `0.0.0.0/0`    | `Allow` | Réponses aux connexions entrantes et retour NAT vers le privé     |
| `140` |   `UDP`   |     `4789`     | `10.0.0.0/24`  | `Allow` | Envoi du trafic VXLAN (*Traffic Mirroring*) vers l'instance `ids` |

## NACL privée : `PRIVATE-NACL-VPC-TP1` (`PRIVATE-SUB-VPC-TP1`)

### Règles entrantes

| Règle | Protocole | Plage de ports | Source | Action | Justification |
| :---: | :---: | :---: | :--- | :---: | :--- |
| `100` | `TCP` | `22` | `10.0.0.0/28` | `Allow` | Rebond SSH entrant depuis le sous-réseau public |
| `110` | `TCP` | `1024-65535` | `0.0.0.0/0` | `Allow` | Trafic retour des requêtes HTTP/HTTPS via la NAT Gateway |
| `120` | `UDP` | `4789` | `10.0.0.0/28` | `Allow` | Réception du trafic VXLAN (*Traffic Mirroring*) sur `ids` |

### Règles sortantes

| Règle | Protocole | Plage de ports | Destination | Action | Justification |
| :---: | :---: | :---: | :--- | :---: | :--- |
| `100` | `TCP` | `80` | `0.0.0.0/0` | `Allow` | Accès HTTP sortant via la NAT Gateway |
| `110` | `TCP` | `443` | `0.0.0.0/0` | `Allow` | Accès HTTPS sortant via la NAT Gateway |
| `120` | `TCP` | `1024-65535` | `10.0.0.0/28` | `Allow` | Trafic retour de la session SSH vers `web` |

# Déploiement et validation applicative (DVWA)

Une fois le routage et les règles de filtrage validés, on installe l'application **DVWA (*Damn Vulnerable Web Application*)** sur l'instance `web`. L'accès depuis un navigateur externe sur l'IP publique de l'instance (`http://54.205.122.159/DVWA/login.php`) affiche correctement la page d'authentification.

![](Pasted%20image%2020261208105750.png)

Cela confirme le bon fonctionnement de l'ensemble de la chaîne : résolution de la route publique via `INTERNET-GATEWAY-VPC-TP1`, filtrage entrant sur le port TCP 80 par `GPB-VPC-TP1`, et capacité de l'instance `web` à récupérer ses dépendances en sortie.

## Décapsulation VXLAN et validation de la détection Snort

Une fois l'application web en ligne, on valide la détection sur `ids`. AWS *Traffic Mirroring* encapsulant les paquets copiés dans du **VXLAN (`UDP 4789`)**, on crée une interface virtuelle `vxlan0` sur `ids` et on passe `-k none` à `Snort` afin d'ignorer les checksums TCP invalidés par l'offloading réseau EC2 :

```bash
sudo ip link add vxlan0 type vxlan id 16511041 dev ens5 dstport 4789
sudo ip link set vxlan0 up
sudo systemctl stop snort
sudo snort -A console -q -k none -c /etc/snort/snort.conf -i vxlan0
```

En envoyant une requête contenant `%27` sur le port `80` de `web` (`curl "http://54.205.122.159/DVWA/login.php?id=%27"`), on observe bien le paquet dans le tunnel VXLAN (`tcpdump -i ens5 -nn udp port 4789`) puis le déclenchement immédiat de la règle Snort :

```text
12/08-13:30:44.693810  [**] [1:100000001:0] Error Based SQL Injection Detected [**] [Priority: 0] {TCP} 185.185.119.35:61876 -> 10.0.0.4:80
12/08-13:30:47.148344  [**] [1:100000001:0] Error Based SQL Injection Detected [**] [Priority: 0] {TCP} 185.185.119.35:61877 -> 10.0.0.4:80
```

![](Pasted%20image%2020261208143150.png)

# Automatisation via un script python

On a pu automatiser ce déploiement via un script python (`deploy_vpc_tp1.py`) disponible en annexe en utilisant le module `boto3`. Les arguments suivants sont disponibles :

| Argument | Valeur par défaut | Description |
| :--- | :--- | :--- |
| `--suffix` | `VPC-TP1` | Suffixe de nommage appliqué à l'ensemble des ressources (ex. `VPC-TP1-PY`) |
| `--region` | `us-east-1` | Région AWS cible |
| `--az` | `us-east-1a` | Zone de disponibilité des sous-réseaux |
| `--ssh-cidr` | `185.185.119.35/32` | Plage IP autorisée en SSH entrant sur le groupe public |
| `--source-eni` | `None` | Identifiant de l'ENI source à mettre en miroir (ex. interface de `web`) |
| `--target-eni` | `None` | Identifiant de l'ENI cible du mirroring (ex. interface de `ids`) |

## Fonctionnement et choix techniques

Le script déploie uniquement la couche réseau de l'infrastructure (sans les instances EC2) dans l'ordre des dépendances AWS :
1. **VPC et sous-réseaux** : création du VPC (`10.0.0.0/24` avec activation du support et des noms d'hôtes DNS), du sous-réseau public (`10.0.0.0/28` avec attribution automatique d'IP publique) et du sous-réseau privé (`10.0.0.16/28`).
2. **Connectivité Internet et routage** : création et attachement de l'Internet Gateway, allocation d'une Elastic IP pour la NAT Gateway publique (avec attente de l'état `available`), puis création et association des tables de routage publique (`0.0.0.0/0 -> IGW`) et privée (`0.0.0.0/0 -> NAT`).
3. **Groupes de sécurité** : lors de la création d'un Security Group via l'API EC2, AWS ajoute automatiquement une règle sortante permissive (`0.0.0.0/0` sur tous les protocoles). Le script la révoque explicitement (`revoke_security_group_egress`) avant d'appliquer les règles restrictives du TP sur `GPB-<suffix>` et `GPR-<suffix>`.
4. **Network ACLs (NACL)** : création de `PUBLIC-NACL-<suffix>` et `PRIVATE-NACL-<suffix>` puis remplacement des associations par défaut des sous-réseaux (`replace_network_acl_association`). Les NACL étant *stateless*, les plages de ports éphémères (`1024-65535` TCP) sont ouvertes pour le trafic retour, ainsi que le port `UDP 4789` (VXLAN) utilisé par AWS pour le *Traffic Mirroring*.
5. **Traffic Mirroring** : création systématique du *Traffic Mirror Filter* (`TRAFFIC-FILTER-<suffix>`) en entrée et en sortie. La création de la cible et de la session exigeant les ENI des instances `ids` et `web`, elles sont créées automatiquement si `--source-eni` et `--target-eni` sont renseignés.

## Exemple d'exécution

L'environnement virtuel Python est géré avec `uv` dans `.venv` :

```bash
(CIPA 5) (base) ╭─ 👨‍💼 **felixmarquet** at 💻 **MacBook-Pro-de-Felix** in 📁 **ISEN/Sécurité dans le cloud/CIPA 5** on (🌿 **main** **•2** **✗****)**
╰─**λ** .venv/bin/python deploy_vpc_tp1.py --suffix VPC-TP1-PY
[+] VPC créé (VPC-TP1-PY) : vpc-0a2b7979273d86952 (10.0.0.0/24)
[+] Sous-réseau public (PUBLIC-SUB-VPC-TP1-PY) : subnet-0c1e81be1281c00fb (10.0.0.0/28)
[+] Sous-réseau privé  (PRIVATE-SUB-VPC-TP1-PY) : subnet-0f14b100b51678be0 (10.0.0.16/28)
[+] Internet Gateway attachée (INTERNET-GATEWAY-VPC-TP1-PY) : igw-0e72d7a118813da6a
[*] Création de la NAT Gateway nat-0bd5cf4ae2d59b4f0 (attente disponibilité)...
[+] NAT Gateway disponible (NAT-GATEWAY-VPC-TP1-PY) : nat-0bd5cf4ae2d59b4f0 (EIP: eipalloc-0d442a1795734d9c9)
[+] Table de routage publique (PUBLIC-ROOTING-VPC-TP1-PY)  : rtb-02b777e9d2af70804 -> igw-0e72d7a118813da6a
[+] Table de routage privée   (PRIVATE-ROOTING-VPC-TP1-PY) : rtb-0ac01e2c4ee7aa248 -> nat-0bd5cf4ae2d59b4f0
[+] Security Group public (GPB-VPC-TP1-PY) : sg-01f2796ef6f8b5fd3
[+] Security Group privé  (GPR-VPC-TP1-PY) : sg-0ec5f99ae4a985c8f
[+] NACL publique (PUBLIC-NACL-VPC-TP1-PY)  : acl-07b1e7292feda6b69 -> subnet-0c1e81be1281c00fb
[+] NACL privée   (PRIVATE-NACL-VPC-TP1-PY) : acl-0695514aebe580e94 -> subnet-0f14b100b51678be0
[+] Traffic Mirror Filter créé (TRAFFIC-FILTER-VPC-TP1-PY) : tmf-0a3619342c09d2b58
[!] Traffic Mirror Target/Session non créées : aucune ENI source/cible fournie (les instances EC2 ne sont pas créées par ce script). Relancer avec --source-eni <eni-web> --target-eni <eni-ids> si besoin.

=== Récapitulatif de l'infrastructure créée (VPC-TP1-PY) ===
VPC                    : vpc-0a2b7979273d86952
Subnet public          : subnet-0c1e81be1281c00fb
Subnet privé           : subnet-0f14b100b51678be0
Internet Gateway       : igw-0e72d7a118813da6a
NAT Gateway / EIP      : nat-0bd5cf4ae2d59b4f0 / eipalloc-0d442a1795734d9c9
Route table publique   : rtb-02b777e9d2af70804
Route table privée     : rtb-0ac01e2c4ee7aa248
Security Group public  : sg-01f2796ef6f8b5fd3
Security Group privé   : sg-0ec5f99ae4a985c8f
NACL publique          : acl-07b1e7292feda6b69
NACL privée            : acl-0695514aebe580e94
Traffic Mirror Filter  : tmf-0a3619342c09d2b58
```

# Synthèse et bilan de sécurité

| Composant / Flux | Configuration mise en place | Niveau de maîtrise |
| :--- | :--- | :--- |
| Cloisonnement réseau (`VPC-TP1`) | Séparation en deux sous-réseaux (`PUBLIC-SUB-VPC-TP1` / `PRIVATE-SUB-VPC-TP1`) | Isolé |
| Accès entrant web (`web`) | Ports TCP 80 et 443 ouverts sur `0.0.0.0/0` via `GPB-VPC-TP1` | Contrôlé |
| Administration SSH externe | Port TCP 22 restreint à `185.185.119.35/32` sur `GPB-VPC-TP1` | Restreint |
| Administration de `bdd` | Aucune IP publique ; rebond SSH obligatoire depuis `GPB-VPC-TP1` vers `10.0.0.16/28` | Hermétique depuis Internet |
| Accès Internet sortant de `bdd` | Route `0.0.0.0/0` vers `NAT-GATEWAY-VPC-TP1` et sortie HTTP/HTTPS uniquement | Maîtrisé |
| Supervision réseau | Session Traffic Mirroring `tms-0fdd0e409d3755b29` vers l'instance `ids` | Actif (passif hors coupure) |
| Filtrage périmétrique (NACL) | `PUBLIC-NACL-VPC-TP1` et `PRIVATE-NACL-VPC-TP1` (*stateless* : ports éphémères + `UDP 4789`) | Défense en profondeur |

Ce TP permet de mettre en pratique les mécanismes fondamentaux de sécurisation d'un VPC AWS : isolation stricte des ressources internes dans un sous-réseau privé sans IP publique, contrôle fin des flux entrants et sortants par référencement croisé de groupes de sécurité, accès sortant maîtrisé via une passerelle NAT, et visibilité réseau passive grâce au *Traffic Mirroring*.

# Annexe

```Python
#!/usr/bin/env python3
"""Automatisation du déploiement réseau du VPC AWS (TP 1)."""

import argparse
import boto3
from botocore.exceptions import ClientError

DEFAULT_REGION = "us-east-1"
DEFAULT_AZ = "us-east-1a"
DEFAULT_SSH_CIDR = "185.185.119.35/32"
DEFAULT_SUFFIX = "VPC-TP1"

VPC_CIDR = "10.0.0.0/24"
PUBLIC_SUBNET_CIDR = "10.0.0.0/28"
PRIVATE_SUBNET_CIDR = "10.0.0.16/28"


def _tags(resource_type: str, name: str) -> list[dict]:
    """Construit une TagSpecification AWS standard avec le tag Name."""
    return [
        {
            "ResourceType": resource_type,
            "Tags": [{"Key": "Name", "Value": name}],
        }
    ]


def create_vpc(ec2, suffix: str) -> str:
    """Crée le VPC et active le support DNS."""
    resp = ec2.create_vpc(
        CidrBlock=VPC_CIDR,
        TagSpecifications=_tags("vpc", suffix),
    )
    vpc_id = resp["Vpc"]["VpcId"]
    ec2.get_waiter("vpc_available").wait(VpcIds=[vpc_id])

    ec2.modify_vpc_attribute(VpcId=vpc_id, EnableDnsSupport={"Value": True})
    ec2.modify_vpc_attribute(VpcId=vpc_id, EnableDnsHostnames={"Value": True})
    print(f"[+] VPC créé ({suffix}) : {vpc_id} ({VPC_CIDR})")
    return vpc_id


def create_subnets(ec2, vpc_id: str, az: str, suffix: str) -> tuple[str, str]:
    """Crée les sous-réseaux public et privé dans le VPC."""
    pub = ec2.create_subnet(
        VpcId=vpc_id,
        CidrBlock=PUBLIC_SUBNET_CIDR,
        AvailabilityZone=az,
        TagSpecifications=_tags("subnet", f"PUBLIC-SUB-{suffix}"),
    )
    pub_id = pub["Subnet"]["SubnetId"]
    ec2.modify_subnet_attribute(SubnetId=pub_id, MapPublicIpOnLaunch={"Value": True})

    priv = ec2.create_subnet(
        VpcId=vpc_id,
        CidrBlock=PRIVATE_SUBNET_CIDR,
        AvailabilityZone=az,
        TagSpecifications=_tags("subnet", f"PRIVATE-SUB-{suffix}"),
    )
    priv_id = priv["Subnet"]["SubnetId"]

    print(f"[+] Sous-réseau public (PUBLIC-SUB-{suffix}) : {pub_id} ({PUBLIC_SUBNET_CIDR})")
    print(f"[+] Sous-réseau privé  (PRIVATE-SUB-{suffix}) : {priv_id} ({PRIVATE_SUBNET_CIDR})")
    return pub_id, priv_id


def create_internet_gateway(ec2, vpc_id: str, suffix: str) -> str:
    """Crée l'Internet Gateway et l'attache au VPC."""
    igw = ec2.create_internet_gateway(
        TagSpecifications=_tags("internet-gateway", f"INTERNET-GATEWAY-{suffix}")
    )
    igw_id = igw["InternetGateway"]["InternetGatewayId"]
    ec2.attach_internet_gateway(InternetGatewayId=igw_id, VpcId=vpc_id)
    print(f"[+] Internet Gateway attachée (INTERNET-GATEWAY-{suffix}) : {igw_id}")
    return igw_id


def create_nat_gateway(ec2, public_subnet_id: str, suffix: str) -> tuple[str, str]:
    """Alloue une Elastic IP puis crée la NAT Gateway dans le sous-réseau public."""
    eip = ec2.allocate_address(
        Domain="vpc",
        TagSpecifications=_tags("elastic-ip", f"EIP-NAT-{suffix}"),
    )
    alloc_id = eip["AllocationId"]

    nat = ec2.create_nat_gateway(
        SubnetId=public_subnet_id,
        AllocationId=alloc_id,
        ConnectivityType="public",
        TagSpecifications=_tags("natgateway", f"NAT-GATEWAY-{suffix}"),
    )
    nat_id = nat["NatGateway"]["NatGatewayId"]
    print(f"[*] Création de la NAT Gateway {nat_id} (attente disponibilité)...")
    ec2.get_waiter("nat_gateway_available").wait(NatGatewayIds=[nat_id])
    print(f"[+] NAT Gateway disponible (NAT-GATEWAY-{suffix}) : {nat_id} (EIP: {alloc_id})")
    return nat_id, alloc_id


def configure_route_tables(
    ec2,
    vpc_id: str,
    pub_subnet_id: str,
    priv_subnet_id: str,
    igw_id: str,
    nat_id: str,
    suffix: str,
) -> tuple[str, str]:
    """Crée et associe les tables de routage publique et privée."""
    pub_rt = ec2.create_route_table(
        VpcId=vpc_id,
        TagSpecifications=_tags("route-table", f"PUBLIC-ROOTING-{suffix}"),
    )
    pub_rt_id = pub_rt["RouteTable"]["RouteTableId"]
    ec2.create_route(
        RouteTableId=pub_rt_id,
        DestinationCidrBlock="0.0.0.0/0",
        GatewayId=igw_id,
    )
    ec2.associate_route_table(RouteTableId=pub_rt_id, SubnetId=pub_subnet_id)

    priv_rt = ec2.create_route_table(
        VpcId=vpc_id,
        TagSpecifications=_tags("route-table", f"PRIVATE-ROOTING-{suffix}"),
    )
    priv_rt_id = priv_rt["RouteTable"]["RouteTableId"]
    ec2.create_route(
        RouteTableId=priv_rt_id,
        DestinationCidrBlock="0.0.0.0/0",
        NatGatewayId=nat_id,
    )
    ec2.associate_route_table(RouteTableId=priv_rt_id, SubnetId=priv_subnet_id)

    print(f"[+] Table de routage publique (PUBLIC-ROOTING-{suffix})  : {pub_rt_id} -> {igw_id}")
    print(f"[+] Table de routage privée   (PRIVATE-ROOTING-{suffix}) : {priv_rt_id} -> {nat_id}")
    return pub_rt_id, priv_rt_id


def _replace_default_egress(ec2, sg_id: str, permissions: list[dict]) -> None:
    """Supprime la règle sortante par défaut (0.0.0.0/0 all) et applique celles du TP."""
    ec2.revoke_security_group_egress(
        GroupId=sg_id,
        IpPermissions=[{"IpProtocol": "-1", "IpRanges": [{"CidrIp": "0.0.0.0/0"}]}],
    )
    ec2.authorize_security_group_egress(GroupId=sg_id, IpPermissions=permissions)


def create_security_groups(
    ec2, vpc_id: str, ssh_cidr: str, suffix: str
) -> tuple[str, str]:
    """Crée GPB-<suffix> (public) et GPR-<suffix> (privé) avec les règles du TP1."""
    gpb_name = f"GPB-{suffix}"
    gpr_name = f"GPR-{suffix}"

    gpb = ec2.create_security_group(
        GroupName=gpb_name,
        Description="Public",
        VpcId=vpc_id,
        TagSpecifications=_tags("security-group", gpb_name),
    )
    gpb_id = gpb["GroupId"]

    ec2.authorize_security_group_ingress(
        GroupId=gpb_id,
        IpPermissions=[
            {
                "IpProtocol": "tcp",
                "FromPort": 22,
                "ToPort": 22,
                "IpRanges": [{"CidrIp": ssh_cidr, "Description": "SSH admin ISEN"}],
            },
            {
                "IpProtocol": "tcp",
                "FromPort": 80,
                "ToPort": 80,
                "IpRanges": [{"CidrIp": "0.0.0.0/0", "Description": "HTTP public"}],
            },
            {
                "IpProtocol": "tcp",
                "FromPort": 443,
                "ToPort": 443,
                "IpRanges": [{"CidrIp": "0.0.0.0/0", "Description": "HTTPS public"}],
            },
        ],
    )
    _replace_default_egress(
        ec2,
        gpb_id,
        [
            {
                "IpProtocol": "tcp",
                "FromPort": 80,
                "ToPort": 80,
                "IpRanges": [{"CidrIp": "0.0.0.0/0", "Description": "HTTP sortant"}],
            },
            {
                "IpProtocol": "tcp",
                "FromPort": 443,
                "ToPort": 443,
                "IpRanges": [{"CidrIp": "0.0.0.0/0", "Description": "HTTPS sortant"}],
            },
            {
                "IpProtocol": "tcp",
                "FromPort": 22,
                "ToPort": 22,
                "IpRanges": [
                    {"CidrIp": PRIVATE_SUBNET_CIDR, "Description": "Rebond SSH prive"}
                ],
            },
        ],
    )

    gpr = ec2.create_security_group(
        GroupName=gpr_name,
        Description="prive",
        VpcId=vpc_id,
        TagSpecifications=_tags("security-group", gpr_name),
    )
    gpr_id = gpr["GroupId"]

    ec2.authorize_security_group_ingress(
        GroupId=gpr_id,
        IpPermissions=[
            {
                "IpProtocol": "tcp",
                "FromPort": 22,
                "ToPort": 22,
                "UserIdGroupPairs": [
                    {"GroupId": gpb_id, "Description": f"SSH depuis {gpb_name}"}
                ],
            },
            {
                "IpProtocol": "udp",
                "FromPort": 4789,
                "ToPort": 4789,
                "UserIdGroupPairs": [
                    {
                        "GroupId": gpb_id,
                        "Description": f"Traffic Mirroring VXLAN depuis {gpb_name}",
                    }
                ],
            },
        ],
    )
    _replace_default_egress(
        ec2,
        gpr_id,
        [
            {
                "IpProtocol": "tcp",
                "FromPort": 80,
                "ToPort": 80,
                "IpRanges": [{"CidrIp": "0.0.0.0/0", "Description": "HTTP via NAT"}],
            },
            {
                "IpProtocol": "tcp",
                "FromPort": 443,
                "ToPort": 443,
                "IpRanges": [{"CidrIp": "0.0.0.0/0", "Description": "HTTPS via NAT"}],
            },
        ],
    )

    print(f"[+] Security Group public ({gpb_name}) : {gpb_id}")
    print(f"[+] Security Group privé  ({gpr_name}) : {gpr_id}")
    return gpb_id, gpr_id


def _add_nacl_rules(ec2, nacl_id: str, rules: list[dict]) -> None:
    """Ajoute une liste de règles stateless à une NACL."""
    for rule in rules:
        kwargs = {
            "NetworkAclId": nacl_id,
            "RuleNumber": rule["number"],
            "Protocol": rule["protocol"],
            "RuleAction": rule.get("action", "allow"),
            "Egress": rule["egress"],
            "CidrBlock": rule["cidr"],
        }
        if "port_range" in rule:
            kwargs["PortRange"] = rule["port_range"]
        ec2.create_network_acl_entry(**kwargs)


def _associate_nacl_to_subnet(ec2, nacl_id: str, subnet_id: str) -> None:
    """Remplace l'association NACL courante d'un sous-réseau par la nouvelle NACL."""
    resp = ec2.describe_network_acls(
        Filters=[{"Name": "association.subnet-id", "Values": [subnet_id]}]
    )
    for nacl in resp["NetworkAcls"]:
        for assoc in nacl["Associations"]:
            if assoc["SubnetId"] == subnet_id:
                ec2.replace_network_acl_association(
                    AssociationId=assoc["NetworkAclAssociationId"],
                    NetworkAclId=nacl_id,
                )
                return


def configure_nacls(
    ec2,
    vpc_id: str,
    pub_subnet_id: str,
    priv_subnet_id: str,
    ssh_cidr: str,
    suffix: str,
) -> tuple[str, str]:
    """Crée et associe des NACL stateless cohérentes avec les flux du TP1."""
    pub_nacl = ec2.create_network_acl(
        VpcId=vpc_id,
        TagSpecifications=_tags("network-acl", f"PUBLIC-NACL-{suffix}"),
    )
    pub_nacl_id = pub_nacl["NetworkAcl"]["NetworkAclId"]

    # NACL stateless : autorise les flux entrants/sortants + ports éphémères de retour
    # ainsi que le trafic provenant du sous-réseau privé traversant la NAT Gateway.
    _add_nacl_rules(
        ec2,
        pub_nacl_id,
        [
            {"number": 100, "protocol": "6", "egress": False, "cidr": "0.0.0.0/0", "port_range": {"From": 80, "To": 80}},
            {"number": 110, "protocol": "6", "egress": False, "cidr": "0.0.0.0/0", "port_range": {"From": 443, "To": 443}},
            {"number": 120, "protocol": "6", "egress": False, "cidr": ssh_cidr, "port_range": {"From": 22, "To": 22}},
            {"number": 130, "protocol": "6", "egress": False, "cidr": "0.0.0.0/0", "port_range": {"From": 1024, "To": 65535}},
            {"number": 140, "protocol": "-1", "egress": False, "cidr": PRIVATE_SUBNET_CIDR},
            {"number": 150, "protocol": "17", "egress": False, "cidr": VPC_CIDR, "port_range": {"From": 4789, "To": 4789}},
            {"number": 100, "protocol": "6", "egress": True, "cidr": "0.0.0.0/0", "port_range": {"From": 80, "To": 80}},
            {"number": 110, "protocol": "6", "egress": True, "cidr": "0.0.0.0/0", "port_range": {"From": 443, "To": 443}},
            {"number": 120, "protocol": "6", "egress": True, "cidr": PRIVATE_SUBNET_CIDR, "port_range": {"From": 22, "To": 22}},
            {"number": 130, "protocol": "6", "egress": True, "cidr": "0.0.0.0/0", "port_range": {"From": 1024, "To": 65535}},
            {"number": 140, "protocol": "17", "egress": True, "cidr": VPC_CIDR, "port_range": {"From": 4789, "To": 4789}},
        ],
    )
    _associate_nacl_to_subnet(ec2, pub_nacl_id, pub_subnet_id)

    priv_nacl = ec2.create_network_acl(
        VpcId=vpc_id,
        TagSpecifications=_tags("network-acl", f"PRIVATE-NACL-{suffix}"),
    )
    priv_nacl_id = priv_nacl["NetworkAcl"]["NetworkAclId"]

    _add_nacl_rules(
        ec2,
        priv_nacl_id,
        [
            {"number": 100, "protocol": "6", "egress": False, "cidr": PUBLIC_SUBNET_CIDR, "port_range": {"From": 22, "To": 22}},
            {"number": 110, "protocol": "6", "egress": False, "cidr": "0.0.0.0/0", "port_range": {"From": 1024, "To": 65535}},
            {"number": 120, "protocol": "17", "egress": False, "cidr": PUBLIC_SUBNET_CIDR, "port_range": {"From": 4789, "To": 4789}},
            {"number": 100, "protocol": "6", "egress": True, "cidr": "0.0.0.0/0", "port_range": {"From": 80, "To": 80}},
            {"number": 110, "protocol": "6", "egress": True, "cidr": "0.0.0.0/0", "port_range": {"From": 443, "To": 443}},
            {"number": 120, "protocol": "6", "egress": True, "cidr": PUBLIC_SUBNET_CIDR, "port_range": {"From": 1024, "To": 65535}},
        ],
    )
    _associate_nacl_to_subnet(ec2, priv_nacl_id, priv_subnet_id)

    print(f"[+] NACL publique (PUBLIC-NACL-{suffix})  : {pub_nacl_id} -> {pub_subnet_id}")
    print(f"[+] NACL privée   (PRIVATE-NACL-{suffix}) : {priv_nacl_id} -> {priv_subnet_id}")
    return pub_nacl_id, priv_nacl_id


def configure_traffic_mirroring(
    ec2,
    suffix: str,
    source_eni_id: str | None = None,
    target_eni_id: str | None = None,
) -> dict[str, str | None]:
    """Crée le Traffic Mirror Filter et, si les ENI sont fournies, la Target et la Session."""
    tm_filter = ec2.create_traffic_mirror_filter(
        Description=f"Filtre mirroring {suffix} (HTTP/HTTPS)",
        TagSpecifications=_tags("traffic-mirror-filter", f"TRAFFIC-FILTER-{suffix}"),
    )
    filter_id = tm_filter["TrafficMirrorFilter"]["TrafficMirrorFilterId"]

    for rule_num, port, label in ((100, 80, "HTTP"), (200, 443, "HTTPS")):
        ec2.create_traffic_mirror_filter_rule(
            TrafficMirrorFilterId=filter_id,
            TrafficDirection="ingress",
            RuleNumber=rule_num,
            RuleAction="accept",
            Protocol=6,
            DestinationPortRange={"FromPort": port, "ToPort": port},
            SourceCidrBlock="0.0.0.0/0",
            DestinationCidrBlock="0.0.0.0/0",
            Description=f"{label} entrant",
        )
        ec2.create_traffic_mirror_filter_rule(
            TrafficMirrorFilterId=filter_id,
            TrafficDirection="egress",
            RuleNumber=rule_num,
            RuleAction="accept",
            Protocol=6,
            SourcePortRange={"FromPort": port, "ToPort": port},
            SourceCidrBlock="0.0.0.0/0",
            DestinationCidrBlock="0.0.0.0/0",
            Description=f"{label} sortant",
        )
    print(f"[+] Traffic Mirror Filter créé (TRAFFIC-FILTER-{suffix}) : {filter_id}")

    target_id = None
    session_id = None

    if target_eni_id:
        tm_target = ec2.create_traffic_mirror_target(
            NetworkInterfaceId=target_eni_id,
            Description=f"Cible IDS {suffix}",
            TagSpecifications=_tags("traffic-mirror-target", f"TRAFFIC-TARGET-IDS-{suffix}"),
        )
        target_id = tm_target["TrafficMirrorTarget"]["TrafficMirrorTargetId"]
        print(f"[+] Traffic Mirror Target créée (TRAFFIC-TARGET-IDS-{suffix}) : {target_id} (ENI {target_eni_id})")

    if source_eni_id and target_id:
        tm_session = ec2.create_traffic_mirror_session(
            NetworkInterfaceId=source_eni_id,
            TrafficMirrorTargetId=target_id,
            TrafficMirrorFilterId=filter_id,
            SessionNumber=1,
            Description=f"Session monitoring web -> ids ({suffix})",
            TagSpecifications=_tags(
                "traffic-mirror-session", f"TRAFFIC-MONITORING-WEB-{suffix}"
            ),
        )
        session_id = tm_session["TrafficMirrorSession"]["TrafficMirrorSessionId"]
        print(f"[+] Traffic Mirror Session créée (TRAFFIC-MONITORING-WEB-{suffix}) : {session_id}")
    else:
        print(
            "[!] Traffic Mirror Target/Session non créées : aucune ENI source/cible "
            "fournie (les instances EC2 ne sont pas créées par ce script). "
            "Relancer avec --source-eni <eni-web> --target-eni <eni-ids> si besoin."
        )

    return {"filter_id": filter_id, "target_id": target_id, "session_id": session_id}


def parse_args() -> argparse.Namespace:
    """Analyse les arguments CLI optionnels."""
    parser = argparse.ArgumentParser(
        description="Déploie l'infrastructure réseau AWS du TP1 (VPC, subnets, routes, IGW, NAT, SG, NACL, mirroring)."
    )
    parser.add_argument("--suffix", default=DEFAULT_SUFFIX, help="Suffixe de nommage des ressources (défaut: VPC-TP1)")
    parser.add_argument("--region", default=DEFAULT_REGION, help="Région AWS (défaut: us-east-1)")
    parser.add_argument("--az", default=DEFAULT_AZ, help="Zone de disponibilité (défaut: us-east-1a)")
    parser.add_argument("--ssh-cidr", default=DEFAULT_SSH_CIDR, help="CIDR autorisé en SSH entrant")
    parser.add_argument("--source-eni", default=None, help="ENI source à mettre en miroir (ex: web)")
    parser.add_argument("--target-eni", default=None, help="ENI cible du mirroring (ex: ids)")
    return parser.parse_args()


def main() -> None:
    """Point d'entrée principal du déploiement réseau."""
    args = parse_args()
    suffix = args.suffix
    ec2 = boto3.client("ec2", region_name=args.region)

    try:
        vpc_id = create_vpc(ec2, suffix)
        pub_sub_id, priv_sub_id = create_subnets(ec2, vpc_id, args.az, suffix)
        igw_id = create_internet_gateway(ec2, vpc_id, suffix)
        nat_id, eip_alloc_id = create_nat_gateway(ec2, pub_sub_id, suffix)
        pub_rt_id, priv_rt_id = configure_route_tables(
            ec2, vpc_id, pub_sub_id, priv_sub_id, igw_id, nat_id, suffix
        )
        gpb_id, gpr_id = create_security_groups(ec2, vpc_id, args.ssh_cidr, suffix)
        pub_nacl_id, priv_nacl_id = configure_nacls(
            ec2, vpc_id, pub_sub_id, priv_sub_id, args.ssh_cidr, suffix
        )
        mirror = configure_traffic_mirroring(ec2, suffix, args.source_eni, args.target_eni)

        print(f"\n=== Récapitulatif de l'infrastructure créée ({suffix}) ===")
        print(f"VPC                    : {vpc_id}")
        print(f"Subnet public          : {pub_sub_id}")
        print(f"Subnet privé           : {priv_sub_id}")
        print(f"Internet Gateway       : {igw_id}")
        print(f"NAT Gateway / EIP      : {nat_id} / {eip_alloc_id}")
        print(f"Route table publique   : {pub_rt_id}")
        print(f"Route table privée     : {priv_rt_id}")
        print(f"Security Group public  : {gpb_id}")
        print(f"Security Group privé   : {gpr_id}")
        print(f"NACL publique          : {pub_nacl_id}")
        print(f"NACL privée            : {priv_nacl_id}")
        print(f"Traffic Mirror Filter  : {mirror['filter_id']}")
        if mirror["target_id"]:
            print(f"Traffic Mirror Target  : {mirror['target_id']}")
        if mirror["session_id"]:
            print(f"Traffic Mirror Session : {mirror['session_id']}")
    except ClientError as exc:
        print(f"[ERREUR AWS] {exc}")
        raise


if __name__ == "__main__":
    main()
```