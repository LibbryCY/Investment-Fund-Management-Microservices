Project for the course 13E114IEP - E-business Infrastructure

---

> **_NOTE:_** Since we were given internet access only to download the dependencies during the defense, I had to make everything work offline. E.g. email validation and having to manually copy solc to the docker image (hence the requirement below).

---

#### Requirements
Before running, solc binary should be downloaded from [here](https://github.com/argotorg/solidity/releases/download/v0.8.18/solc-static-linux), placed in the director folder and renamed to solc-v0.8.18

---

#### How to run
1. Clone this repo and open a terminal in the cloned folder
2. Build the docker images
    ```sh
    docker build -t auth-service:latest ./auth
    docker build -t employee-service:latest ./employee
    docker build -t director-service:latest ./director
    ```
3. Start a Kubernetes cluster (I tested with kubeadm and kind through Docker Desktop)
4. Apply the Kubernetes manifests
    ```sh
    kubectl apply -f ./k8s/
    ```
5. That's it!

### Test
python -m pip install "setuptools<81"
kubectl port-forward svc/ganache-cli 8545:8545

curl -s -X POST http://127.0.0.1:8545   -H "Content-Type: application/json"   --data '{"jsonrpc":"2.0","method":"eth_chainId","params":[],"id":1}'
ouput: {"id":1,"jsonrpc":"2.0","result":"0x539"}

kubectl logs deployment/auth
kubectl get svc ganache-cli


pytest -q --type all   --authentication-url http://127.0.0.1:5000   --jwt-secret super-secret-key-change-in-production   --roles-field role --employee-role employee --director-role director   --with-authentication   --employee-url http://127.0.0.1:5001   --director-url http://127.0.0.1:5002   --with-blockchain --provider-url http://127.0.0.1:8545   --grade-report-file grade_report.json