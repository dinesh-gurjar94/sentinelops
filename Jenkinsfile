
pipeline {
    agent {
        label 'dragon'
    }

    options {
        skipDefaultCheckout(true)
        disableConcurrentBuilds()
        timeout(time: 20, unit: 'MINUTES')
        buildDiscarder(logRotator(numToKeepStr: '5'))
    }

    stages {

        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Environment Verification') {
            steps {
                sh '''
                    echo "Checking build environment"
                    hostname
                    whoami
                    git --version
                    docker --version
                    docker info --format '{{.ServerVersion}}'
                '''
            }
        }
        stage('Secret Scanning - Gitleaks') {
    steps {
        sh '''
            docker run --rm \
            -v "$WORKSPACE:/repo:ro" \
            ghcr.io/gitleaks/gitleaks:v8.24.2 \
            git /repo --redact --exit-code 1
        '''
    }
}
        stage('SAST - Bandit') {
    steps {
        sh '''
            docker run --rm \
            -v "$WORKSPACE/application:/app:ro" \
            -w /app \
            python:3.12-slim \
            sh -c "pip install --no-cache-dir bandit==1.8.6 && bandit -r app.py -ll"
        '''
    }
}
        stage('Dependency Security - pip-audit') {
    steps {
        sh '''
            docker run --rm \
            -v "$WORKSPACE/application:/app:ro" \
            -w /app \
            python:3.12-slim \
            sh -c "pip install --no-cache-dir pip-audit==2.9.0 && pip-audit -r requirements.txt"
        '''
    }
}
        stage('Automated Testing') {
            steps {
                sh '''
                    docker run --rm \
                    -v "$WORKSPACE/application:/app:ro" \
                    -w /app \
                    python:3.12-slim \
                    sh -c "pip install --no-cache-dir -r requirements.txt -r requirements-dev.txt && python -m pytest -v -p no:cacheprovider"
                '''
            }
        }

        stage('Docker Build') {
            steps {
                sh '''
                    docker build \
                    -t sentinelops:${BUILD_NUMBER} \
                    ./application
                '''
            }
        }
stage('Container Security - Trivy') {
    steps {
        sh '''
            docker run --rm \
                -v /var/run/docker.sock:/var/run/docker.sock \
                -v trivy-cache:/root/.cache/trivy \
                aquasec/trivy:0.69.3 image \
                --scanners vuln \
                --severity HIGH,CRITICAL \
                --format json \
                sentinelops:${BUILD_NUMBER} > trivy-report.json

            docker run --rm \
                -v /var/run/docker.sock:/var/run/docker.sock \
                -v trivy-cache:/root/.cache/trivy \
                aquasec/trivy:0.69.3 image \
                --scanners vuln \
                --severity CRITICAL \
                --exit-code 1 \
                sentinelops:${BUILD_NUMBER}

            docker run --rm \
                -v /var/run/docker.sock:/var/run/docker.sock \
                -v trivy-cache:/root/.cache/trivy \
                aquasec/trivy:0.69.3 image \
                --scanners vuln \
                --severity HIGH \
                --ignore-unfixed \
                --exit-code 1 \
                sentinelops:${BUILD_NUMBER}
        '''
    }
    post {
        always {
            archiveArtifacts artifacts: 'trivy-report.json', allowEmptyArchive: true
        }
    }
}
    }stage('Push to AWS ECR') {
    steps {
        sh '''
            set -eu

            AWS_REGION=ap-south-1

            AWS_ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)

            ECR_REGISTRY="${AWS_ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com"

            ECR_REPOSITORY=sentinelops

            IMAGE_URI="${ECR_REGISTRY}/${ECR_REPOSITORY}:${BUILD_NUMBER}"

            echo "Authenticating with AWS ECR"

            aws ecr get-login-password --region "$AWS_REGION" | docker login --username AWS --password-stdin "$ECR_REGISTRY"

            echo "Tagging Docker image"

            docker tag "sentinelops:${BUILD_NUMBER}" "$IMAGE_URI"

            echo "Publishing image to AWS ECR"

            docker push "$IMAGE_URI"

            echo "Published successfully: $IMAGE_URI"
        '''
    }
}

    post {
        success {
            echo 'SentinelOps CI pipeline successful!'
        }

        failure {
            echo 'Pipeline failed. Check console output.'
        }
    }
}
