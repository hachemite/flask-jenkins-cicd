# flask-jenkins-cicd — Pipeline CI/CD avec Jenkins et Docker

Projet 2 : pipeline CI/CD complet pour une application Flask, avec **Jenkins**
(execute dans un conteneur Docker ayant acces au Docker de l'hote), tests
**pytest**, construction et publication d'une image sur **Docker Hub**,
déploiement et vérification automatique.

## Fonctionnement du pipeline

```
+----------+   +---------+   +------+   +-------+   +----------+   +------+   +------+   +--------+   +--------+
| Checkout |-->| Install |-->| Test |-->| Build |-->| Security |-->| Push |-->| Pull |-->| Deploy |-->| Verify |
|   scm    |   |  venv   |   |pytest|   |docker |   |bandit +  |   |Docker|   |image |   | run    |   | /health|
+----------+   +---------+   +------+   +-------+   | Trivy    |   +------+   +------+   +--------+   +--------+
                                                    +----------+
```

1. **Checkout** — récupération du code depuis GitHub (`checkout scm`).
2. **Install** — venv Python + `pip install -r requirements.txt`.
3. **Test** — `pytest --junitxml=report.xml`, rapport JUnit publie dans Jenkins.
4. **Build** — `docker build` avec deux tags : `$BUILD_NUMBER` et `latest`.
5. **Security** — scan DevSecOps de l'image avant publication : **bandit**
   (SAST, analyse statique du code Python) et **Trivy** (vulnerabilites
   HIGH/CRITICAL de l'image, via le socket Docker monte). Non bloquant ici ;
   `trivy --exit-code 1` le rend bloquant (build echoue si CVE critiques).
6. **Push** — connexion Docker Hub via `withCredentials` (ID `dockerhub-creds`,
   configure dans l'UI Jenkins, aucun secret dans le depot), push des deux tags.
7. **Pull** — suppression des tags locaux puis `docker pull` depuis Docker Hub
   (valide que l'image est bien publiee).
8. **Deploy** — `docker rm -f` puis `docker run -d -p 5000:5000`.
9. **Verify** — 10 essais (2 s d'intervalle) de `docker exec ... python -c ...`
   qui interroge `http://localhost:5000/health` DEPUIS le conteneur (conteneur
   frere : on ne curl pas localhost depuis Jenkins). Echec du build si jamais OK.

## Volet DevSecOps

Le stage `Security` (insere entre `Build` et `Push`) applique le principe
**shift-left** : la securite est verifiee avant la publication, pas apres.

| Outil | Type | Ce qu'il detecte |
|---|---|---|
| `bandit` | SAST | mauvaises pratiques Python (imports dangereux, cles en dur...) |
| `Trivy` | scan d'image | CVE (vulnerabilites connues) HIGH/CRITICAL de la base et des paquets |

Mode actuel : **detectif** (rapport dans la console Jenkins, build toujours vert).
Mode bloquant possible : `trivy image --exit-code 1 --severity CRITICAL`
fait echouer le pipeline si une CVE critique est presente — aucune image
vulnerable n'atteint alors Docker Hub. Les secrets, eux, ne transitent jamais
par le depot : uniquement `withCredentials` (`dockerhub-creds`).

En fin de build : `docker logout`.

## Installation de Jenkins dans Docker

Jenkins doit pouvoir manipuler Docker : on utilise une image personnalisee
(`Dockerfile.jenkins`) qui ajoute le CLI Docker, Python3 et curl a Jenkins LTS,
et on monte le socket Docker de l'hote dans le conteneur.

```bash
# 1. Construire l'image Jenkins personnalisee
docker build -t jenkins-docker -f Dockerfile.jenkins .

# 2. Lancer Jenkins sur le port 8081 de l'hote, avec le socket Docker monte
docker run -d --name jenkins-docker \
  -p 8081:8080 -p 50000:50000 \
  -v jenkins_home:/var/jenkins_home \
  -v /var/run/docker.sock:/var/run/docker.sock \
  jenkins-docker

# 3. Recuperer le mot de passe administrateur initial
docker exec jenkins-docker cat /var/jenkins_home/secrets/initialAdminPassword
```

Jenkins est accessible sur **http://localhost:8081**.

## Configuration des identifiants Docker Hub (dans l'UI Jenkins)

1. `Manage Jenkins` -> `Credentials` -> `System` -> `Global credentials` -> `Add Credentials`.
2. Type : **Username with password**.
3. ID : **dockerhub-creds** (c'est cet ID qui est reference dans le Jenkinsfile).
4. Username : votre nom d'utilisateur Docker Hub ; Password : votre mot de passe
   ou token d'acces Docker Hub.
5. **Aucun secret n'est ecrit dans le depot** : le pipeline y accede uniquement
   via `withCredentials(credentialsId: 'dockerhub-creds')`.

## Creation du job

1. `Nouvelle tache` -> type **Pipeline**.
2. Section `Pipeline` -> Definition : **Pipeline script from SCM**.
3. SCM : Git -> URL du depot GitHub.
4. Branch : `*/main`.
5. Script Path : `Jenkinsfile`.

## Depannnage (troubleshooting)

| Probleme | Cause probable / solution |
|---|---|
| `permission denied ... docker.sock` | Le conteneur Jenkins n'est pas root ou le socket n'est pas monte : utiliser `Dockerfile.jenkins` (USER root) et l'option `-v /var/run/docker.sock:/var/run/docker.sock`. |
| `docker: not found` dans le pipeline | L'image Jenkins personnalisee n'a pas ete utilisee : reconstruire avec `Dockerfile.jenkins`. |
| Echec du `docker login` | Identifiant `dockerhub-creds` absent ou incorrect dans Jenkins. |
| Le build s'arrete a `Test` | Regarder le rapport JUnit dans l'interface Jenkins pour voir les tests pytest en echec. |
| Echec a l'etape `Verify` | L'application n'a pas demarre : consulter `docker logs flask-cicd-app` ; le port 5000 est peut-etre deja utilise. |
| `Pull` echoue | L'image n'a pas ete poussee : verifier l'etape `Push` et le nom du depot Docker Hub `hachemite/flask-cicd-app`. |

## Structure du projet

```
flask-jenkins-cicd/
├── app.py               # Application Flask (/, /health)
├── test_app.py          # Tests pytest (test_client)
├── requirements.txt     # flask, gunicorn, pytest
├── Dockerfile           # Image de l'application (gunicorn, port 5000)
├── .dockerignore
├── .gitignore
├── Jenkinsfile          # Pipeline declaratif (9 stages, dont Security)
├── Dockerfile.jenkins   # Jenkins LTS + docker.io + python3 (USER root)
└── README.md
```
