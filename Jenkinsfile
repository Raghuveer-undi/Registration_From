// Runs on a Windows Jenkins with Python, Node.js, Git and PostgreSQL installed.
pipeline {
    agent any

    options {
        disableConcurrentBuilds()
        timeout(time: 20, unit: 'MINUTES')
        buildDiscarder(logRotator(numToKeepStr: '10'))
    }

    triggers {
        // Looks for new commits about every two minutes.
        pollSCM('H/2 * * * *')
    }

    stages {
        stage('Check tools') {
            steps {
                bat 'python --version'
                bat 'node --version'
                bat 'git --version'
            }
        }

        stage('Install') {
            parallel {
                stage('Backend packages') {
                    steps {
                        dir('backend') {
                            bat 'python -m venv .venv'
                            bat '.venv\\Scripts\\python -m pip install --disable-pip-version-check -q -r requirements-dev.txt'
                        }
                    }
                }
                stage('Frontend packages') {
                    steps {
                        dir('frontend') {
                            bat 'npm ci --no-audit --no-fund'
                        }
                    }
                }
            }
        }

        stage('Test backend') {
            steps {
                dir('backend') {
                    // Uses a temporary PostgreSQL server, never the real database.
                    bat '.venv\\Scripts\\python ci_tests.py'
                }
            }
            post {
                always {
                    junit testResults: 'backend/test-results.xml', allowEmptyResults: true
                }
            }
        }

        stage('Build frontend') {
            steps {
                dir('frontend') {
                    bat 'npm run build'
                }
            }
        }

        stage('Package') {
            steps {
                bat 'if exist registration-form-*.zip del registration-form-*.zip'
                bat '%SystemRoot%\\System32\\tar.exe -a -c -f registration-form-%BUILD_NUMBER%.zip --exclude=__pycache__ backend/app backend/requirements.txt frontend/dist README.md'
                archiveArtifacts artifacts: 'registration-form-*.zip', fingerprint: true
            }
        }

        stage('Deploy') {
            steps {
                dir('backend') {
                    // Updates the live site at http://localhost:8100 on this computer.
                    bat '.venv\\Scripts\\python -u deploy.py'
                }
            }
        }
    }

    post {
        success {
            echo 'All tests passed and the new version is live at http://localhost:8100'
        }
        failure {
            echo 'The build failed. Open the red stage above to see why.'
        }
    }
}
