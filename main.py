import requests
import pandas as pd
import os

# Hämta API-nyckel från GitHub Secrets
API_KEY = os.environ["TRAFIKVERKET_API_KEY"]

url = "https://api.trafikinfo.trafikverket.se/v2/data.json"

query = f"""
<REQUEST>
    <LOGIN authenticationkey="{API_KEY}" />
    <QUERY objecttype="Situation" namespace="road.trafficinfo" schemaversion="1.6" limit="10000">
        <FILTER>
            <EQ name="Deviation.SafetyRelatedMessage" value="true" />
        </FILTER>
        <INCLUDE>Id</INCLUDE>
        <INCLUDE>PublicationTime</INCLUDE>
        <INCLUDE>Deviation.CountyNo</INCLUDE>
        <INCLUDE>Deviation.Message</INCLUDE>
        <INCLUDE>Deviation.MessageType</INCLUDE>
        <INCLUDE>Deviation.MessageTypeValue</INCLUDE>
        <INCLUDE>Deviation.MessageCode</INCLUDE>
        <INCLUDE>Deviation.MessageCodeValue</INCLUDE>
        <INCLUDE>Deviation.SeverityCode</INCLUDE>
        <INCLUDE>Deviation.SeverityText</INCLUDE>
        <INCLUDE>Deviation.SafetyRelatedMessage</INCLUDE>
        <INCLUDE>Deviation.StartTime</INCLUDE>
        <INCLUDE>Deviation.EndTime</INCLUDE>
        <INCLUDE>Deviation.RoadNumber</INCLUDE>
    </QUERY>
</REQUEST>
"""

response = requests.post(
    url,
    data=query.encode("utf-8"),
    headers={"Content-Type": "text/xml"},
    timeout=60
)

response.raise_for_status()

data = response.json()

# Hämta situationerna från API-svaret
situations = data["RESPONSE"]["RESULT"][0].get("Situation", [])

# Skapa en lista med trafikincidenter
rows = []

for situation in situations:

    deviations = situation.get("Deviation", [])

    # Hantera både lista och enskilt objekt
    if isinstance(deviations, dict):
        deviations = [deviations]

    for deviation in deviations:

        rows.append({
            "ID": situation.get("Id"),
            "Publiceringstid": situation.get("PublicationTime"),
            "Län": deviation.get("CountyNo"),
            "Meddelande": deviation.get("Message"),
            "Händelsetyp": deviation.get("MessageType"),
            "Händelsetypvärde": deviation.get("MessageTypeValue"),
            "Händelsekod": deviation.get("MessageCode"),
            "Händelsekodvärde": deviation.get("MessageCodeValue"),
            "Påverkansgrad": deviation.get("SeverityText"),
            "Påverkanskod": deviation.get("SeverityCode"),
            "Säkerhetsrelaterad": deviation.get("SafetyRelatedMessage"),
            "Starttid": deviation.get("StartTime"),
            "Sluttid": deviation.get("EndTime"),
            "Vägnummer": deviation.get("RoadNumber")
        })

# Skapa DataFrame
df = pd.DataFrame(rows)

# print(f"Antal trafikincidenter: {len(df)}")

# Skapa unikt filnamn med datum och tid
from datetime import datetime

timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

filename = f"trafikincidenter_{timestamp}.csv"

# Spara resultatet
df.to_csv(filename, index=False, encoding="utf-8-sig")

# print(f"Filen sparad: {filename}")

# Filnamn
filnamn = "srti_data.csv"

# Om filen redan finns: läs in och lägg till nya data
if os.path.exists(filnamn):
    gammal_data = pd.read_csv(filnamn)
    samlad_data = pd.concat([gammal_data, df], ignore_index=True)
else:
    samlad_data = df

# samlad_data = samlad_data.drop_duplicates(subset=["ID"],keep="last")
# samlad_data = samlad_data.drop_duplicates(subset=["ID", "Händelsekod"], keep="last")

# Spara den samlade filen
samlad_data.to_csv(filnamn, index=False)
