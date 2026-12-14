"""Opening claims (topic contains 오프닝) of the B guides: id, faction, title head, and the 필수 part of the text."""
import csv, glob, sys, re
F = sys.argv[1].split(',')
for p in sorted(glob.glob('gaia-rl/research/strategy/claims-new/B*.csv')):
    for row in csv.reader(open(p)):
        if len(row) > 9 and row[5] in F and '오프닝' in row[6]:
            text = row[8] + ' ' + row[9]
            m = re.search(r'필수[^:：]*[:：]?(.{0,170})', text)
            print(row[0], row[5], '|', row[7][:45], '|', m.group(1).split('이득')[0] if m else '-')
