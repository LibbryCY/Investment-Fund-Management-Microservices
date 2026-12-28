FROM python:3.13

# solc kopiranje i instaliranje tokom builda
ENV SOLCX_BINARY_PATH=/root/.solcx

RUN mkdir -p /root/.solcx
COPY solc-v0.8.18 /root/.solcx/solc-v0.8.18

RUN chmod +x /root/.solcx/solc-v0.8.18

#COPY wheelhouse /wheelhouse
#RUN pip install --no-index --find-links=/wheelhouse py-solc-x
#

RUN mkdir /director_app
WORKDIR /director_app

COPY requirements.txt ./requirements.txt
RUN pip install -r requirements.txt

COPY contracts/voting.sol ./voting.sol
COPY configuration.py ./configuration.py
COPY blockchain.py ./blockchain.py
COPY app.py ./app.py

EXPOSE 5002

ENTRYPOINT ["flask", "run", "--host=0.0.0.0", "--port=5002"]
