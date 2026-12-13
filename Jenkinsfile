
pipeline {
    agent {
        label 'dragon'
    }

    options {
        timestamps()
        timeout(time: 30, unit: 'MINUTES')
        disableConcurrentBuilds()
        skipDefaultCheckout(true)
    }

    environment {
        AWS_REGION = 'ap-south-1'
        ECR_REPOSITORY = 'sentinelops'
        IMAGE_NAME = 'sentinelops'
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
                    aws --version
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
                    docker build --pull \
                        -t ${IMAGE_NAME}:${BUILD_NUMBER} \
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
                        ${IMAGE_NAME}:${BUILD_NUMBER} > trivy-report.json

                    docker run --rm \
                        -v /var/run/docker.sock:/var/run/docker.sock \
                        -v trivy-cache:/root/.cache/trivy \
                        aquasec/trivy:0.69.3 image \
                        --scanners vuln \
                        --severity CRITICAL \
                        --exit-code 1 \
                        ${IMAGE_NAME}:${BUILD_NUMBER}

                    docker run --rm \
                        -v /var/run/docker.sock:/var/run/docker.sock \
                        -v trivy-cache:/root/.cache/trivy \
                        aquasec/trivy:0.69.3 image \
                        --scanners vuln \
                        --severity HIGH \
                        --ignore-unfixed \
                        --exit-code 1 \
                        ${IMAGE_NAME}:${BUILD_NUMBER}
                '''
            }

            post {
                always {
                    archiveArtifacts artifacts: 'trivy-report.json',
                                     allowEmptyArchive: true
                }
            }
        }

        stage('AWS ECR Authentication') {
            steps {
                sh '''
                    set -eu

                    AWS_ACCOUNT_ID=$(aws sts get-caller-identity \
                        --query Account --output text)

                    ECR_REGISTRY="${AWS_ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com"

                    aws ecr get-login-password \
                        --region "$AWS_REGION" > .ecr-password

                    trap 'rm -f .ecr-password' EXIT

                    docker login \
                        --username AWS \
                        --password-stdin "$ECR_REGISTRY" < .ecr-password
                '''
            }
        }

        stage('Push to AWS ECR') {
            steps {
                sh '''
                    set -eu

                    AWS_ACCOUNT_ID=$(aws sts get-caller-identity \
                        --query Account --output text)

                    ECR_REGISTRY="${AWS_ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com"

                    ECR_IMAGE="${ECR_REGISTRY}/${ECR_REPOSITORY}:${BUILD_NUMBER}"

                    docker tag \
                        "${IMAGE_NAME}:${BUILD_NUMBER}" \
                        "$ECR_IMAGE"

                    docker push "$ECR_IMAGE"

                    echo "Image successfully pushed to AWS ECR"
                    echo "$ECR_IMAGE"
                '''
            }
        }
    }

    post {
        success {
            echo 'SentinelOps CI/CD pipeline completed successfully.'
        }

        failure {
            echo 'Pipeline failed. Check console output.'
        }

        always {
            sh '''
                rm -f .ecr-password

                AWS_ACCOUNT_ID=$(aws sts get-caller-identity \
                    --query Account --output text 2>/dev/null) || exit 0

                ECR_REGISTRY="${AWS_ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com"

                docker logout "$ECR_REGISTRY" || true
            '''
            echo 'SentinelOps pipeline execution completed.'
        }
    }
}
