// Pipeline CI/CD declaratif : build, test, image Docker, push Docker Hub, deploy, verify
pipeline {
    agent any

    environment {
        IMAGE     = 'hachemite/flask-cicd-app'
        TAG       = "${env.BUILD_NUMBER}"
        CONTAINER = 'flask-cicd-app'
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Install') {
            steps {
                sh '''
                    python3 -m venv venv
                    . venv/bin/activate
                    pip install -r requirements.txt
                '''
            }
        }

        stage('Test') {
            steps {
                sh '. venv/bin/activate && pytest --junitxml=report.xml'
            }
            post {
                always {
                    junit 'report.xml'
                }
            }
        }

        stage('Build') {
            steps {
                sh 'docker build -t $IMAGE:$TAG -t $IMAGE:latest .'
            }
        }

        stage('Push') {
            steps {
                withCredentials([usernamePassword(
                        credentialsId: 'dockerhub-creds',
                        usernameVariable: 'DH_USER',
                        passwordVariable: 'DH_PASS')]) {
                    sh '''
                        echo "$DH_PASS" | docker login -u "$DH_USER" --password-stdin
                        docker push $IMAGE:$TAG
                        docker push $IMAGE:latest
                    '''
                }
            }
        }

        stage('Pull') {
            steps {
                sh '''
                    docker rmi $IMAGE:$TAG || true
                    docker rmi $IMAGE:latest || true
                    docker pull $IMAGE:$TAG
                '''
            }
        }

        stage('Deploy') {
            steps {
                sh '''
                    docker rm -f $CONTAINER || true
                    docker run -d --name $CONTAINER -p 5000:5000 $IMAGE:$TAG
                '''
            }
        }

        stage('Verify') {
            steps {
                // Test depuis l'INTERIEUR du conteneur (conteneur frere, pas localhost Jenkins)
                sh '''
                    for i in $(seq 1 10); do
                        if docker exec $CONTAINER python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://localhost:5000/health').status==200 else 1)"; then
                            echo "Application en bonne sante (essai $i/10)"
                            exit 0
                        fi
                        echo "Essai $i/10 echoue, nouvel essai dans 2 s..."
                        sleep 2
                    done
                    echo "ECHEC : /health n'a jamais repondu 200 apres 10 essais"
                    exit 1
                '''
            }
        }
    }

    post {
        always {
            sh 'docker logout || true'
        }
    }
}
