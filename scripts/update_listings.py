#!/usr/bin/env python3
"""Refresh the listing cards in index.html from Kathy's team IDX feed.

Pulls the newest active listings from the Roni & Co. / Charleston Trident MLS
endpoint that powers kathy.roniandcorealestate.com, keeps the team's own
listings, and rewrites the cards between the LISTINGS:START / LISTINGS:END
markers in index.html. Exits 0 whether or not anything changed.
"""
import json, re, sys, urllib.request

ENDPOINT = 'https://kathy.roniandcorealestate.com/pages/search.php'
QUERY = ('data={"q_limit":60,"mlsId":"253","states":"SC","q_sort":"createdAt-",'
         '"save_search_session":false,"status":"1",'
         '"propertyType":"Multi-Family|Residential|Residential Lease|Vacant Land|Condo/Townhome|Manufactured Home|",'
         '"q_prioritize":"agents.0.id=10504|office.id=10018"}')
CARDS = 6

def slug(s):
    return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')

def pull():
    req = urllib.request.Request(ENDPOINT, data=QUERY.encode(),
        headers={'User-Agent': 'Mozilla/5.0', 'Content-Type': 'application/x-www-form-urlencoded'})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)

def card(l):
    a = l['address']
    url = (f"https://kathy.roniandcorealestate.com/search/south-carolina/"
           f"{slug(a['city'])}/none/{slug(a['street'])}-bid-{l['blossorId']}")
    photo = l.get('main_photo') or (l.get('photos') or [''])[0]
    if photo:
        photo += ('&' if '?' in photo else '?') + 'width=800&quality=80'
    ba = l['totalBaths']
    ba_s = f'{ba:g}' if isinstance(ba, float) else str(ba)
    return (f'<a class="lcard" href="{url}"><div class="im" style="background:#fffaf0 url({photo}) center/cover no-repeat">'
            f'<span class="chip">{l["mlsStatus"]}</span></div>'
            f'<div class="bd"><div class="pr">{l["price_formatted"]}</div>'
            f'<div class="ad">{a["street"]}, {a["city"]}, SC {a["zip"]}</div>'
            f'<div class="ft">{l["bedrooms"]} bd &middot; {ba_s} ba &middot; {l["sqFeet"]:,} sqft</div>'
            f'<div class="sm2">Listing courtesy of {l["office"]["name"]} &middot; MLS #{l["mlsNum"]}</div></div></a>')

def main():
    data = pull()
    team = [l for l in data.get('data', []) if 'Roni' in l.get('office', {}).get('name', '')]
    if len(team) < 3:
        print('too few team listings, keeping existing cards', file=sys.stderr)
        return
    block = '<!-- LISTINGS:START --><div class="lc">' + ''.join(card(l) for l in team[:CARDS]) + '</div><!-- LISTINGS:END -->'
    path = 'index.html'
    html = open(path).read()
    new = re.sub(r'<!-- LISTINGS:START -->.*?<!-- LISTINGS:END -->', block, html, flags=re.S)
    if new != html:
        open(path, 'w').write(new)
        print(f'updated {len(team[:CARDS])} cards')
    else:
        print('no change')

if __name__ == '__main__':
    main()
