pipeline {
    agent any

    parameters {
        choice(
            name: 'DEPLOY_TARGET',
            choices: ['kind', 'aws'],
            description: 'Choose deployment target'
        )

        choice(
            name: 'AWS_ACTION',
            choices: ['deploy', 'destroy'],
            description: 'Deploy or destroy AWS infrastructure'
        )

        booleanParam(
            name: 'ENABLE_AWS_MONITORING',
            defaultValue: false,
            description: 'Deploy Prometheus and Grafana on AWS'
        )

        booleanParam(
            name: 'CONFIRM_DESTROY',
            defaultValue: false,
            description: 'Required before destroying AWS infrastructure'
        )
    }

    environment {
        AWS_REGION = 'ca-central-1'
    }

    stages {

        /*
         * ---------------------------------------------------------
         * Checkout
         * ---------------------------------------------------------
         */

        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        /*
         * ---------------------------------------------------------
         * Verify Jenkins tooling
         * ---------------------------------------------------------
         */

        stage('Verify Tooling') {
            steps {
                bat '''
                echo Checking required tools...

                   "C:\\Program Files\\Amazon\\AWSCLIV2\\aws.exe" --version
                   "C:\\Terraform\\terraform.exe" version
                   docker --version
                   kubectl version --client
                   "C:\\Windows\\System32\\OpenSSH\\ssh.exe" -V
                   if exist "C:\\Windows\\System32\\OpenSSH\\scp.exe" (
                        echo scp found
                    ) else (
                        echo scp not found
                        exit /b 1
                    )

                '''
            }
        }


        /*
         * =========================================================
         * LOCAL KIND DEPLOYMENT
         * =========================================================
         */

        stage('Build Backend Image - Kind') {
            when {
                expression {
                    params.DEPLOY_TARGET == 'kind'
                }
            }

            steps {
                bat '''
                docker build ^
                  -t gps-backend:latest ^
                  -f backend/Dockerfile ^
                  backend
                '''
            }
        }

        stage('Build Frontend Image - Kind') {
            when {
                expression {
                    params.DEPLOY_TARGET == 'kind'
                }
            }

            steps {
                bat '''
                docker build ^
                  -t gps-frontend:latest ^
                  -f frontend/Dockerfile ^
                  frontend
                '''
            }
        }

        stage('Trivy Scan - Kind') {
            when {
                expression {
                    params.DEPLOY_TARGET == 'kind'
                }
            }

            steps {
                bat '''
                "C:\\trivy\\trivy.exe" image ^
                --exit-code 0 ^
                --severity HIGH,CRITICAL ^
                gps-backend:latest

                "C:\\trivy\\trivy.exe" image ^
                --exit-code 0 ^
                --severity HIGH,CRITICAL ^
                gps-frontend:latest
              '''
            }
        }

        stage('Create Kind Cluster') {
            when {
                expression {
                    params.DEPLOY_TARGET == 'kind'
                }
            }

            steps {
                bat '''
                kind get clusters | findstr gpsfleet || ^
                kind create cluster ^
                  --name gpsfleet ^
                  --config kind-config.yaml
                '''
            }
        }

        stage('Load Images into Kind') {
            when {
                expression {
                    params.DEPLOY_TARGET == 'kind'
                }
            }

            steps {
                bat '''
                kind load docker-image ^
                  gps-backend:latest ^
                  --name gpsfleet

                kind load docker-image ^
                  gps-frontend:latest ^
                  --name gpsfleet
                '''
            }
        }

        stage('Create Kind Secrets') {
            when {
                expression {
                    params.DEPLOY_TARGET == 'kind'
                }
            }

            steps {

                withCredentials([
                    string(
                        credentialsId: 'maptiler-key',
                        variable: 'MAPTILER_KEY'
                    )
                ]) {

                    bat '''
                    kubectl create secret generic maptiler-secret ^
                      --from-literal=MAPTILER_KEY="%MAPTILER_KEY%" ^
                      --dry-run=client ^
                      -o yaml | kubectl apply -f -
                    '''
                }
            }
        }

        stage('Deploy to Kind') {
            when {
                expression {
                    params.DEPLOY_TARGET == 'kind'
                }
            }

            steps {
                bat '''
                kubectl apply -f deploy/k8s/

                kubectl rollout restart deployment/gps-backend
                kubectl rollout restart deployment/gps-frontend

                kubectl rollout status ^
                  deployment/gps-backend ^
                  --timeout=180s

                kubectl rollout status ^
                  deployment/gps-frontend ^
                  --timeout=180s
                '''
            }
        }

        stage('Deploy Local Monitoring') {
            when {
                expression {
                    params.DEPLOY_TARGET == 'kind'
                }
            }

            steps {
                bat '''
                helm repo add prometheus-community ^
                  https://prometheus-community.github.io/helm-charts ^
                  --force-update

                helm repo update

                kubectl create namespace monitoring ^
                  --dry-run=client ^
                  -o yaml | kubectl apply -f -

                helm upgrade --install monitoring ^
                  prometheus-community/kube-prometheus-stack ^
                  --namespace monitoring ^
                  --set grafana.sidecar.dashboards.enabled=true ^
                  --set grafana.sidecar.dashboards.label=grafana_dashboard

                kubectl apply ^
                  -f monitoring/servicemonitor-backend.yaml
                '''
            }
        }

        stage('Deploy Local Grafana Dashboard') {
            when {
                expression {
                    params.DEPLOY_TARGET == 'kind'
                }
            }

            steps {
                bat '''
                kubectl create configmap gps-dashboard ^
                  --from-file=gps-dashboard.json=deploy/monitoring/dashboards/grafana-dashboard.json ^
                  --namespace monitoring ^
                  --dry-run=client ^
                  -o yaml | kubectl apply -f -

                kubectl label configmap gps-dashboard ^
                  grafana_dashboard=1 ^
                  --namespace monitoring ^
                  --overwrite
                '''
            }
        }

        stage('Verify Kind Deployment') {
            when {
                expression {
                    params.DEPLOY_TARGET == 'kind'
                }
            }

            steps {
                bat '''
                kubectl get nodes
                kubectl get pods
                kubectl get svc
                kubectl get pvc

                kubectl get pods -n monitoring
                kubectl get servicemonitor -n monitoring
                '''
            }
        }


        /*
         * =========================================================
         * AWS DEPLOYMENT
         * =========================================================
         */

        stage('Terraform Apply') {
            when {
                allOf {
                    expression {
                        params.DEPLOY_TARGET == 'aws'
                    }

                    expression {
                        params.AWS_ACTION == 'deploy'
                    }
                }
            }

            steps {

                withCredentials([

                    string(
                        credentialsId: 'aws-access-key-id',
                        variable: 'AWS_ACCESS_KEY_ID'
                    ),

                    string(
                        credentialsId: 'aws-secret-access-key',
                        variable: 'AWS_SECRET_ACCESS_KEY'
                    ),

                    string(
                        credentialsId: 'aws-ec2-ssh-public-key',
                        variable: 'SSH_PUBLIC_KEY'
                    )

                ]) {

                    script {

                        def publicIp = bat(
                            script: '''
                            @"C:\\Program Files\\Amazon\\AWSCLIV2\\aws.exe" --version >NUL
                            @curl.exe -s https://checkip.amazonaws.com
                            ''',
                            returnStdout: true
                        ).trim()

                        env.ADMIN_CIDR = "${publicIp}/32"

                        echo "Jenkins public IP detected for SSH access."
                    }

                    withEnv([
                        "TF_VAR_admin_cidr=${env.ADMIN_CIDR}",
                        "TF_VAR_ssh_public_key=${SSH_PUBLIC_KEY}"
                    ]) {

                        dir('infra/aws') {

                            bat '''
                            "C:\\Terraform\\terraform.exe" init -input=false

                            "C:\\Terraform\\terraform.exe" validate

                            "C:\\Terraform\\terraform.exe" plan ^
                              -input=false ^
                              -out=tfplan

                            "C:\\Terraform\\terraform.exe" apply ^
                              -input=false ^
                              -auto-approve ^
                              tfplan
                            '''
                        }
                    }
                }
            }
        }


        /*
         * ---------------------------------------------------------
         * Discover newly created AWS environment
         * ---------------------------------------------------------
         */

        stage('Discover AWS Environment') {
            when {
                allOf {
                    expression {
                        params.DEPLOY_TARGET == 'aws'
                    }

                    expression {
                        params.AWS_ACTION == 'deploy'
                    }
                }
            }

            steps {

                withCredentials([

                    string(
                        credentialsId: 'aws-access-key-id',
                        variable: 'AWS_ACCESS_KEY_ID'
                    ),

                    string(
                        credentialsId: 'aws-secret-access-key',
                        variable: 'AWS_SECRET_ACCESS_KEY'
                    )

                ]) {

                    script {

                        env.AWS_HOST = bat(
                            script: '@"C:\\Terraform\\terraform.exe" -chdir=infra/aws output -raw public_ip',
                            returnStdout: true
                        ).trim()

                        env.AWS_ACCOUNT_ID = bat(
                            script: '''
                            @"C:\\Program Files\\Amazon\\AWSCLIV2\\aws.exe" ^
                              sts get-caller-identity ^
                              --query Account ^
                              --output text
                            ''',
                            returnStdout: true
                        ).trim()

                        env.ECR_REGISTRY =
                            "${env.AWS_ACCOUNT_ID}.dkr.ecr.${env.AWS_REGION}.amazonaws.com"

                        echo "AWS EC2 host discovered."
                        echo "ECR registry configured."
                    }
                }
            }
        }


        /*
         * ---------------------------------------------------------
         * Wait for cloud-init and K3s
         * ---------------------------------------------------------
         */

        stage('Wait for K3s') {
            when {
                allOf {
                    expression {
                        params.DEPLOY_TARGET == 'aws'
                    }

                    expression {
                        params.AWS_ACTION == 'deploy'
                    }
                }
            }

            steps {

                withCredentials([

                    sshUserPrivateKey(
                        credentialsId: 'aws-ec2-ssh-key',
                        keyFileVariable: 'SSH_KEY',
                        usernameVariable: 'SSH_USER'
                    )

                ]) {

                    script {

                        def tempKey = "${env.WORKSPACE}@tmp\\gpsfleet-ssh-key"

                        def jenkinsUser = bat(
                            script: '@whoami',
                            returnStdout: true
                        ).trim()

                        try {

                            bat """
                            copy /Y "%SSH_KEY%" "${tempKey}" >NUL

                            icacls "${tempKey}" /inheritance:r

                            icacls "${tempKey}" ^
                              /grant:r "${jenkinsUser}:R"
                            """

                            boolean ready = false

                            for (int i = 0; i < 30; i++) {

                                def status = bat(
                                    script: """
                                    "C:\\Windows\\System32\\OpenSSH\\ssh.exe" ^
                                      -i "${tempKey}" ^
                                      -o StrictHostKeyChecking=accept-new ^
                                      -o ConnectTimeout=5 ^
                                      %SSH_USER%@${env.AWS_HOST} ^
                                      "cloud-init status --wait && kubectl get nodes"
                                    """,
                                    returnStatus: true
                                )

                                if (status == 0) {
                                    ready = true
                                    break
                                }

                                echo "K3s not ready yet. Retrying..."
                                sleep 10
                                 }

                                if (!ready) {
                                    error(
                                        'AWS EC2/K3s node did not become ready.'
                                    )
                                }

                            } finally {

                                bat """
                                if exist "${tempKey}" del /Q "${tempKey}"
                                """
                            }
                        }
                    }
                }
            }



        /*
         * ---------------------------------------------------------
         * Build AWS images
         * ---------------------------------------------------------
         */

        stage('Build AWS Images') {
            when {
                allOf {
                    expression {
                        params.DEPLOY_TARGET == 'aws'
                    }

                    expression {
                        params.AWS_ACTION == 'deploy'
                    }
                }
            }

            steps {
                bat '''
                docker build ^
                  -t gpsfleet-backend:%BUILD_NUMBER% ^
                  -f backend/Dockerfile ^
                  backend

                docker build ^
                  -t gpsfleet-frontend:%BUILD_NUMBER% ^
                  -f frontend/Dockerfile ^
                  frontend
                '''
            }
        }


        /*
         * ---------------------------------------------------------
         * Security scan before pushing
         * ---------------------------------------------------------
         */

        stage('Trivy Scan - AWS') {
            when {
                allOf {
                    expression {
                        params.DEPLOY_TARGET == 'aws'
                    }

                    expression {
                        params.AWS_ACTION == 'deploy'
                    }
                }
            }

            steps {
                bat '''
                "C:\\trivy\\trivy.exe" image ^
                  --exit-code 0 ^
                  --severity HIGH,CRITICAL ^
                  gpsfleet-backend:%BUILD_NUMBER%

                "C:\\trivy\\trivy.exe" image ^
                  --exit-code 0 ^
                  --severity HIGH,CRITICAL ^
                  gpsfleet-frontend:%BUILD_NUMBER%
                '''
            }
        }


        /*
         * ---------------------------------------------------------
         * Authenticate Docker with ECR
         * ---------------------------------------------------------
         */

        stage('Login to ECR') {
            when {
                allOf {
                    expression {
                        params.DEPLOY_TARGET == 'aws'
                    }

                    expression {
                        params.AWS_ACTION == 'deploy'
                    }
                }
            }

            steps {

                withCredentials([

                    string(
                        credentialsId: 'aws-access-key-id',
                        variable: 'AWS_ACCESS_KEY_ID'
                    ),

                    string(
                        credentialsId: 'aws-secret-access-key',
                        variable: 'AWS_SECRET_ACCESS_KEY'
                    )

                ]) {

                    bat '''
                    "C:\\Program Files\\Amazon\\AWSCLIV2\\aws.exe" ^
                      ecr get-login-password ^
                      --region %AWS_REGION% |
                    docker login ^
                      --username AWS ^
                      --password-stdin ^
                      %ECR_REGISTRY%
                    '''
                }
            }
        }


        /*
         * ---------------------------------------------------------
         * Tag and push versioned images
         * ---------------------------------------------------------
         */

        stage('Push Images to ECR') {
            when {
                allOf {
                    expression {
                        params.DEPLOY_TARGET == 'aws'
                    }

                    expression {
                        params.AWS_ACTION == 'deploy'
                    }
                }
            }

            steps {
                bat '''
                docker tag ^
                  gpsfleet-backend:%BUILD_NUMBER% ^
                  %ECR_REGISTRY%/gpsfleet-backend-dev:%BUILD_NUMBER%

                docker tag ^
                  gpsfleet-frontend:%BUILD_NUMBER% ^
                  %ECR_REGISTRY%/gpsfleet-frontend-dev:%BUILD_NUMBER%

                docker push ^
                  %ECR_REGISTRY%/gpsfleet-backend-dev:%BUILD_NUMBER%

                docker push ^
                  %ECR_REGISTRY%/gpsfleet-frontend-dev:%BUILD_NUMBER%
                '''
            }
        }


        /*
         * ---------------------------------------------------------
         * Deploy application to remote K3s
         * ---------------------------------------------------------
         */

        stage('Deploy to AWS K3s') {
            when {
                allOf {
                    expression {
                        params.DEPLOY_TARGET == 'aws'
                    }

                    expression {
                        params.AWS_ACTION == 'deploy'
                    }
                }
            }

            steps {

                withCredentials([

                    sshUserPrivateKey(
                        credentialsId: 'aws-ec2-ssh-key',
                        keyFileVariable: 'SSH_KEY',
                        usernameVariable: 'SSH_USER'
                    ),

                    string(
                        credentialsId: 'maptiler-key',
                        variable: 'MAPTILER_KEY'
                    )

                ]) {

                    script {

                        /*
                         * Avoid putting the API key in Git or directly
                         * into an SSH command.
                         */
                        writeFile(
                            file: 'maptiler.key.tmp',
                            text: env.MAPTILER_KEY
                        )

                        try {

                            bat '''
                            ssh ^
                              -i "%SSH_KEY%" ^
                              -o StrictHostKeyChecking=accept-new ^
                              %SSH_USER%@%AWS_HOST% ^
                              "rm -rf /home/ubuntu/gpsfleet-k3s /home/ubuntu/gpsfleet-monitoring && mkdir -p /home/ubuntu/gpsfleet-k3s /home/ubuntu/gpsfleet-monitoring"
                            '''

                            bat '''
                            scp ^
                              -i "%SSH_KEY%" ^
                              -o StrictHostKeyChecking=accept-new ^
                              -r deploy/aws/k3s/. ^
                              %SSH_USER%@%AWS_HOST%:/home/ubuntu/gpsfleet-k3s/
                            '''

                            if (params.ENABLE_AWS_MONITORING) {

                                bat '''
                                scp ^
                                  -i "%SSH_KEY%" ^
                                  -o StrictHostKeyChecking=accept-new ^
                                  -r deploy/aws/monitoring/. ^
                                  %SSH_USER%@%AWS_HOST%:/home/ubuntu/gpsfleet-monitoring/
                                '''
                            }

                            bat '''
                            scp ^
                              -i "%SSH_KEY%" ^
                              -o StrictHostKeyChecking=accept-new ^
                              scripts/deploy-aws.sh ^
                              %SSH_USER%@%AWS_HOST%:/home/ubuntu/deploy-aws.sh
                            '''

                            bat '''
                            scp ^
                              -i "%SSH_KEY%" ^
                              -o StrictHostKeyChecking=accept-new ^
                              maptiler.key.tmp ^
                              %SSH_USER%@%AWS_HOST%:/home/ubuntu/maptiler.key.tmp
                            '''

                            bat """
                            ssh ^
                              -i "%SSH_KEY%" ^
                              -o StrictHostKeyChecking=accept-new ^
                              %SSH_USER%@%AWS_HOST% ^
                              "kubectl create secret generic maptiler-secret --from-file=MAPTILER_KEY=/home/ubuntu/maptiler.key.tmp --dry-run=client -o yaml | kubectl apply -f - && rm -f /home/ubuntu/maptiler.key.tmp && sed -i 's/\\r\$//' /home/ubuntu/deploy-aws.sh && chmod +x /home/ubuntu/deploy-aws.sh && /home/ubuntu/deploy-aws.sh ${env.BUILD_NUMBER} ${params.ENABLE_AWS_MONITORING}"
                            """

                        } finally {

                            bat '''
                            if exist maptiler.key.tmp del /Q maptiler.key.tmp
                            '''
                        }
                    }
                }
            }
        }


        /*
         * ---------------------------------------------------------
         * Verify AWS deployment
         * ---------------------------------------------------------
         */

        stage('Verify AWS Deployment') {
            when {
                allOf {
                    expression {
                        params.DEPLOY_TARGET == 'aws'
                    }

                    expression {
                        params.AWS_ACTION == 'deploy'
                    }
                }
            }

            steps {

                withCredentials([

                    sshUserPrivateKey(
                        credentialsId: 'aws-ec2-ssh-key',
                        keyFileVariable: 'SSH_KEY',
                        usernameVariable: 'SSH_USER'
                    )

                ]) {

                    bat '''
                    ssh ^
                      -i "%SSH_KEY%" ^
                      -o StrictHostKeyChecking=accept-new ^
                      %SSH_USER%@%AWS_HOST% ^
                      "kubectl get nodes && kubectl get pods && kubectl get svc && kubectl get pvc"
                    '''

                    script {

                        if (params.ENABLE_AWS_MONITORING) {

                            bat '''
                            ssh ^
                              -i "%SSH_KEY%" ^
                              -o StrictHostKeyChecking=accept-new ^
                              %SSH_USER%@%AWS_HOST% ^
                              "kubectl get pods -n monitoring && kubectl get servicemonitor -n monitoring"
                            '''
                        }

                        echo "GPS Fleet AWS deployment completed."
                        echo "Frontend: http://${env.AWS_HOST}:30080"
                    }
                }
            }
        }


        /*
         * =========================================================
         * AWS DESTROY
         * =========================================================
         */

        stage('Terraform Destroy') {
            when {
                allOf {
                    expression {
                        params.DEPLOY_TARGET == 'aws'
                    }

                    expression {
                        params.AWS_ACTION == 'destroy'
                    }
                }
            }

            steps {

                script {

                    if (!params.CONFIRM_DESTROY) {

                        error(
                            'CONFIRM_DESTROY must be checked before destroying AWS.'
                        )
                    }
                }

                withCredentials([

                    string(
                        credentialsId: 'aws-access-key-id',
                        variable: 'AWS_ACCESS_KEY_ID'
                    ),

                    string(
                        credentialsId: 'aws-secret-access-key',
                        variable: 'AWS_SECRET_ACCESS_KEY'
                    ),

                    string(
                        credentialsId: 'aws-ec2-ssh-public-key',
                        variable: 'SSH_PUBLIC_KEY'
                    )

                ]) {

                    script {

                        def publicIp = bat(
                            script: '''
                            @curl.exe -s https://checkip.amazonaws.com
                            ''',
                            returnStdout: true
                        ).trim()

                        env.ADMIN_CIDR = "${publicIp}/32"
                    }

                    withEnv([
                        "TF_VAR_admin_cidr=${env.ADMIN_CIDR}",
                        "TF_VAR_ssh_public_key=${SSH_PUBLIC_KEY}"
                    ]) {

                        dir('infra/aws') {

                            bat '''
                            terraform init -input=false

                            terraform destroy ^
                              -input=false ^
                              -auto-approve
                            '''
                        }
                    }
                }
            }
        }
    }


    /*
     * ---------------------------------------------------------
     * Pipeline cleanup
     * ---------------------------------------------------------
     */

    post {

        always {

            bat '''
            if exist maptiler.key.tmp del /Q maptiler.key.tmp
            '''

            echo 'Pipeline finished.'
        }

        success {
            echo 'GPS Fleet pipeline completed successfully.'
        }

        failure {
            echo 'GPS Fleet pipeline failed. Review the stage above.'
        }
    }
}