# commands/tools.py
import os
import json
import geocoder
import urllib.parse
import webbrowser
from geopy.geocoders import Nominatim
from geopy.distance import geodesic
from datetime import datetime
from commands.registry import comando
from core.config import REMINDERS_FILE


class ToolFunctions:
    def __init__(self):
        self.geocoder = Nominatim(user_agent="gas_pro_automation")
        self.reminders = self._load_reminders()

    def _load_reminders(self):
        if os.path.exists(REMINDERS_FILE):
            with open(REMINDERS_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        return []

    @comando(["distancia de"])
    def calc_distance(self, text):
        words = text.split()
        try:
            de_idx, a_idx = words.index("de"), words.index("a")
            c1, c2 = " ".join(words[de_idx+1:a_idx]), " ".join(words[a_idx+1:])
            l1, l2 = self.geocoder.geocode(c1), self.geocoder.geocode(c2)
            if l1 and l2:
                dist = geodesic((l1.latitude, l1.longitude),
                                (l2.latitude, l2.longitude)).kilometers
                return f"La distancia métrica entre {c1} y {c2} es de {dist:.0f} kilómetros."
        except ValueError:
            pass
        return "Formato erróneo. Intenta con: calcula la distancia de Piura a Lima."

    @comando(["ubicación", "donde estoy"])
    def fetch_ip_location(self, text):
        g = geocoder.ip('me')
        if g.city and g.country:
            return f"Estamos detectando conexión desde {g.city}, {g.country}."
        return "Fallo al triangular la señal IP local."

    @comando(["buscar en google", "busca en google"])
    def execute_google_search(self, text):
        query = text.replace("buscar en google", "").replace(
            "busca en google", "").strip()
        if query:
            webbrowser.open(
                f"https://www.google.com/search?q={urllib.parse.quote(query)}")
            return f"Protocolo web activado. Buscando {query}."
        return "Especifica qué deseas que busque."
