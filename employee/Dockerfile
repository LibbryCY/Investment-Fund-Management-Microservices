FROM python:3.13

RUN mkdir /employee_app
WORKDIR /employee_app

COPY requirements.txt ./requirements.txt
RUN pip install -r requirements.txt

COPY configuration.py ./configuration.py
COPY app.py ./app.py

EXPOSE 5001

ENTRYPOINT ["flask", "run", "--host=0.0.0.0", "--port=5001"]
