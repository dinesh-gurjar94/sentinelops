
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
