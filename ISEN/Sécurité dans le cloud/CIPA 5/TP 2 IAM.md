<div style="height: 86vh; display: flex; flex-direction: column; justify-content: space-between; text-align: center;">

<div>

![](Logo%20ISEN%20Ouest.png)

<p style="font-size: 1.1em; text-transform: uppercase; letter-spacing: 2px; color: #555; margin-top: 15px; margin-bottom: 0;">ISEN Yncréa Ouest</p>
<p style="font-size: 0.95em; color: #777; margin-top: 5px;">Majeure Cybersécurité - Sécurité dans le cloud</p>
</div>
  <div style="margin: auto 0; padding: 20px 0;">
    <h1 style="font-size: 2.6em; font-weight: 800; border-bottom: none; margin-bottom: 15px;">Rapport de Travaux Pratiques</h1>
    <h3 style="font-size: 1.45em; font-weight: normal; color: #444; border-bottom: none; margin-top: 0;">TP 2 - Identity and Access Management (IAM)</h3>
    <hr style="width: 35%; margin: 25px auto; border: 1px solid #999;">
    <p style="font-size: 1.05em; color: #666; font-style: italic;">AWS CLI • Utilisateurs & Clés d'accès • Politiques JSON • Rôles & Relation de confiance • STS AssumeRole • Automatisation Python (boto3)</p>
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
          <strong style="font-size: 1.1em;">09 décembre 2026</strong><br>
          <span style="color: #666;">Année académique 2026-2027</span>
        </td>
      </tr>
    </table>
  </div>
</div>

<div style="page-break-after: always; break-after: page;"></div>

```table-of-contents
title: Sommaire
style: nestedList
minLevel: 0
maxLevel: 0
includeLinks: true
hideWhenEmpty: false
debugInConsole: false
```

<div style="page-break-after: always; break-after: page;"></div>

## Prérequis : Configuration d'AWS CLI

Configuration du profil par défaut pour l'utilisateur principal `felix.marquet` (région `us-east-1`, format `json`) :

```bash
aws configure
```

![709](Pasted%20image%2020261209140003.png)

---

## Question 1 : Création d'une secret-access-key pour l'utilisateur principal

> *Créer une `secret-access-key` pour votre compte principal (`felix.marquet`), la sauvegarder dans `ma-cle.txt` et vérifier sa création.*

```bash
aws iam create-access-key --user-name felix.marquet > ma-cle.txt
aws iam list-access-keys --user-name felix.marquet
```

- Clé créée et active : `AKIA2CGK3UZ7GBDVGW42`.

![](Pasted%20image%2020261209140208.png)

---

## Question 2 : Création du sous-compte `felix.marquet.souscompte`

> *Créer un sous-compte `felix.marquet.souscompte`, récupérer son ARN et générer une clé d'accès dans `cle-souscompte.txt`.*

```bash
aws iam create-user --user-name felix.marquet.souscompte
aws iam create-access-key --user-name felix.marquet.souscompte > cle-souscompte.txt
```

- **ARN du sous-compte** : `arn:aws:iam::691915171454:user/felix.marquet.souscompte`
- **Clé créée** : `AKIA2CGK3UZ7I3NWS55H`

![](Pasted%20image%2020261209140242.png)

![](Pasted%20image%2020261209140328.png)

---

## Question 3 : Politique `felix-marquet-asmrole` et attachement au sous-compte

> *Créer la politique `felix-marquet-asmrole` autorisant `sts:AssumeRole` sur le rôle `felix-marquet-role`, l'attacher à `felix.marquet.souscompte` et vérifier l'attachement.*

1. Création du fichier `asmrole.json` autorisant `sts:AssumeRole` sur `arn:aws:iam::691915171454:role/felix-marquet-role`.
2. Création de la politique, attachement au sous-compte et vérification :

```bash
aws iam create-policy --policy-name felix-marquet-asmrole --policy-document file://asmrole.json
aws iam attach-user-policy --user-name felix.marquet.souscompte --policy-arn arn:aws:iam::691915171454:policy/felix-marquet-asmrole
aws iam list-attached-user-policies --user-name felix.marquet.souscompte
```

- **ARN de la politique** : `arn:aws:iam::691915171454:policy/felix-marquet-asmrole`

![](Pasted%20image%2020261209140757.png)

![](Pasted%20image%2020261209140812.png)

![](Pasted%20image%2020261209141025.png)

![](Pasted%20image%2020261209141013.png)

---

## Question 4 : Relation de confiance et création du rôle `felix-marquet-role`

> *Définir la relation de confiance (`trust.json`) permettant au sous-compte d'assumer le rôle, créer le rôle `felix-marquet-role` et vérifier sa création.*

1. Création du fichier `trust.json` avec `Principal` = `arn:aws:iam::691915171454:user/felix.marquet.souscompte` et `Action` = `sts:AssumeRole`.
2. Création et vérification du rôle :

```bash
aws iam create-role --role-name felix-marquet-role --assume-role-policy-document file://trust.json
aws iam get-role --role-name felix-marquet-role
```

- **ARN du rôle** : `arn:aws:iam::691915171454:role/felix-marquet-role`

![](Pasted%20image%2020261209141112.png)

![](Pasted%20image%2020261209141051.png)

![](Pasted%20image%2020261209141101.png)

---

## Question 5 : Politique `felix-marquet-listecles` et attachement au rôle

> *Créer la politique `felix-marquet-listecles` autorisant `iam:ListAccessKeys` sur le compte principal, l'attacher au rôle `felix-marquet-role` et vérifier l'attachement.*

1. Création du fichier `listecles.json` autorisant `iam:ListAccessKeys` sur `arn:aws:iam::691915171454:user/felix.marquet`.
2. Création de la politique, attachement au rôle et vérification :

```bash
aws iam create-policy --policy-name felix-marquet-listecles --policy-document file://listecles.json
aws iam attach-role-policy --role-name felix-marquet-role --policy-arn arn:aws:iam::691915171454:policy/felix-marquet-listecles
aws iam list-attached-role-policies --role-name felix-marquet-role
```

- **ARN de la politique** : `arn:aws:iam::691915171454:policy/felix-marquet-listecles`

![](Pasted%20image%2020261209141227.png)

![](Pasted%20image%2020261209141151.png)

![](Pasted%20image%2020261209141213.png)

---

## Question 6 : Bascule vers le sous-compte et test de listing des clés

> *Basculer sur le sous-compte (`--profile sub`), vérifier l'identité active et tenter de lister les clés d'accès de `felix.marquet`. Que constatez-vous ?*

```bash
aws configure --profile sub
aws sts get-caller-identity --profile sub
aws iam list-access-keys --user-name felix.marquet --profile sub
```

- **Constat** : L'identité active est bien `felix.marquet.souscompte`, mais `list-access-keys` échoue avec une erreur **`AccessDenied`**. Le sous-compte ne possède pas directement la permission `iam:ListAccessKeys` ; il doit d'abord assumer le rôle `felix-marquet-role`.

![](Pasted%20image%2020261209141521.png)

![](Pasted%20image%2020261209141500.png)

---

## Question 7 : Commande pour assumer un rôle IAM

> *Quelle commande permet d'assumer un rôle IAM via AWS STS et de sauvegarder les identifiants temporaires ?*

```bash
aws sts assume-role \
  --role-arn arn:aws:iam::691915171454:role/felix-marquet-role \
  --role-session-name tp \
  --profile sub > identifiants-role.txt
```

![](Pasted%20image%2020261209141646.png)

---

## Question 8 : Export des identifiants temporaires et nouveau test

> *Exporter les variables d'environnement issues de `identifiants-role.txt`, vérifier l'identité active et relancer `list-access-keys` sur `felix.marquet`. Que constatez-vous ?*

```bash
export AWS_ACCESS_KEY_ID="..."
export AWS_SECRET_ACCESS_KEY="..."
export AWS_SESSION_TOKEN="..."

aws sts get-caller-identity
aws iam list-access-keys --user-name felix.marquet
```

- **Constat** : L'identité active est désormais `arn:aws:iam::691915171454:assumed-role/felix-marquet-role/tp`. La commande `list-access-keys` réussit et retourne les deux clés actives de `felix.marquet` (`AKIA2CGK3UZ7BPBX6QLF` et `AKIA2CGK3UZ7GBDVGW42`).

![](Pasted%20image%2020261209141828.png)

![](Pasted%20image%2020261209141750.png)

![](Pasted%20image%2020261209141816.png)

---

## Question 9 : Automatisation complète en Python (`boto3`)

> *Écrire un script Python permettant d'automatiser l'ensemble des étapes précédentes.*

```Python
import json
import time

import boto3

iam = boto3.client("iam")
acct = boto3.client("sts").get_caller_identity()["Account"]

nom, pre = "marquet", "felix"
user = f"{pre}.{nom}.souscomptepython"
role = f"{pre}-{nom}-role-py"
target_user = f"{pre}.{nom}"  # compte dont on liste les clés

# 1. Sous-compte + clé d'accès
iam.create_user(UserName=user)
key = iam.create_access_key(UserName=user)["AccessKey"]

# 2. Politique "peut assumer le rôle" attachée au sous-compte
asm = {
    "Version": "2012-10-17",
    "Statement": [{
        "Effect": "Allow",
        "Action": "sts:AssumeRole",
        "Resource": f"arn:aws:iam::{acct}:role/{role}",
    }],
}
p1 = iam.create_policy(
    PolicyName=f"{pre}-{nom}-asmrole-py", PolicyDocument=json.dumps(asm)
)["Policy"]["Arn"]
iam.attach_user_policy(UserName=user, PolicyArn=p1)

# 3. Rôle avec relation de confiance envers le sous-compte
trust = {
    "Version": "2012-10-17",
    "Statement": [{
        "Effect": "Allow",
        "Principal": {"AWS": f"arn:aws:iam::{acct}:user/{user}"},
        "Action": "sts:AssumeRole",
    }],
}
for _ in range(10):
    try:
        iam.create_role(RoleName=role, AssumeRolePolicyDocument=json.dumps(trust))
        break
    except iam.exceptions.MalformedPolicyDocumentException:
        time.sleep(3)  # attend la propagation IAM sinon ça crash (:sweatsmile:)
else:
    raise SystemExit("Le rôle n'a pas pu être créé")

# 4. Politique "lister les clés" attachée au rôle
lst = {
    "Version": "2012-10-17",
    "Statement": [{
        "Effect": "Allow",
        "Action": "iam:ListAccessKeys",
        "Resource": f"arn:aws:iam::{acct}:user/{target_user}",
    }],
}
p2 = iam.create_policy(
    PolicyName=f"{pre}-{nom}-listecles-py", PolicyDocument=json.dumps(lst)
)["Policy"]["Arn"]
iam.attach_role_policy(RoleName=role, PolicyArn=p2)

# 5. Test : le sous-compte assume le rôle puis liste les clés
time.sleep(10)  # propagation IAM de la clé du sous-compte
sts = boto3.client(
    "sts",
    aws_access_key_id=key["AccessKeyId"],
    aws_secret_access_key=key["SecretAccessKey"],
)
for _ in range(10):
    try:
        c = sts.assume_role(
            RoleArn=f"arn:aws:iam::{acct}:role/{role}", RoleSessionName="tp-py"
        )["Credentials"]
        break
    except sts.exceptions.ClientError:
        time.sleep(3)
else:
    raise SystemExit("assume_role a échoué")

iam2 = boto3.client(
    "iam",
    aws_access_key_id=c["AccessKeyId"],
    aws_secret_access_key=c["SecretAccessKey"],
    aws_session_token=c["SessionToken"],
)
print(iam2.list_access_keys(UserName=target_user)["AccessKeyMetadata"])
```
