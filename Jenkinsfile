```groovy
pipeline {
    agent any

    stages {
        stage('Start') {
            steps {
                echo 'Starting AI CI/CD Failure Analyzer...'
            }
        }

        stage('Install Dependencies') {
            steps {
                sh '''
                    python3 -m venv .venv
                    .venv/bin/pip install -r requirements.txt
                    .venv/bin/pip install pytest
                '''
            }
        }

        stage('Automated Tests') {
            steps {
                sh '''
                    .venv/bin/python -m pytest -v
                '''
            }
        }

        stage('Docker Build') {
            steps {
                sh '''
                    /usr/bin/docker build \
                        --progress=plain \
                        -t ai-failure-analyzer:latest .
                '''
            }
        }
    }

    post {
        success {
            echo 'SUCCESS: All tests passed and Docker image built successfully!'
        }

        failure {
            echo 'Pipeline failed. Please check the Jenkins console logs.'
        }

        always {
            echo 'AI CI/CD Failure Analyzer pipeline execution finished.'
        }
    }
}
```
