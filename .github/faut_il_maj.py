import datetime as dt
import json
import os
import time
import urllib.request

VERSION = "https://bertrand3131.github.io/meteo-vtt/version.json"
HEURES = (5, 8, 11, 14, 17, 20)


def rendez_vous(maintenant):
    jour = maintenant.replace(minute=0, second=0, microsecond=0)
    passes = [jour.replace(hour=h) - dt.timedelta(days=j) for j in (0, 1) for h in HEURES]
    return max(r for r in passes if r <= maintenant)


def faut_il(evenement, genere, maintenant):
    if evenement != "schedule" or not genere:
        return True
    return dt.datetime.strptime(genere, "%Y-%m-%dT%H:%M") < rendez_vous(maintenant)


def lire_genere():
    try:
        with urllib.request.urlopen("%s?t=%d" % (VERSION, time.time()), timeout=30) as r:
            return json.load(r)["genere"]
    except Exception as e:
        print("version.json illisible :", e)
        return None


if __name__ == "__main__":
    evenement = os.environ.get("GITHUB_EVENT_NAME", "")
    if evenement == "workflow_dispatch" and os.environ.get("AUTO") == "true":
        evenement = "schedule"
    genere = lire_genere() if evenement == "schedule" else None
    maintenant = dt.datetime.now()
    faire = "true" if faut_il(evenement, genere, maintenant) else "false"
    print("evenement=%s genere=%s maintenant=%s faire=%s" % (evenement, genere, maintenant.strftime("%Y-%m-%dT%H:%M"), faire))
    sortie = os.environ.get("GITHUB_OUTPUT")
    if sortie:
        with open(sortie, "a", encoding="utf-8") as f:
            f.write("faire=%s\n" % faire)
