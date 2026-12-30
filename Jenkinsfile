// ============================================================
// Jenkinsfile — NoteKeeper CI/CD Pipeline
// ============================================================
// Stages:
//   1. Checkout       — clone source code
//   2. Install        — create virtualenv & install dependencies
//   3. Run Tests      — Django unit tests
//   4. Build Image    — docker build
//   5. Push Image     — push to Docker Hub
//   6. Deploy         — SSH into EC2 and redeploy
// ============================================================
//
// Required Jenkins credentials (Manage Jenkins → Credentials):
//   DOCKERHUB_CREDENTIALS  — Username/Password for Docker Hub
//   EC2_SSH_KEY            — SSH Private Key for your EC2 instance
//
// Required Jenkins environment variables (or configure in pipeline):
//   DOCKERHUB_USERNAME     — your Docker Hub username
//   EC2_HOST               — public IP or hostname of your EC2 instance
//   EC2_USER               — EC2 SSH user (e.g. ubuntu, ec2-user)
// ============================================================

pipeline {
    agent any

    environment {
        IMAGE_NAME      = "${env.DOCKERHUB_USERNAME}/notekeeper"
        IMAGE_TAG       = "${env.BUILD_NUMBER}"
        CONTAINER_NAME  = "notekeeper-app"
    }

    stages {

        stage('Checkout') {
            steps {
                echo '📥 Checking out source code...'
                checkout scm
            }
        }

        stage('Install Dependencies') {
            steps {
                echo '📦 Installing Python dependencies...'
                sh '''
                    python3 -m venv venv
                    . venv/bin/activate
                    pip install --upgrade pip
                    pip install -r requirements.txt
                '''
            }
        }

        stage('Run Tests') {
            steps {
                echo '🧪 Running Django unit tests...'
                sh '''
                    . venv/bin/activate
                    python manage.py test notesapp --verbosity=2
                '''
            }
            post {
                failure {
                    echo '❌ Tests failed. Stopping pipeline.'
                }
            }
        }

        stage('Build Docker Image') {
            steps {
                echo "🐳 Building Docker image: ${IMAGE_NAME}:${IMAGE_TAG}"
                sh "docker build -t ${IMAGE_NAME}:${IMAGE_TAG} ."
                sh "docker tag  ${IMAGE_NAME}:${IMAGE_TAG} ${IMAGE_NAME}:latest"
            }
        }

        stage('Push to Docker Hub') {
            steps {
                echo '📤 Pushing image to Docker Hub...'
                withCredentials([usernamePassword(
                    credentialsId: 'DOCKERHUB_CREDENTIALS',
                    usernameVariable: 'DOCKERHUB_USER',
                    passwordVariable: 'DOCKERHUB_PASS'
                )]) {
                    sh 'echo "$DOCKERHUB_PASS" | docker login -u "$DOCKERHUB_USER" --password-stdin'
                    sh "docker push ${IMAGE_NAME}:${IMAGE_TAG}"
                    sh "docker push ${IMAGE_NAME}:latest"
                }
            }
        }

        stage('Deploy to EC2') {
            steps {
                echo "🚀 Deploying to EC2: ${env.EC2_HOST}"
                withCredentials([sshUserPrivateKey(
                    credentialsId: 'EC2_SSH_KEY',
                    keyFileVariable: 'SSH_KEY'
                )]) {
                    sh """
                        ssh -o StrictHostKeyChecking=no -i \$SSH_KEY ${env.EC2_USER}@${env.EC2_HOST} '
                            docker pull ${IMAGE_NAME}:latest
                            docker stop ${CONTAINER_NAME} || true
                            docker rm   ${CONTAINER_NAME} || true
                            docker run -d \\
                                --name ${CONTAINER_NAME} \\
                                --restart unless-stopped \\
                                -p 8000:8000 \\
                                --env-file /home/${env.EC2_USER}/.env \\
                                ${IMAGE_NAME}:latest
                            echo "✅ Deployment complete."
                        '
                    """
                }
            }
        }
    }

    post {
        always {
            echo '🧹 Cleaning up local Docker images...'
            sh "docker rmi ${IMAGE_NAME}:${IMAGE_TAG} || true"
            sh 'docker logout || true'
            cleanWs()
        }
        success {
            echo '✅ Pipeline completed successfully!'
        }
        failure {
            echo '❌ Pipeline failed. Check the logs above.'
        }
    }
}
