import pika
from curl_cffi import requests as cf_requests
import json
import time
import os

INTERPOL_URL = "https://ws-public.interpol.int/notices/v1/red"



def fetch_notices():
    response = cf_requests.get(
        INTERPOL_URL,
        impersonate="chrome124",
        params={"resultPerPage": 20})
    response.raise_for_status()
    data = response.json()
    return data.get("_embedded", {}).get("notices", [])



