// Declarative pipeline that works on Windows (bat) and Linux (sh) Jenkins agents.
def run(String cmd) {
    if (isUnix()) { sh cmd } else { bat cmd }
}

pipeline {
    agent any

    options {
        timestamps()
        buildDiscarder(logRotator(numToKeepStr: '10'))
    }

    stages {
        stage('Checkout') {
            steps { checkout scm }
        }

        stage('Install dependencies') {
            steps {
                script {
                    if (isUnix()) {
                        sh 'python3 -m venv venv && . venv/bin/activate && pip install -r requirements.txt'
                    } else {
                        bat 'python -m venv venv && venv\\Scripts\\python -m pip install -r requirements.txt'
                    }
                }
            }
        }

        stage('Run tests') {
            steps {
                script {
                    def py = isUnix() ? 'venv/bin/python' : 'venv\\Scripts\\python'
                    run("${py} -m pytest --junitxml=test-results.xml --cov=app --cov-report=xml")
                }
            }
            post {
                always { junit allowEmptyResults: true, testResults: 'test-results.xml' }
            }
        }

        stage('Build Docker image') {
            steps { run("docker build -t campus-helpdesk:${env.BUILD_NUMBER} -t campus-helpdesk:latest .") }
        }

        stage('Deploy with Docker Compose') {
            when { expression { env.BRANCH_NAME == null || env.BRANCH_NAME == 'main' } }
            steps { run('docker compose up -d --build') }
        }
    }

    post {
        success { echo 'Pipeline succeeded.' }
        failure { echo 'Pipeline failed. Check the test report and console output.' }
    }
}
