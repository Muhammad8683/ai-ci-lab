stage('Checks') {
  parallel {
    stage('Unit tests') {
      steps {
        sh '. .venv/bin/activate && python -m pytest tests'
      }
    }
    stage('Dependency audit') {
      steps {
        sh '. .venv/bin/activate && pip install pip-audit && pip-audit -r requirements.txt'
      }
    }
  }
}
