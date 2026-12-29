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

        stage('Docker Build Failure Test') {
            steps {
                script {
                    def buildStatus = sh(
                        script: '''
                            cat > Dockerfile.test <<'EOF'
FROM python:3.12-slim
WORKDIR /app
RUN echo "Simulating a Docker build failure" && exit 1
EOF

                            set +e

                            /usr/bin/docker build \
                                --no-cache \
                                --progress=plain \
                                -f Dockerfile.test \
                                -t ai-failure-analyzer:test . \
                                > docker-build-failure.log 2>&1

                            BUILD_STATUS=$?

                            cat docker-build-failure.log

                            echo "Docker build exit code: $BUILD_STATUS"

                            exit $BUILD_STATUS
                        ''',
                        returnStatus: true
                    )

                    if (buildStatus != 0) {
                        error("Expected Docker build failure detected: ${buildStatus}")
                    }
                }
            }
        }
    }

    post {
        failure {
            echo 'Failure detected! Sending Docker logs to AI Analyzer...'

            sh '''
                mkdir -p reports

                .venv/bin/python - <<'PY'
import json
import urllib.request
from pathlib import Path

log_file = Path("docker-build-failure.log")

if log_file.exists():
    log_text = log_file.read_text()
else:
    log_text = "Docker build log file was not found."

payload = json.dumps({
    "log_text": log_text
}).encode("utf-8")

request = urllib.request.Request(
    "http://localhost:8000/api/analyze",
    data=payload,
    headers={"Content-Type": "application/json"},
    method="POST"
)

try:
    with urllib.request.urlopen(request, timeout=120) as response:
        result = json.loads(response.read().decode("utf-8"))

    report = {
        "project": "AI CI/CD Failure Analyzer",
        "basic_analysis": result.get("basic_analysis"),
        "ai_analysis": result.get("ai_analysis"),
        "docker_build_logs": log_text
    }

    Path("reports/ai-analysis.json").write_text(
        json.dumps(report, indent=4)
    )

    print("\\nAI ANALYSIS REPORT")
    print(json.dumps(report, indent=4))

except Exception as error:
    print("Could not contact AI Analyzer:", error)
    raise
PY
            '''

            archiveArtifacts artifacts: 'docker-build-failure.log,reports/ai-analysis.json',
                             allowEmptyArchive: true
        }

        success {
            echo 'Pipeline completed successfully!'
        }

        always {
            echo 'AI CI/CD Failure Analyzer pipeline execution finished.'
        }
    }
}
```
