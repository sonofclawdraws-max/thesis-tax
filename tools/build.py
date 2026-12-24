"""Rebuild everything generated in this repo.

    python3 tools/build.py

1. lead/index.html        from tools/lead_template.html + the fund data in index.html
2. DATA_PROVENANCE.md     a ledger of where every fund and deal record came from
3. A free-site check      fails the build if any paid/checkout wording shows up again

index.html is the source of truth for fund and deal data (const FUNDS / const TL).
"""
import json, os, re, subprocess, sys
from urllib.parse import urlparse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from lead_tags import T, R, FUNDREGION, NEAR, TOKEN, REGION_VERIFY  # noqa: E402

PARTIAL_YEAR = 2026            # the current, unfinished year
PARTIAL_NOTE = 'deals through mid-December 2026'


def rd(p):
    return open(os.path.join(ROOT, p), encoding='utf-8').read()


def wr(p, s):
    full = os.path.join(ROOT, p)
    os.makedirs(os.path.dirname(full) or ROOT, exist_ok=True)
    open(full, 'w', encoding='utf-8').write(s)


SRC = rd('index.html')
FUNDS = json.loads(re.search(r'const FUNDS=(\[.*?\]);\n', SRC, re.S).group(1))
TL = json.loads(re.search(r'const TL=(\{.*?\});\n', SRC, re.S).group(1))
REG = {c: r for r, v in R.items() for c in v.split('|')}
# Extra lead rounds for Founder to Leader only (never scored on Thesis Tax): tools/lead_extra.json
_X = json.loads(rd('tools/lead_extra.json'))
EXTRA = _X['deals']
# Funds that appear on Founder to Leader only (no Thesis Tax score). 'years' holds the fund site so classify() knows its domain.
LEADFUNDS = [{'id': f['id'], 'name': f['name'], 'hq': f['hq'], 'years': [{'src': f['site']}]} for f in _X.get('funds', [])]
FNAME = {f['id']: f for f in FUNDS + LEADFUNDS}
assert not ({f['id'] for f in FUNDS} & {f['id'] for f in LEADFUNDS}), 'lead-only fund id clashes with a scored fund'
_ids = set(FNAME)
assert all(x['fund'] in _ids for x in EXTRA), 'lead_extra.json names a fund that is not in index.html'

# ---------------------------------------------------------------- lead page
FX = {'$': 1, '€': 1.1, '£': 1.3, 'A$': .66}


def amount(t):
    m = re.search(r'(A\$|\$|€|£)\s?([\d.]+)\s?(B|M|K)?', t)
    if not m:
        return None, False
    v = float(m.group(2)) * {'B': 1000, 'M': 1, 'K': .001, None: 1}[m.group(3)]
    return round(v * FX[m.group(1)], 2), m.group(1) != '$'


def stage(t, amt, token):
    if token:
        return None, False
    if re.search(r'pre-seed', t, re.I): return 'pre', False
    if re.search(r'series [c-g]', t, re.I): return 'c', False
    if re.search(r'series b', t, re.I): return 'b', False
    if re.search(r'series a', t, re.I): return 'a', False
    if re.search(r'\bseed\b', t, re.I): return 'seed', False
    if amt is None: return None, False
    return ('seed' if amt < 8 else 'a' if amt < 30 else 'b' if amt < 80 else 'c'), True


def build_lead():
    out = []
    for f in FUNDS:
        deals = []
        for y in f['years']:
            for d in y['deals']:
                tok = d['co'] in TOKEN
                a, fx = amount(d['round'])
                st, inf = stage(d['round'], a, tok)
                rg = REG.get(d['co'])
                deals.append({"co": d['co'], "yr": y['year'], "rd": d['round'], "st": st, "inf": inf, "tok": tok,
                              "fx": fx, "amt": a, "sec": T[d['co']].split(), "rg": rg or 'US', "rgi": rg is None,
                              "src": d['src'], "note": d['note']})
        for d in (x for x in EXTRA if x['fund'] == f['id']):
            a, fx = amount(d['round'])
            st, inf = stage(d['round'], a, False)
            rg = REG.get(d['co'])
            deals.append({"co": d['co'], "yr": d['year'], "rd": d['round'], "st": st, "inf": inf, "tok": False,
                          "fx": fx, "amt": a, "sec": T[d['co']].split(), "rg": rg or 'US', "rgi": rg is None,
                          "src": d['src'], "note": d['note'], "x": 1})
        sc = [sum(x['rate'] for x in y['deals']) / len(y['deals']) for y in f['years'] if y['deals']]
        tl = TL.get(f['id'], {})
        out.append({"id": f['id'], "name": f['name'], "hq": FUNDREGION.get(f['id'], 'US'),
                    "tax": round(sum(sc) / len(sc), 1) if sc else None, "nys": len(sc),
                    "lab": tl[max(tl, key=int)] if tl else None, "deals": deals})
    for f in LEADFUNDS:
        deals = []
        for d in (x for x in EXTRA if x['fund'] == f['id']):
            a, fx = amount(d['round'])
            st, inf = stage(d['round'], a, False)
            rg = REG.get(d['co'])
            deals.append({"co": d['co'], "yr": d['year'], "rd": d['round'], "st": st, "inf": inf, "tok": False,
                          "fx": fx, "amt": a, "sec": T[d['co']].split(), "rg": rg or 'US', "rgi": rg is None,
                          "src": d['src'], "note": d['note'], "x": 1})
        out.append({"id": f['id'], "name": f['name'], "hq": f['hq'], "tax": None, "nys": 0, "lab": None, "deals": deals})
    deals = [d for f in out for d in f['deals']]
    years = sorted({d['yr'] for d in deals})
    yrs = (f'{years[0]} to {years[-1]}' if len(years) > 3 else
           ', '.join(map(str, years[:-1])) + ' and ' + str(years[-1]) if len(years) > 1 else str(years[0]))
    stats = {'deals': len(deals), 'inferred stage': sum(d['inf'] for d in deals), 'token': sum(d['tok'] for d in deals),
             'fx': sum(d['fx'] for d in deals), 'region default': sum(d['rgi'] for d in deals),
             'no stage': sum(d['st'] is None for d in deals)}
    near = json.dumps([list(p) for p in sorted(NEAR)])
    html = (rd('tools/lead_template.html')
            .replace('__DATA__', json.dumps(out, ensure_ascii=False, separators=(',', ':')))
            .replace('__NEAR__', near)
            .replace('__NDEALS__', str(len(deals)))
            .replace('__NFUNDS__', str(sum(1 for f in out if f['deals'])))
            .replace('__YEARS__', yrs)
            .replace('__PARTIAL__', f'{PARTIAL_YEAR} is a partial year, with {PARTIAL_NOTE}')
            .replace('__NINF__', str(stats['inferred stage'])))
    assert '__' not in re.sub(r'__proto__', '', html.split('<script>')[0]), 'unfilled placeholder in lead template'
    wr('lead/index.html', html)
    print('lead/index.html:', stats)
    return out


# ---------------------------------------------------------------- provenance ledger
FUND_DOMAINS = {
    'usv': ['usv.com'], 'maveron': ['maveron.com', 'maveronvc.substack.com'], 'pointnine': ['pointnine.com'],
    'collab': ['collabfund.com', 'collaborativefund.com'], 'lowercarbon': ['lowercarbon.com', 'lowercarboncapital.com'],
    'matrix': ['matrix.vc', 'matrixpartners.com'], 'softbank': ['visionfund.com'], 'incisive': ['incisive.vc'],
}
PRESS = {'prnewswire.com': 'Press release (wire)', 'morningstar.com': 'Press release (Business Wire copy)'}
CO_INVESTOR = {'balderton.com', 'archetype.fund', 'tpg.com', 'catalyspacific.com'}
LAW = {'foleyhoag.com', 'osler.com', 'cooley.com'}
NEWS = {'techcrunch.com', 'venturebeat.com', 'theblock.co', 'blockworks.com', 'tech.eu', 'sifted.eu', 'businessinsider.com',
        'fortune.com', 'geekwire.com', 'wired.com', 'calcalistech.com', 'betakit.com', 'freightwaves.com',
        'business-standard.com', 'economictimes.com', 'entrackr.com', 'dealstreetasia.com', 'cnbctv18.com',
        'siliconangle.com', 'agfundernews.com', 'impactalpha.com', 'siliconrepublic.com', 'therealdeal.com',
        'thefashionlaw.com', 'globalventuring.com', 'privateequityinternational.com', 'uktech.news',
        'crowdfundinsider.com', 'thequantuminsider.com', 'yahoo.com', 'thenextweb.com', 'phocuswire.com', 'yale.edu',
        'nordic9.com', 'propel.africa', 'thecheckout.eu', 'eustartups.news', 'unite.ai', 'tokenpost.com',
        'thinkgeoenergy.com', 'avc.com', 'nextview.vc', 'efmaefm.org'}
AGGREGATOR = {'dealroom.co', 'pulse2.com', 'finsmes.com', 'startup.eu', 'mycapital.co.uk', 'venture5.com',
              'globalprivatecapital.org', 'techcompanynews.com', 'contentgrip.com', 'vctavern.com', 'runtimewire.com',
              'theterminal.space', 'techglobal.news', 'vioremagazine.com', 'sepe.gr', 'riseproductive.com',
              'siliconreport.com', 'iesna.com', 'winfred.uk', 'citybiz.co', 'traded.co'}
DATABASE = {'preqin.com', 'crunchbase.com', 'pitchbook.com', 'cbinsights.com', 'zoominfo.com', 'tracxn.com',
            'caplight.com', 'f4.fund', 'thevcfactory.com'}
PRIMARY_KINDS = {'Fund\'s own site', 'Company\'s own site', 'Archived fund page (Wayback Machine)',
                 'Press release (wire)', 'Press release (Business Wire copy)'}


def reg_domain(host):
    host = host.lower().removeprefix('www.').removeprefix('m.')
    parts = host.split('.')
    if len(parts) > 2 and parts[-2] in ('co', 'com', 'org') and len(parts[-1]) == 2:
        return '.'.join(parts[-3:])
    return '.'.join(parts[-2:]) if len(parts) > 1 else host


def norm(s):
    return re.sub(r'[^a-z0-9]', '', s.lower())


def fund_domains(f):
    ds = set(FUND_DOMAINS.get(f['id'], []))
    for y in f['years']:
        u = y['src']
        if 'web.archive.org' in u:
            u = re.sub(r'^https?://web\.archive\.org/web/\d+/', '', u)
        ds.add(reg_domain(urlparse(u).netloc))
    return ds


def classify(url, fund, company=None):
    """Return (source kind, flag or '') for a record's source URL."""
    host = urlparse(url).netloc.lower()
    dom = reg_domain(host)
    fds = fund_domains(fund)
    if not url:
        return 'None', 'HIGH: no source URL'
    if dom == 'archive.org':
        return 'Archived fund page (Wayback Machine)', ''
    if dom in fds or any(host.endswith(d) for d in fds):
        if '/portfolio/' in url:
            return "Fund's portfolio page", 'HIGH: portfolio page may not say who led the round; find the announcement'
        return "Fund's own site", ''
    if company:
        c, core = norm(company), norm(host.removeprefix('www.'))
        label = norm(dom.split('.')[0])
        if len(label) >= 2 and (label in c or c in core):
            return "Company's own site", ''
    if dom in PRESS:
        return PRESS[dom], ''
    if dom in CO_INVESTOR:
        return 'Co-investor or co-lead\'s site', 'MEDIUM: not the lead fund or company; confirm the lead is named'
    if dom in LAW:
        return 'Law firm deal note', 'MEDIUM: secondary; link the company or fund announcement'
    if dom in NEWS:
        return 'News outlet', 'MEDIUM: secondary; link the company or fund announcement if one exists'
    if dom in AGGREGATOR:
        return 'Aggregator / low-signal site', 'HIGH: no primary source; verify against an announcement or cut'
    if dom in DATABASE:
        return 'Third-party database page', 'HIGH: proprietary database (often login or paywall); not a public primary source'
    return 'Unclassified site', 'HIGH: unknown site; check it'


def md(s):
    return str(s).replace('|', '\\|').replace('\n', ' ')


def build_provenance(lead):
    dates = json.loads(rd('tools/provenance_dates.json'))
    added = lambda u: dates.get(u, 'this PR')
    leadmap = {(f['id'], d['co'], d['yr']): d for f in lead for d in f['deals']}
    L, flags = [], {'HIGH': 0, 'MEDIUM': 0}
    thesis_rows, deal_rows, prof_rows = [], [], []
    for f in FUNDS:
        for y in f['years']:
            u = y['src']
            if 'web.archive.org' in u:
                kind, fl = 'Archived fund page (Wayback Machine)', ''
                snap = re.search(r'/web/(\d{8})', u)
                when = f'snapshot {snap.group(1)[:4]}-{snap.group(1)[4:6]}-{snap.group(1)[6:]}' if snap else ''
            else:
                kind, fl = classify(u, f)
                when = 'live page'
                if not fl:
                    fl = 'MEDIUM: live page, not archived; the text can change. Save a Wayback snapshot'
            thesis_rows.append((f['name'], y['year'], u, kind, when, added(u), fl))
            for d in y['deals']:
                kind, fl = classify(d['src'], f, d['co'])
                m = re.search(r'(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec) (\d{4})', d['round'])
                ann = f'{m.group(1)} {m.group(2)}' if m else f"{y['year']} (no month)"
                extra = []
                if not m:
                    extra.append('no announcement month in the record')
                ld = leadmap[(f['id'], d['co'], y['year'])]
                if ld['inf']: extra.append('stage inferred from round size')
                if ld['tok']: extra.append('token purchase, not equity')
                if ld['fx']: extra.append('size converted to USD at a fixed rate')
                if ld['rgi']: extra.append('region defaulted to US')
                if d['co'] in REGION_VERIFY: extra.append('region uncertain: ' + REGION_VERIFY[d['co']])
                deal_rows.append((f['name'], y['year'], d['co'], d['round'], d['rate'], ann, d['src'], kind,
                                  added(d['src']), fl, '; '.join(extra)))
        P = f.get('profile')
        if P:
            for x in P.get('facts', []):
                kind, fl = classify(x[2], f, None)
                prof_rows.append((f['name'], x[0], x[1], x[2], kind, added(x[2]), fl))
            for g in P.get('groups', []):
                for it in g['items']:
                    kind, fl = classify(it[3], f, it[0])
                    prof_rows.append((f['name'], g['t'], ' '.join(filter(None, [it[0], it[1], it[2]])), it[3], kind,
                                      added(it[3]), fl))
    extra_rows = []
    for d in EXTRA:
        kind, fl = classify(d['src'], FNAME[d['fund']], d['co'])
        ld = leadmap[(d['fund'], d['co'], d['year'])]
        notes = [n for n, k in (('stage inferred from round size', 'inf'), ('size converted to USD at a fixed rate', 'fx'),
                                ('region defaulted to US', 'rgi')) if ld[k]]
        m = re.search(r'(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec) (\d{4})', d['round'])
        if not m: notes.append('no announcement month in the record')
        extra_rows.append((FNAME[d['fund']]['name'], d['year'], d['co'], d['round'],
                           d['src'], kind, added(d['src']), fl, '; '.join(notes)))
    for rows, i in ((thesis_rows, 6), (deal_rows, 9), (prof_rows, 6), (extra_rows, 7)):
        for r in rows:
            for k in flags:
                if r[i].startswith(k): flags[k] += 1
    primary = sum(1 for r in deal_rows if not r[9])
    xprimary = sum(1 for r in extra_rows if not r[7])

    L.append('# Data provenance ledger\n\n')
    L.append('Generated by `python3 tools/build.py` from the data in `index.html` and `tools/lead_tags.py`. '
             'Do not edit by hand; fix the data and rebuild.\n\n')
    L.append('## How records were made\n\n')
    L.append('- **Method, every fund and deal record:** compiled by hand by the author from public web pages: fund websites '
             '(current and Wayback Machine snapshots), company announcements, press releases and news reports. '
             'Each deal is a round the source says the fund led or co-led. Nothing comes from private, paid or '
             'licensed datasets, and no fund or LP supplied data.\n')
    L.append('- **Ratings (0 / 10 / 25%) and Specific/Generic thesis labels** are the author\'s judgment against the '
             'thesis text shown for that year. They are opinions, not facts from the source.\n')
    L.append('- **Sector tags** (`tools/lead_tags.py` `T`) are hand-assigned from each deal\'s description. '
             '**Region tags** (`R`) are hand-assigned from the company\'s reported HQ; anything untagged defaults to US.\n')
    L.append('- **Derived in the build (Founder to Leader only):** round stage is inferred from round size when the '
             'source gives no stage name (<$8M seed, <$30M A, <$80M B, else C+); non-USD sizes are converted at fixed '
             'rates (EUR 1.1, GBP 1.3, AUD 0.66); token purchases get no stage.\n')
    L.append('- **Date columns:** *Announced* is the month in the record (from the source). *Added* is the date the '
             'source URL first appeared in this repo\'s git history (`tools/provenance_dates.json`). Pages were not '
             're-fetched for this ledger; source types are classified by domain.\n')
    L.append('- **Mandate Checker (/mandate/)** ships no fund data. Its sample, "Example Seed Fund I", is fictional.\n')
    L.append('\n## Flag levels\n\n')
    L.append('- **HIGH**: no public primary source (aggregator, database page, unknown site, or a page that may not '
             'name the lead). Verify against an announcement, or cut the record.\n')
    L.append('- **MEDIUM**: public but secondary (news, law firm, co-investor), or a live thesis page with no '
             'archived copy. Fine to keep; swap in a primary link when you find one.\n')
    L.append('- *(blank)*: primary source: the fund\'s or company\'s own site, a wire press release, or a Wayback '
             'snapshot of the fund\'s site.\n')
    L.append(f'\n## Summary\n\n- Funds: {len(FUNDS)} · deals: {len(deal_rows)} · thesis sources: {len(thesis_rows)} · '
             f'profile items: {len(prof_rows)}\n- Deals with a primary source: {primary} of {len(deal_rows)}\n'
             f'- Extra lead rounds (Founder to Leader only, not scored): {len(extra_rows)}, {xprimary} with a primary source; '
             f'lead-only funds: {len(LEADFUNDS)} ({", ".join(f["name"] for f in LEADFUNDS)})\n'
             f'- HIGH flags: {flags["HIGH"]} · MEDIUM flags: {flags["MEDIUM"]}\n')

    def table(title, head, rows):
        L.append(f'\n## {title}\n\n| ' + ' | '.join(head) + ' |\n|' + '---|' * len(head) + '\n')
        for r in rows:
            L.append('| ' + ' | '.join(md(x) for x in r) + ' |\n')

    hi = [r for r in deal_rows if r[9].startswith('HIGH')] + [r for r in prof_rows if r[6].startswith('HIGH')]
    L.append(f'\n## Cut-or-verify list ({len(hi)} HIGH records)\n\n')
    for r in deal_rows:
        if r[9].startswith('HIGH'):
            L.append(f'- [ ] **{md(r[2])}** ({md(r[0])}, {r[1]}): {r[6]} · {r[9][6:]}\n')
    for r in prof_rows:
        if r[6].startswith('HIGH'):
            L.append(f'- [ ] Profile, **{md(r[0])}** / {md(r[1])}: {md(r[2])}: {r[3]}\n')
    table('Thesis sources (one per fund-year)', ['Fund', 'Year', 'Source', 'Type', 'Captured', 'Added', 'Flag'], thesis_rows)
    table('Deal records', ['Fund', 'Year', 'Company', 'Round as recorded', 'Rate %', 'Announced', 'Source', 'Type',
                           'Added', 'Flag', 'Inferred / notes'], deal_rows)
    L.append('\n## Extra lead rounds (Founder to Leader only)\n\nFrom `tools/lead_extra.json`: 2025 rounds for the scored funds, '
             'plus pre-seed/seed lead funds that have no Thesis Tax score. These rounds help match founders '
             'to funds; they are **not** rated and do not change any Thesis Tax score. Gathered with AI-assisted web search in December 2026: each source is a page that names the '
             'fund as lead or co-lead. Many are aggregator pages (flagged HIGH below); swap in the announcement when you '
             'find it.\n')
    for r in extra_rows:
        if r[7].startswith('HIGH'):
            L.append(f'- [ ] **{md(r[2])}** ({md(r[0])}, {r[1]}): {r[4]} · {r[7][6:]}\n')
    table('Extra lead-round records', ['Fund', 'Year', 'Company', 'Round as recorded', 'Source', 'Type', 'Added', 'Flag',
                                      'Inferred / notes'], extra_rows)
    table('Investment-profile items', ['Fund', 'Group / fact', 'Record', 'Source', 'Type', 'Added', 'Flag'], prof_rows)
    unscored = [(f['name'], y, why) for f in FUNDS for y, why in (f.get('unscored') or {}).items()]
    table('Fund-years shown as not scored', ['Fund', 'Year', 'Reason shown'], unscored)
    L.append('\n## Other third-party material on the site\n\n'
             '- Quotes in "From the VCs" (home page): Fred Wilson on AVC (avc.com/?p=4775, avc.com/?p=2386); a '
             'paraphrase of NextView Ventures (nextview.vc/?p=2733); a paraphrase of the EFMA 2014 style-drift paper '
             '(efmaefm.org). Words belong to their authors; linked at the point of use.\n'
             '- Fonts: Inter Tight and IBM Plex Mono via Google Fonts (SIL Open Font License 1.1) on /lead/ and /mandate/.\n'
             '- Fund and company names are their owners\' trademarks, used only to identify them.\n')
    L.append('\n## Private-data audit\n\n'
             'Every file in every commit of this repo\'s history was searched for InvestorMatch exports, match or LP '
             'scores, campaign/UTM fields and email addresses. None were found. The only hits were ordinary words '
             '("AI agents for B2B ad campaigns" in a deal note; "investor matcher" in page metadata). '
             'Re-run that check with `python3 tools/build.py --audit-history`.\n')
    L.append('\n## Removed in the free-site cleanup\n\n'
             '- The paid-report order form and its `eligible-funds` list (fund thesis quotes and year ranges used only '
             'to pre-fill orders) were deleted from `index.html`.\n'
             '- Funds with no scorable year (Incisive Ventures, Rock Health, Tusk Venture Partners) were removed, along '
             'with records sourced only from paid databases (Preqin, Crunchbase, PitchBook and similar).\n')
    wr('DATA_PROVENANCE.md', ''.join(L))
    print(f'DATA_PROVENANCE.md: {len(deal_rows)} deals, {primary} primary, HIGH {flags["HIGH"]}, MEDIUM {flags["MEDIUM"]}')


# ---------------------------------------------------------------- free-site check
BANNED = [r'\$\s?49\b', r'shopify', r'\bcheckout\b', r'/cart\b', r'cart/add', r'variant[_ -]?id', r"\bVID\s*=",
          r'(?<!the-)\bstripe\b',  # the one news URL slug 'the-stripe-for-b2b-payments' is allowed
           r'REPORT_URL', r'full report', r'paid report', r'payment link', r'\bbuy button',
          r'class="buy"', r"getElementById\('buy'\)"]


def site_files():
    try:
        files = subprocess.check_output(['git', 'ls-files', '--cached', '--others', '--exclude-standard'], cwd=ROOT).decode().splitlines()
    except Exception:
        files = [os.path.relpath(os.path.join(d, f), ROOT) for d, _, fs in os.walk(ROOT) if '.git' not in d for f in fs]
    files += ['lead/index.html', 'x/index.html', 'DATA_PROVENANCE.md']
    return sorted({f for f in files if f.endswith(('.html', '.md', '.py', '.json', '.js', '.css', '.txt'))
                   and f != 'tools/build.py' and os.path.exists(os.path.join(ROOT, f))})


def check_free():
    bad = []
    for f in site_files():
        for i, line in enumerate(rd(f).splitlines(), 1):
            for p in BANNED:
                for m in re.finditer(p, line, re.I):
                    bad.append(f'{f}:{i}: {line[max(0, m.start() - 40):m.end() + 40]}')
    if bad:
        print('FREE-SITE CHECK FAILED: paid/checkout wording found:\n  ' + '\n  '.join(bad))
        sys.exit(1)
    print(f'free-site check: OK ({len(site_files())} files, 0 paid/checkout references)')


def audit_history():
    pat = r'investormatch|investor[ _-]?match|campaign|utm_|lp_score|match_score|[\w.+-]+@[\w-]+\.[a-z]{2,}'
    revs = subprocess.check_output(['git', 'rev-list', '--all'], cwd=ROOT).decode().split()
    hits = set()
    for c in revs:
        r = subprocess.run(['git', 'grep', '-I', '-n', '-o', '-i', '-E', '.{0,50}(' + pat + ').{0,50}', c], cwd=ROOT,
                           capture_output=True, text=True)
        hits.update(l.split(':', 1)[1] for l in r.stdout.splitlines())
    print(f'history audit: {len(revs)} commits searched; {len(hits)} distinct hits (review them):')
    for h in sorted(hits):
        print('  ', h[:200])


def build_x():
    out = []
    for f in sorted(FUNDS, key=lambda f: f['name'].lower()):
        ys = [{'y': y['year'], 't': round(sum(d['rate'] for d in y['deals']) / len(y['deals']), 2), 'n': len(y['deals']),
               'd': sum(d['rate'] == 25 for d in y['deals'])} for y in sorted(f['years'], key=lambda y: y['year']) if y['deals']]
        tl = TL.get(f['id'], {})
        out.append({'id': f['id'], 'name': f['name'], 'hq': FUNDREGION.get(f['id'], 'US'),
                    'lab': tl[max(tl, key=int)] if tl else None, 'ys': ys})
    html = (rd('tools/x_template.html').replace('__DATA__', json.dumps(out, ensure_ascii=False, separators=(',', ':')))
            .replace('__PY__', str(PARTIAL_YEAR)).replace('__PARTIAL__', f'{PARTIAL_YEAR} is a partial year, with {PARTIAL_NOTE}'))
    wr('x/index.html', html)
    print(f'x/index.html: {len(out)} funds')


if __name__ == '__main__':
    if '--audit-history' in sys.argv:
        audit_history()
        sys.exit(0)
    lead = build_lead()
    build_x()
    build_provenance(lead)
    check_free()
