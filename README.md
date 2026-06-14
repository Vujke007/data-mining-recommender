# Sistem preporuke: Šta još da kupim? — Data Mining završni projekat

Tema: **Sistem preporuka — “Šta još da kupim?”**

Projekat simulira recommendation engine za online prodavnicu. Korisnik unosi proizvode koji su već u korpi, a aplikacija u realnom vremenu vraća preporuke nalik na “Customers also bought”.

## Šta projekat sadrži

- FP-Growth asocijativna pravila
- Metrike: support, confidence, lift
- Collaborative filtering pristup kroz ALS latentne faktore
- Business scoring kroz simuliranu maržu proizvoda
- Diversity filtriranje kroz MMR algoritam
- Streamlit web aplikaciju
- Interaktivni network graph pravila
- Objašnjenja preporuka u korisničkom jeziku

## Pokretanje na Windows-u u VS Code

Otvori terminal u folderu projekta i pokreni:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

Ako PowerShell blokira aktivaciju:

```powershell
Set-ExecutionPolicy RemoteSigned -Scope CurrentUser
.\venv\Scripts\Activate.ps1
```

## Treniranje modela

U ZIP-u su već uključeni istrenirani demo modeli, pa aplikacija radi odmah. Ako želiš ponovo trenirati:

```powershell
python train_model.py
```

## Korišćenje pravog Instacart dataseta

Projekat automatski koristi demo Instacart-like podatke ako nema realnog dataseta. Za realni dataset ubaci sljedeće fajlove u `data/raw/`:

- `products.csv`
- `order_products__prior.csv`
- opciono: `departments.csv`

Zatim pokreni:

```powershell
python train_model.py
streamlit run app.py
```

## Struktura projekta

```text
data-mining-recommender-final/
├── app.py
├── train_model.py
├── requirements.txt
├── README.md
├── data/
│   ├── raw/
│   └── processed/
├── models/
│   ├── association_rules.csv
│   ├── als_recommendations.csv
│   ├── product_catalog.csv
│   ├── product_margins.csv
│   └── metrics.json
├── notebooks/
│   └── 01_data_mining_recommender.ipynb
├── presentation/
│   └── data_mining_recommender_presentation.pptx
└── utils/
    └── recommender.py
```

## Kako radi scoring

Finalni skor kombinuje:

- confidence i lift iz FP-Growth pravila
- similarity score iz ALS modela
- business margin proizvoda
- MMR diversity kaznu za previše slične preporuke

Primjer objašnjenja:

> Kupci koji kupe Banana + Greek Yogurt kupe Granola u 68% slučajeva.

## Kratak tekst za odbranu

Cilj projekta je povećanje vrijednosti korpe u online prodavnici kroz preporuke dodatnih proizvoda. Sistem kombinuje FP-Growth pravila, koja su objašnjiva i dobra za market basket analizu, sa ALS collaborative filtering modelom, koji hvata šire obrasce ponašanja kupaca. Da bi preporuke imale poslovnu vrijednost, finalni skor uključuje maržu proizvoda, a MMR algoritam sprječava da korisnik dobije previše sličnih preporuka. Rezultat je Streamlit aplikacija sa real-time preporukama, objašnjenjima i interaktivnim grafom pravila.


## Napomena
Nazivi proizvoda i interfejs su prilagođeni na srpski jezik. Network graph je podešen da radi sa UTF-8 znakovima.
