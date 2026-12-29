
pipeline {
    agent any

    stages {
        stage('Start') {
            steps {
                echo 'Starting AI Failure Analyzer failure test...'
            }
        }

        stage('Install Dependencies') {
            steps {
                sh '''
                    python3 -m venv .venv
                    .venv/bin/python -m pip install -r requirements.txt
                '''
            }
        }

        stage('Automated Tests') {
            steps {
                sh '.venv/bin/python -m pytest -v'
            }
        }

        stage('Docker Build Failure Test') {
            steps {
                script {
                    def status = sh(
                        script: '''
                            cat > Dockerfile.test <<'EOF'
FROM python:3.12-slim
WORKDIR /app
RUN echo "Simulating a Docker build failure" && exit 1
EOF

                            set +e
                            docker build --no-cache --progress=plain \
                                -f Dockerfile.test \
                                -t ai-failure-analyzer:failure-test . \
                                > docker-build-failure.log 2>&1

                            BUILD_STATUS=$?
                            cat docker-build-failure.log
                            echo "Docker build exit code: $BUILD_STATUS"
                            exit $BUILD_STATUS
                        ''',
                        returnStatus: true
                    )

                    if (status != 0) {
                        error("Expected Docker build failure detected: ${status}")
                    }
                }
            }
        }
    }

    post {
        failure {
            echo 'Docker build failed! Sending actual failure logs to Gemini...'

            sh '''
                mkdir -p reports

                python3 - <<'PY'
import json
import urllib.request
from pathlib import Path

log_file = Path("docker-build-failure.log")
logs = log_file.read_text() if log_file.exists() else "Docker failure log not found."

data = json.dumps({"log_text": logs}).encode("utf-8")

request = urllib.request.Request(
    "http://localhost:8000/api/analyze",
    data=data,
    headers={"Content-Type": "application/json"},
    method="POST"
)

try:
    with urllib.request.urlopen(request, timeout=120) as response:
        result = json.loads(response.read().decode())

    Path("reports/ai-analysis.json").write_text(
        json.dumps(result, indent=4)
    )

    print("AI report generated successfully.")
    print(json.dumps(result, indent=4))

except Exception as error:
    print(f"AI analysis could not be completed: {error}")
PY
            '''

            archiveArtifacts artifacts: 'docker-build-failure.log,reports/ai-analysis.json',
                allowEmptyArchive: true
        }
    }
}

