# DPIA doccheck

## Ratkaistu ongelma ja käyttäjä

Ongelma on se, että tietoturvan vaikutusten arviointiin ei vielä ole harmonisoituja prosesseja,
yhtenäisiä dokumentointikäytöntöjä eikä organisaatioidenvälisiä vastavuoroisia tunnistamisia ja
tunnustamisia.

Tästä johtuen eri tuotteiden dokumentaatio voi olla hyvin eri muodossa ja on vaikea nähdä, onko
yhden organisaation edellyttämiin kysymyksiin vastattu jo muualla, tyydyttävällä tasolla.

Tämän työkalun aiottu käyttäjä on organisaation tietohallinnon henkilö, joka arvioi työmäärää ja
aikaa, jonka koko tietojenkäsittelyn vaikutusten arvionti (DPIA) tulee yksittäisen tuotteen osalta
vaatimaan. Työkalusta voi hyötyä myös ratkaisutoimittaja, joka tahtoo oma-alotteisesti edistää
dokumentaationsa sopivuutta asiakkaan vaatimuksiin.

## Rajaus

Tämän työkalun ei ole tarkoitus kattaa koko DPIA-prosessia, ei auttaa dokumentaation luomisessa
eikä poistaa mitään vastuuta ihmisiltä.

Työkalun pohjana on nyt EU:n ehdottama DPIA-dokumentaatiopohja, joka on vielä kehitysvaiheessa.

## Käynnistäminen / katselu

```python
#!/bin/bash
# Starts Document check. The first start installs the Python packages in this folder (.venv).
cd "$(dirname "$0")" || exit 1
if [ ! -x .venv/bin/python ]; then
  echo "First start: installing the packages. This needs a network connection."
  if command -v uv >/dev/null; then uv venv -q .venv && uv pip install -q --python .venv/bin/python -r requirements.txt
  else python3 -m venv .venv && .venv/bin/python -m pip install -q -r requirements.txt; fi || { rm -rf .venv; echo "Installing did not work."; read -r -p "Press Enter to close."; exit 1; }
fi
exec env PYTHONDONTWRITEBYTECODE=1 .venv/bin/python app/server.py "$@"
```

## Tekninen toteutus

Toteuttettu Claude Coden kanssa, toteutuskielenä python.

## AI:n rooli ja ihmisen päätösvalta

Tekoäly auttaa ihmistä hahmottamaan eri formaateissa olevien dokumenttien yhtäläisyyksiä,
eroavuuksia ja ristiriitoja.

Pikaisen kokeilun perusteella tekoäly löytää dokumenteista paljon sellaista, mikä ihmiseltä jää
huomaamatta.

Vastuu koko DPIA-prosessista jää ihmiselle. Työkalu ei myöskään pyri antamaan minkäänlaista sitovaa
arviota DPIA-prosessin vaatimasta työmäärästä. Työkalu pyrkii lähinnä havainnollistamaan sitä,
kuinka paljon työtä kenties on odotettavissa ja auttaa näin aikatauluttamaan ja resursoimaan
DPIA-prosessia paremmin kuin pelkästään aiempien prosessien keskimääräisiin toteutumisaikoihin
perustuvat ennusteet.

## Käytetty testiaineisto

Useita eri kaavakkeita tietoturvan dokumentointiin, kansiossa `templates`.

Kaavakkeiden perusteella luodut synteettiset testitapaukset, kansiossa `documents`.

## Riskit ja rajoitteet

Osa tietoturvaan ja -suojaan liittyvästä dokumentaatiosta saattaa olla luottamuksellista. Sitä ei
voi huoletta antaa minkä hyvänsä tekoälyn pureksittavaksi.

Työkalua käyttävän organisaation on huolehdittava riittävästä perehdytyksestä ja siitä, että
käytännöt esimerkiksi organisaation sisäisen luotetun tekoälyn käyttöön ovat kunnossa ja että myös
dokumentaatiota toimittavat tahot ovat tietoisia sen käytöstä.

## Käytetyt AI-avusteiset kehitysvälineet

Claude Code. Siirrettävyys eri agenttien välillä testattu myös ChatGPT:n kanssa.

## Demo

Katso video `demo.mp4`.
