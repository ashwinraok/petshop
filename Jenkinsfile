pipeline {
  agent any
  triggers { pollSCM('H/2 * * * *') }
  options { disableConcurrentBuilds() }
  environment {
    IMAGE  = 'ashwin2030/petshop-backend'
    BUCKET = 'projectfinal-s3-bucket'
    REPO   = 'github.com/ashwinraok/petshop.git'
  }
  stages {
    stage('Check commit') {
      steps {
        script {
          env.SKIP = sh(script: 'git log -1 --pretty=%B', returnStdout: true).contains('[skip ci]').toString()
        }
      }
    }
    stage('Release') {
      when { expression { env.SKIP != 'true' } }
      stages {
        stage('Build and push image') {
          steps {
            withCredentials([usernamePassword(credentialsId: 'dockerhub', usernameVariable: 'U', passwordVariable: 'T')]) {
              sh '''
                echo "$T" | docker login -u "$U" --password-stdin
                docker build -t $IMAGE:$BUILD_NUMBER app/backend
                docker push $IMAGE:$BUILD_NUMBER
              '''
            }
          }
        }
        stage('Upload page to S3') {
          steps {
            sh 'aws s3 cp app/frontend/index.html s3://$BUCKET/releases/$BUILD_NUMBER/index.html --content-type text/html'
          }
        }
        stage('Update Git for Argo CD') {
          steps {
            withCredentials([usernamePassword(credentialsId: 'github', usernameVariable: 'U', passwordVariable: 'T')]) {
              sh '''
                sed -i "s|image: $IMAGE:.*|image: $IMAGE:$BUILD_NUMBER|" k8s/backend.yaml
                sed -i "s|releases/.*/index.html|releases/$BUILD_NUMBER/index.html|" k8s/frontend.yaml
                git config user.name jenkins
                git config user.email jenkins@localhost
                git commit -am "Release $BUILD_NUMBER [skip ci]"
                git push https://$U:$T@$REPO HEAD:main
              '''
            }
          }
        }
      }
    }
  }
}
