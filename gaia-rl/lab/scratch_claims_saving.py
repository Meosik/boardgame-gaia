"""Claims about saving resources for a later round, from gaia-strategy-claims.csv (read only): id, edition, faction, situation, claim."""
import csv
import re
from pathlib import Path

path = Path(__file__).resolve().parents[1]/'research/strategy/gaia-strategy-claims.csv'
pattern = re.compile('아끼|아껴|비축|저축|이월|자원을? ?(을 )?남|남기|남겨|모아|다음 라운드|미루|미룸|미뤄|쌓아')
topic = re.compile('광석|크레딧|돈|자원|큰 건물|대형|수입')
for row in csv.reader(path.open()):
    text = ' | '.join(row[4:12])
    if pattern.search(text) and topic.search(text):
        print(row[0], row[2][:11], text[:420])
