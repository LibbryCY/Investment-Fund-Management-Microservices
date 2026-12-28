FROM python:3.13

RUN mkdir /auth_app
WORKDIR /auth_app

COPY requirements.txt ./requirements.txt
RUN pip install -r ./requirements.txt

COPY models.py ./models.py
COPY configuration.py ./configuration.py
COPY app.py ./app.py

EXPOSE 5000

ENTRYPOINT [ "flask", "run", "--host=0.0.0.0", "--port=5000" ]
