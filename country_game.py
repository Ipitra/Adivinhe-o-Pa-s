"""
country_game.py

Solução completa do "Country Guessing Game" em um único arquivo.

Contém:
    - CountryScraper: faz o scraping dos países em
      https://www.scrapethissite.com/pages/simple/ usando requests + bs4,
      e salva/carrega os dados em countries.csv usando pandas.
    - Game: conduz a partida (dicas de área, população e capital,
      modo "morte súbita" e contagem de pontuação).
    - main(): verifica se countries.csv já existe; se existir, carrega
      os dados localmente, caso contrário faz o scraping e salva.
"""

import os
import random

import requests
import pandas as pd
from bs4 import BeautifulSoup


class CountryScraper:
    """Responsável por extrair, salvar e carregar os dados dos países."""

    URL = "https://www.scrapethissite.com/pages/simple/"

    def __init__(self, csv_path: str = "countries.csv"):
        self.csv_path = csv_path
        self.countries = []  # lista de dicionários: {Name, Capital, Population, Area}

    def scrape(self):
        """
        Faz a requisição HTTP à página alvo, faz o parsing do HTML com
        BeautifulSoup e extrai Nome, Capital, População e Área de cada país.

        Retorna a lista de dicionários com os dados coletados.
        """
        print("Fetching country data from the web, please wait...")

        response = requests.get(self.URL, timeout=15)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")

        country_divs = soup.find_all("div", class_="country")

        countries = []
        for div in country_divs:
            name_tag = div.find("h3", class_="country-name")
            capital_tag = div.find("span", class_="country-capital")
            population_tag = div.find("span", class_="country-population")
            area_tag = div.find("span", class_="country-area")

            if not (name_tag and capital_tag and population_tag and area_tag):
                # Pula qualquer bloco malformado / incompleto
                continue

            name = name_tag.get_text(strip=True)
            capital = capital_tag.get_text(strip=True)

            try:
                population = int(population_tag.get_text(strip=True))
            except ValueError:
                population = 0

            try:
                area = float(area_tag.get_text(strip=True))
            except ValueError:
                area = 0.0

            countries.append(
                {
                    "Name": name,
                    "Capital": capital,
                    "Population": population,
                    "Area": area,
                }
            )

        self.countries = countries
        print(f"Scraped {len(self.countries)} countries successfully!")
        return self.countries

    def save(self):
        """Salva os dados coletados em um arquivo CSV usando pandas."""
        if not self.countries:
            raise ValueError("No country data to save. Run scrape() first.")

        df = pd.DataFrame(self.countries, columns=["Name", "Capital", "Population", "Area"])
        df.to_csv(self.csv_path, index=False)
        print(f"Data saved to '{self.csv_path}'.")

    def load(self):
        """Carrega os dados de países a partir do arquivo CSV local."""
        if not os.path.exists(self.csv_path):
            raise FileNotFoundError(f"'{self.csv_path}' not found.")

        df = pd.read_csv(self.csv_path)
        self.countries = df.to_dict(orient="records")
        print(f"Loaded {len(self.countries)} countries from '{self.csv_path}'.")
        return self.countries

    def get_countries(self):
        """Retorna a lista de países já carregados/coletados (dicionários)."""
        return self.countries


class Game:
    """Controla o fluxo de uma partida do jogo de adivinhação de países."""

    def __init__(self, countries):
        """
        countries: lista de dicionários, cada um com as chaves
                   'Name', 'Capital', 'Population' e 'Area'.
        """
        self.countries = countries
        self.score = 0

    def _show_hint(self, country):
        print()
        print(f"Country Area: {country['Area']} km²")
        print(f"Population: {country['Population']}")
        print(f"Capital: {country['Capital']}")

    def start(self):
        """Inicia e executa a partida completa."""
        print("Welcome to the Country Guessing Game!")
        print("Try to guess the country based on its area.")
        print("Type 'exit' to quit the game.")

        total = len(self.countries)

        for country in self.countries:
            self._show_hint(country)
            guess = input("> Your guess: ").strip()

            if guess.lower() == "exit":
                print(f"\nThanks for playing! Your final score is {self.score}/{total}.")
                return

            if guess.lower() == str(country["Name"]).strip().lower():
                self.score += 1
                print("\nCorrect!")
            else:
                print(f"\nWrong! The correct answer was {country['Name']}.")
                break

        print(f"\nGame over! Your final score is {self.score}/{total}.")


CSV_FILE = "countries.csv"


def load_countries():
    """Garante que os dados dos países estejam disponíveis, via CSV ou scraping."""
    scraper = CountryScraper(csv_path=CSV_FILE)

    if os.path.exists(CSV_FILE):
        scraper.load()
    else:
        scraper.scrape()
        scraper.save()

    return scraper.get_countries()


def main():
    countries = load_countries()

    if not countries:
        print("No country data available. Exiting.")
        return

    # Embaralha a ordem para que cada partida seja diferente
    random.shuffle(countries)

    game = Game(countries)
    game.start()


if __name__ == "__main__":
    main()
