pipeline {
    agent any

    environment {
        IMAGE = "varshini018/flappy:latest"
        K8S_MANIFEST_DIR = "k8s"
    }

    stages {

        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Build Docker Image') {
            steps {
                bat "docker build -t %IMAGE% ."
            }
        }

        stage('Smoke Test') {
            steps {
                bat "docker run --rm %IMAGE% echo image ok"
            }
        }

        stage('Docker Login (Hardcoded)') {
            steps {
                echo "Logging into Docker Hub (hardcoded)"
                bat 'docker login -u varshini018 -p Varshini9'
            }
        }

        stage('Push Image') {
            steps {
                bat "docker push %IMAGE%"
            }
        }

        stage('Deploy to Kubernetes') {
            steps {
                echo "Deploying to Kubernetes"
                bat "kubectl apply -f %K8S_MANIFEST_DIR%\\pvc.yaml || echo pvc skipped"
                bat "kubectl set image deployment/flappy-deploy flappy=%IMAGE% --record || kubectl apply -f %K8S_MANIFEST_DIR%\\deployment.yaml"
                bat "kubectl apply -f %K8S_MANIFEST_DIR%\\service.yaml"
            }
        }
    }

    post {
        always {
            bat "docker image prune -f || echo prune skipped"
        }
    }
}
