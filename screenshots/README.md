# Captures d'ecran a realiser (Projet 2 — CI/CD Jenkins)

Placer ici les captures d'ecran suivantes (au format PNG).
Jenkins : http://localhost:8081 (job `flask-cicd`, lance via `setup-jenkins.ps1`).

1. `01-jenkins-stageview.png` — Stage View du build : les 8 stages tous verts
   (Checkout, Install, Test, Build, Push, Pull, Deploy, Verify).
2. `02-jenkins-test-report.png` — rapport JUnit dans Jenkins : tests pytest passes.
3. `03-jenkins-build-push.png` — console output des stages Build + Push
   (`docker build` avec 2 tags, `docker push $IMAGE:$TAG` et `latest`).
4. `04-dockerhub-repo.png` — depot Docker Hub `hachemite/flask-cicd-app`
   avec les tags `latest` et le numero de build.
5. `05-jenkins-pull.png` — console output du stage Pull (validation que
   l'image est bien publiee sur Docker Hub).
6. `06-docker-ps-deploy.png` — `docker ps` sur l'hote montrant le conteneur
   `flask-cicd-app` lance par le pipeline, port 5000.
7. `07-jenkins-verify.png` — stage Verify reussi dans la console
   (`{"status":"ok"}` via docker exec).
8. `08-health-5000.png` — reponse de http://localhost:5000/health.
9. `09-jenkins-credentials.png` — page Credentials : `dockerhub-creds`
   (type Username with password, mot de passe masque).
10. `10-job-config-scm.png` — configuration du job : Pipeline script from SCM,
    URL GitHub, branche `*/main`, Script Path `Jenkinsfile`.
11. `16-jenkins-security.png` — console output du stage **Security**
    (bandit : analyse statique du code ; Trivy : vulnerabilites de l'image).

## Correspondance avec la presentation Beamer

Copier ensuite dans `../presentation/screenshots/` :
- `04-dockerhub-repo.png` -> `17-dockerhub-repo.png`
- `07-jenkins-verify.png` -> `19-jenkins-verify.png`
- `16-jenkins-security.png` -> `16-jenkins-security.png` (tel quel)

(nommer les fichiers exactement comme reference dans `presentation/main.tex`).
![alt text](image.png)