pipeline {
    agent any

    parameters {

        /*
         * ---------------------------------------------------------
         * Deployment target
         * ---------------------------------------------------------
         */

        choice(
            name: 'DEPLOY_TARGET',
            choices: ['kind', 'aws'],
            description: 'Choose deployment target'
        )

        /*
         * ---------------------------------------------------------
         * AWS action
         * ---------------------------------------------------------
         */

        choice(
            name: 'AWS_ACTION',
            choices: ['deploy', 'destroy'],
            description: 'Deploy or destroy AWS infrastructure'
        )

        /*
         * ---------------------------------------------------------
         * Optional AWS monitoring
         * ---------------------------------------------------------
         */

        booleanParam(
            name: 'ENABLE_AWS_MONITORING',
            defaultValue: false,
            description: 'Deploy Prometheus and Grafana on AWS'
        )

        /*
         * ---------------------------------------------------------
         * Destroy protection
         * ---------------------------------------------------------
         */

        booleanParam(
            name: 'CONFIRM_DESTROY',
            defaultValue: false,
            description: 'Required before destroying AWS infrastructure'
        )
    }

    environment {

        /*
         * AWS region used by Terraform, AWS CLI and ECR
         */

        AWS_REGION = 'ca-central-1'
    }

    stages {

        /*
         * =========================================================
         * CHECKOUT
         * =========================================================
         */

        stage('Checkout') {
            steps {
                checkout scm
            }
        }


        /*
         * =========================================================
         * VERIFY JENKINS TOOLING
         * =========================================================
         */

        stage('Verify Tooling') {
            steps {
                bat '''
                echo Checking required tools...

                "C:\\Program Files\\Amazon\\AWSCLIV2\\aws.exe" --version || exit /b 1

                "C:\\Terraform\\terraform.exe" version || exit /b 1

                docker --version || exit /b 1

                kubectl version --client || exit /b 1

                helm version || exit /b 1

                "C:\\Windows\\System32\\OpenSSH\\ssh.exe" -V || exit /b 1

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


        /*
         * ---------------------------------------------------------
         * Build backend image for Kind
         * ---------------------------------------------------------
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


        /*
         * ---------------------------------------------------------
         * Build frontend image for Kind
         * ---------------------------------------------------------
         */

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


        /*
         * ---------------------------------------------------------
         * Scan local images for vulnerabilities
         * ---------------------------------------------------------
         */

        stage('Trivy Scan - Kind') {
            when {
                expression {
                    params.DEPLOY_TARGET == 'kind'
                }
            }

            steps {
                bat '''
                "C:\\trivy\\trivy.exe" image ^
                  --severity HIGH,CRITICAL ^
                  --exit-code 0 ^
                  --no-progress ^
                  gps-backend:latest

                "C:\\trivy\\trivy.exe" image ^
                  --severity HIGH,CRITICAL ^
                  --exit-code 0 ^
                  --no-progress ^
                  gps-frontend:latest
                '''

                /*
                * stop the pipeline if CRITICAL vulnerabilities are found
                */

                bat '''
                "C:\\trivy\\trivy.exe" image ^
                  --severity CRITICAL ^
                  --ignore-unfixed ^
                  --exit-code 1 ^
                  --no-progress ^
                  gps-backend:latest

                "C:\\trivy\\trivy.exe" image ^
                  --severity CRITICAL ^
                  --ignore-unfixed ^
                  --exit-code 1 ^
                  --no-progress ^
                  gps-frontend:latest
                '''
                }
            }


        /*
         * ---------------------------------------------------------
         * Create Kind cluster if it does not already exist
         * ---------------------------------------------------------
         */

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


        /*
         * ---------------------------------------------------------
         * Load Docker images into Kind
         * ---------------------------------------------------------
         */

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


        /*
         * ---------------------------------------------------------
         * Create local Kubernetes secrets
         * ---------------------------------------------------------
         */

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


        /*
         * ---------------------------------------------------------
         * Deploy application to Kind
         * ---------------------------------------------------------
         */

        stage('Deploy to Kind') {
            when {
                expression {
                    params.DEPLOY_TARGET == 'kind'
                }
            }

            steps {
                bat '''
                kubectl apply -f deploy/k8s/ || exit /b 1

                kubectl rollout restart deployment/gps-backend || exit /b 1

                kubectl rollout restart deployment/gps-frontend || exit /b 1

                kubectl rollout status ^
                  deployment/gps-backend ^
                  --timeout=180s || exit /b 1

                kubectl rollout status ^
                  deployment/gps-frontend ^
                  --timeout=180s || exit /b 1
                '''
            }
        }


        /*
         * ---------------------------------------------------------
         * Deploy Prometheus and Grafana locally
         * ---------------------------------------------------------
         */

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
                  --force-update || exit /b 1

                helm repo update || exit /b 1

                kubectl create namespace monitoring ^
                  --dry-run=client ^
                  -o yaml | kubectl apply -f - || exit /b 1

                helm upgrade --install monitoring ^
                  prometheus-community/kube-prometheus-stack ^
                  --namespace monitoring ^
                  --set grafana.sidecar.dashboards.enabled=true ^
                  --set grafana.sidecar.dashboards.label=grafana_dashboard || exit /b 1

                kubectl apply ^
                  -f monitoring/servicemonitor-backend.yaml || exit /b 1
                '''
            }
        }


        /*
         * ---------------------------------------------------------
         * Provision local Grafana dashboard
         * ---------------------------------------------------------
         */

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
                  -o yaml | kubectl apply -f - || exit /b 1

                kubectl label configmap gps-dashboard ^
                  grafana_dashboard=1 ^
                  --namespace monitoring ^
                  --overwrite || exit /b 1
                '''
            }
        }


        /*
         * ---------------------------------------------------------
         * Verify local Kind deployment
         * ---------------------------------------------------------
         */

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
                kubectl get ingress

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


        /*
         * ---------------------------------------------------------
         * Provision AWS infrastructure with Terraform
         * ---------------------------------------------------------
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

                    /*
                     * bind the Jenkins credential directly to the
                     * variable expected by Terraform
                     */

                    string(
                        credentialsId: 'aws-ec2-ssh-public-key',
                        variable: 'TF_VAR_ssh_public_key'
                    )

                ]) {

                    script {

                        /*
                         * restrict EC2 SSH access to the public IP
                         * of the Jenkins host running this build
                         */

                        def publicIp = bat(
                            script: '@curl.exe -s https://checkip.amazonaws.com',
                            returnStdout: true
                        ).trim()

                        env.ADMIN_CIDR = "${publicIp}/32"

                        echo 'Jenkins public IP detected for SSH access.'
                    }

                    withEnv([
                        "TF_VAR_admin_cidr=${env.ADMIN_CIDR}"
                    ]) {

                        dir('infra/aws') {

                            /*
                             * fail immediately if any Terraform
                             * command returns a non-zero exit code
                             */

                            bat '''
                            "C:\\Terraform\\terraform.exe" init -input=false || exit /b 1

                            "C:\\Terraform\\terraform.exe" validate || exit /b 1

                            "C:\\Terraform\\terraform.exe" plan -input=false -out=tfplan || exit /b 1

                            "C:\\Terraform\\terraform.exe" apply -input=false -auto-approve tfplan || exit /b 1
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

                        /*
                         * retrieve the public EC2 IP directly from
                         * Terraform instead of hardcoding it
                         */

                        env.AWS_HOST = bat(
                            script: '@"C:\\Terraform\\terraform.exe" -chdir=infra/aws output -raw public_ip',
                            returnStdout: true
                        ).trim()

                        /*
                         * retrieve the AWS account ID dynamically
                         */

                        env.AWS_ACCOUNT_ID = bat(
                            script: '@"C:\\Program Files\\Amazon\\AWSCLIV2\\aws.exe" sts get-caller-identity --query Account --output text',
                            returnStdout: true
                        ).trim()

                        /*
                         * build the private ECR registry address
                         */

                        env.ECR_REGISTRY =
                            "${env.AWS_ACCOUNT_ID}.dkr.ecr.${env.AWS_REGION}.amazonaws.com"

                        echo "AWS EC2 host discovered: ${env.AWS_HOST}"
                        echo 'ECR registry configured.'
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

                        /*
                         * Jenkins creates the original secret key file
                         * Windows OpenSSH may reject its default ACLs
                         * so create a restricted temporary copy
                         */

                        def tempDir = pwd(tmp: true)

                        def tempKey =
                            "${tempDir}\\gpsfleet-ssh-key"

                        /*
                         * determine the Windows identity running Jenkins
                         * instead of hardcoding a username, as Jenkins requires a service account
                         */

                        def jenkinsUser = bat(
                            script: '@whoami',
                            returnStdout: true
                        ).trim()

                        try {

                            /*
                             * Copy the key and remove inherited ACLs.
                             */

                            bat """
                            copy /Y "%SSH_KEY%" "${tempKey}" >NUL || exit /b 1

                            icacls "${tempKey}" /inheritance:r || exit /b 1

                            icacls "${tempKey}" /grant:r "${jenkinsUser}:R" || exit /b 1
                            """

                            boolean ready = false

                            /*
                             * Terraform can finish before cloud-init and
                             * K3s are ready. Retry SSH until the node is
                             * available or the retry limit is reached 
                             */

                            for (int i = 0; i < 30; i++) {

                                def status = bat(
                                    script: """
                                    "C:\\Windows\\System32\\OpenSSH\\ssh.exe" -i "${tempKey}" -o StrictHostKeyChecking=accept-new -o ConnectTimeout=5 %SSH_USER%@${env.AWS_HOST} "cloud-init status --wait && KUBECONFIG=/home/ubuntu/.kube/config kubectl get nodes"
                                    """,
                                    returnStatus: true
                                )

                                if (status == 0) {
                                    ready = true
                                    break
                                }

                                echo 'K3s not ready yet. Retrying...'

                                sleep 10
                            }

                            if (!ready) {
                                error(
                                    'AWS EC2/K3s node did not become ready.'
                                )
                            }

                        } finally {

                            /*
                             * remove the restricted temporary SSH key
                             * regardless of success or failure
                             */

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
         * Build versioned AWS images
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
                  backend || exit /b 1

                docker build ^
                  -t gpsfleet-frontend:%BUILD_NUMBER% ^
                  -f frontend/Dockerfile ^
                  frontend || exit /b 1
                '''
            }
        }


        /*
         * ---------------------------------------------------------
         * Scan AWS images before pushing to ECR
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

                /*
                 * report HIGH and CRITICAL vulnerabilities
                 */

                bat '''
                "C:\\trivy\\trivy.exe" image ^
                  --severity HIGH,CRITICAL ^
                  --exit-code 0 ^
                  --no-progress ^
                  gpsfleet-backend:%BUILD_NUMBER%

                "C:\\trivy\\trivy.exe" image ^
                  --severity HIGH,CRITICAL ^
                  --exit-code 0 ^
                  --no-progress ^
                  gpsfleet-frontend:%BUILD_NUMBER%
                '''

                /*
                 * stop the pipeline, only if fixable CRITICAL
                 * vulnerabilities are found
                 */

                bat '''
                "C:\\trivy\\trivy.exe" image ^
                  --severity CRITICAL ^
                  --ignore-unfixed ^
                  --exit-code 1 ^
                  --no-progress ^
                  gpsfleet-backend:%BUILD_NUMBER%

                "C:\\trivy\\trivy.exe" image ^
                  --severity CRITICAL ^
                  --ignore-unfixed ^
                  --exit-code 1 ^
                  --no-progress ^
                  gpsfleet-frontend:%BUILD_NUMBER%
                '''
            }
        }

        /*
         * ---------------------------------------------------------
         * Authenticate Docker with Amazon ECR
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

                    /*
                     * keeping the Windows command on one line to avoid
                     * CMD line-continuation parsing problems
                     */

                    bat '''
                    @"C:\\Program Files\\Amazon\\AWSCLIV2\\aws.exe" ecr get-login-password --region %AWS_REGION% | docker login --username AWS --password-stdin %ECR_REGISTRY%
                    '''
                }
            }
        }


        /*
         * ---------------------------------------------------------
         * Tag and push versioned images to ECR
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
                  %ECR_REGISTRY%/gpsfleet-backend-dev:%BUILD_NUMBER% || exit /b 1

                docker tag ^
                  gpsfleet-frontend:%BUILD_NUMBER% ^
                  %ECR_REGISTRY%/gpsfleet-frontend-dev:%BUILD_NUMBER% || exit /b 1

                docker push ^
                  %ECR_REGISTRY%/gpsfleet-backend-dev:%BUILD_NUMBER% || exit /b 1

                docker push ^
                  %ECR_REGISTRY%/gpsfleet-frontend-dev:%BUILD_NUMBER% || exit /b 1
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
                    ),

                    string(
                        credentialsId: 'gps-api-key',
                        variable: 'GPS_API_KEY'
                    )

                ]) {

                    script {

                        /*
                         * Store temporary sensitive files under the
                         * Jenkins temporary directory rather than the
                         * checked-out project workspace
                         */

                        def tempDir = pwd(tmp: true)

                        def tempKey =
                            "${tempDir}\\gpsfleet-deploy-key"

                        def maptilerFile =
                            "${tempDir}\\maptiler.key.tmp"

                        def apiKeyFile =
                            "${tempDir}\\gps-api.key.tmp"

                        def jenkinsUser = bat(
                            script: '@whoami',
                            returnStdout: true
                        ).trim()

                        /*
                         * inject the API key securely through
                         * Jenkins credentials
                         */

                        writeFile(
                            file: maptilerFile,
                            text: env.MAPTILER_KEY
                        )

                        writeFile(
                            file: apiKeyFile,
                            text: env.GPS_API_KEY
                        )


                        try {

                            /*
                             * create a restricted temporary copy of
                             * the SSH key for Windows OpenSSH
                             */

                            bat """
                            copy /Y "%SSH_KEY%" "${tempKey}" >NUL || exit /b 1

                            icacls "${tempKey}" /inheritance:r || exit /b 1

                            icacls "${tempKey}" /grant:r "${jenkinsUser}:R" || exit /b 1
                            """


                            /*
                             * prepare fresh directories on EC2
                             */

                            bat """
                            "C:\\Windows\\System32\\OpenSSH\\ssh.exe" -i "${tempKey}" -o StrictHostKeyChecking=accept-new %SSH_USER%@%AWS_HOST% "rm -rf /home/ubuntu/gpsfleet-k3s /home/ubuntu/gpsfleet-monitoring && mkdir -p /home/ubuntu/gpsfleet-k3s /home/ubuntu/gpsfleet-monitoring"
                            """


                            /*
                             * copy AWS K3s manifests
                             */

                            bat """
                            "C:\\Windows\\System32\\OpenSSH\\scp.exe" -i "${tempKey}" -o StrictHostKeyChecking=accept-new -r deploy\\aws\\k3s\\* %SSH_USER%@%AWS_HOST%:/home/ubuntu/gpsfleet-k3s/
                            """

                            /*
                             * verify the manifests were copied successfully
                             */

                            bat """
                            "C:\\Windows\\System32\\OpenSSH\\ssh.exe" -i "${tempKey}" -o StrictHostKeyChecking=accept-new %SSH_USER%@%AWS_HOST% "ls -la /home/ubuntu/gpsfleet-k3s"
                            """


                            /*
                             * copy monitoring configuration only
                             * when monitoring is enabled
                             */

                            if (params.ENABLE_AWS_MONITORING) {

                                bat """
                                "C:\\Windows\\System32\\OpenSSH\\scp.exe" -i "${tempKey}" -o StrictHostKeyChecking=accept-new -r deploy\\aws\\monitoring\\* %SSH_USER%@%AWS_HOST%:/home/ubuntu/gpsfleet-monitoring/
                                """
                            }


                            /*
                             * copy the remote AWS deployment script.
                             */

                            bat """
                            "C:\\Windows\\System32\\OpenSSH\\scp.exe" -i "${tempKey}" -o StrictHostKeyChecking=accept-new scripts/deploy-aws.sh %SSH_USER%@%AWS_HOST%:/home/ubuntu/deploy-aws.sh
                            """


                            /*
                             * copy the MapTiler key only long enough
                             * to create the Kubernetes Secret
                             */

                            bat """
                            "C:\\Windows\\System32\\OpenSSH\\scp.exe" -i "${tempKey}" -o StrictHostKeyChecking=accept-new "${maptilerFile}" %SSH_USER%@%AWS_HOST%:/home/ubuntu/maptiler.key.tmp
                            """

                            /*
                             * copy the backend API key only long enough
                             * to create the Kubernetes Secret
                             */

                            bat """
                            "C:\\Windows\\System32\\OpenSSH\\scp.exe" -i "${tempKey}" -o StrictHostKeyChecking=accept-new "${apiKeyFile}" %SSH_USER%@%AWS_HOST%:/home/ubuntu/gps-api.key.tmp
                            """

                            /*
                             * create the MapTiler Kubernetes Secret,
                             * delete the temporary remote key file,
                             * normalize shell line endings and run
                             * the deployment script
                             */

                            bat """
                            "C:\\Windows\\System32\\OpenSSH\\ssh.exe" -i "${tempKey}" -o StrictHostKeyChecking=accept-new %SSH_USER%@%AWS_HOST% "export KUBECONFIG=/home/ubuntu/.kube/config && kubectl create secret generic maptiler-secret --from-file=MAPTILER_KEY=/home/ubuntu/maptiler.key.tmp --dry-run=client -o yaml | kubectl apply -f - && kubectl create secret generic api-secret --from-file=API_KEY=/home/ubuntu/gps-api.key.tmp --dry-run=client -o yaml | kubectl apply -f - && rm -f /home/ubuntu/maptiler.key.tmp /home/ubuntu/gps-api.key.tmp && sed -i 's/\\r\$//' /home/ubuntu/deploy-aws.sh && chmod +x /home/ubuntu/deploy-aws.sh && /home/ubuntu/deploy-aws.sh ${env.BUILD_NUMBER} ${params.ENABLE_AWS_MONITORING}"
                            """

                        } finally {

                            /*
                             * remove temporary local secrets even if
                             * deployment fails
                             */

                            bat """
                            if exist "${tempKey}" del /Q "${tempKey}"
                            if exist "${maptilerFile}" del /Q "${maptilerFile}"
                            if exist "${apiKeyFile}" del /Q "${apiKeyFile}"
                            """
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

                    script {

                        /*
                         * Use another restricted temporary SSH key
                         * for deployment verification
                         */

                        def tempDir = pwd(tmp: true)

                        def tempKey =
                            "${tempDir}\\gpsfleet-verify-key"

                        def jenkinsUser = bat(
                            script: '@whoami',
                            returnStdout: true
                        ).trim()

                        try {

                            bat """
                            copy /Y "%SSH_KEY%" "${tempKey}" >NUL || exit /b 1

                            icacls "${tempKey}" /inheritance:r || exit /b 1

                            icacls "${tempKey}" /grant:r "${jenkinsUser}:R" || exit /b 1
                            """


                            /*
                             * verify K3s node, application pods,
                             * services and persistent storage
                             */

                            bat """
                            "C:\\Windows\\System32\\OpenSSH\\ssh.exe" -i "${tempKey}" -o StrictHostKeyChecking=accept-new %SSH_USER%@%AWS_HOST% "export KUBECONFIG=/home/ubuntu/.kube/config && kubectl get nodes && kubectl get pods && kubectl get svc && kubectl get pvc"
                            """


                            /*
                             * verify Prometheus/Grafana resources
                             * only if monitoring was requested
                             */

                            if (params.ENABLE_AWS_MONITORING) {

                                bat """
                                "C:\\Windows\\System32\\OpenSSH\\ssh.exe" -i "${tempKey}" -o StrictHostKeyChecking=accept-new %SSH_USER%@%AWS_HOST% "export KUBECONFIG=/home/ubuntu/.kube/config && kubectl get pods -n monitoring && kubectl get servicemonitor -n monitoring"
                                """
                            }

                            echo 'GPS Fleet AWS deployment completed.'

                            echo "Frontend: http://${env.AWS_HOST}"

                        } finally {

                            /*
                             * remove the temporary verification key
                             */

                            bat """
                            if exist "${tempKey}" del /Q "${tempKey}"
                            """
                        }
                    }
                }
            }
        }


        /*
         * =========================================================
         * AWS DESTROY
         * =========================================================
         */


        /*
         * ---------------------------------------------------------
         * Destroy Terraform-managed AWS infrastructure
         * ---------------------------------------------------------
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

                /*
                 * rquire checkbox before
                 * allowing infrastructure destruction
                 */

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

                    /*
                     * terraform still requires all declared input
                     * variables during destroy, so bind the public
                     * SSH key directly to its TF_VAR name
                     */

                    string(
                        credentialsId: 'aws-ec2-ssh-public-key',
                        variable: 'TF_VAR_ssh_public_key'
                    )

                ]) {

                    script {

                        /*
                         * supply the current Jenkins public IP as
                         * admin_cidr is still a required Terraform input
                         */

                        def publicIp = bat(
                            script: '@curl.exe -s https://checkip.amazonaws.com',
                            returnStdout: true
                        ).trim()

                        env.ADMIN_CIDR = "${publicIp}/32"
                    }

                    withEnv([
                        "TF_VAR_admin_cidr=${env.ADMIN_CIDR}"
                    ]) {

                        dir('infra/aws') {

                            bat '''
                            "C:\\Terraform\\terraform.exe" init -input=false || exit /b 1

                            "C:\\Terraform\\terraform.exe" destroy -input=false -auto-approve || exit /b 1
                            '''
                        }
                    }
                }
            }
        }
    }


    /*
     * =========================================================
     * PIPELINE CLEANUP
     * =========================================================
     */

    post {

        /*
         * always runs whether the pipeline succeeds or fails
         */

        always {
            echo 'Pipeline finished.'
        }

        /*
         * successful pipeline result
         */

        success {
            echo 'GPS Fleet pipeline completed successfully.'
        }

        /*
         * failed pipeline result
         */

        failure {
            echo 'GPS Fleet pipeline failed. Review the failed stage above.'
        }
    }
}