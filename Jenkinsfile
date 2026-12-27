pipeline {
    agent any

    stages {
        stage('Start') {
            steps {
                echo 'Starting AI Failure Analyzer...'
            }
        }

        stage('Docker Build') {
            steps {
                script {
                    def status = sh(
                        script: '''
                            set +e
                            docker build --no-cache --progress=plain \
                                -t ai-failure-analyzer:latest . \
                                > docker-build.log 2>&1

                            BUILD_STATUS=$?
                            cat docker-build.log
                            exit $BUILD_STATUS
                        ''',
                        returnStatus: true
                    )

                    if (status != 0) {
                        error("Docker build failed with exit code: ${status}")
                    }
                }
            }
        }
    }

    post {
        success {
            echo 'Docker image built successfully!'
            archiveArtifacts artifacts: 'docker-build.log'
        }

        failure {
            echo 'Docker build failed! Sending logs to AI Analyzer...'

            sh '''
                mkdir -p reports

                python3 - <<'PY'
import json
import urllib.request

with open("docker-build.log") as file:
    logs = file.read()

data = json.dumps({"log_text": logs}).encode("utf-8")

request = urllib.request.Request(
    "http://localhost:8000/api/analyze",
    data=data,
    headers={"Content-Type": "application/json"},
    method="POST"
)

with urllib.request.urlopen(request, timeout=120) as response:
    result = json.loads(response.read().decode())

with open("reports/ai-analysis.json", "w") as file:
    json.dump(result, file, indent=4)

print("AI report generated successfully.")
print(json.dumps(result, indent=4))
PY
            '''

            archiveArtifacts artifacts: 'docker-build.log,reports/ai-analysis.json',
                allowEmptyArchive: true
        }
    }
}
