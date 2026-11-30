# The Sound of PhonePe

A sonic branding case study by **Bhargav Ram**, made as a solo sound design project for **DES648 Music Technology (Sonic branding), IIT Kanpur**. It's a concept project for PhonePe and isn't affiliated with the company.

The project builds a sonic identity for PhonePe. That covers three earcons (payment received, payment successful, message sent), a campus hunt for the "hero" sound recorded on a Zoom H4n Pro, and a re-score of PhonePe's *Remittances* TV ad.

- Live page: https://bhargavramch.com/phonepe-sonic-branding
- Repo: https://github.com/BbsvgFace/Phonepe-sonic

## What's in here

| Path | What it is |
| --- | --- |
| `index.html` | The whole case study as one static page (HTML, CSS and JS, no build step). Open it in a browser or serve the folder. |
| `data.js` | Map data for the India globe. |
| `img/` | Images used on the page, including the brand references, sound-hunt objects, sampler photos, DAW screenshots and the H4n photo. |
| `media/` | Audio and video used on the page. It holds the earcons (`ui-*.mp3`), the sampler clips (`hunt/`), the film's picture track (`film.mp4`) with its original and re-scored soundtracks (`orig.mp3`, `new.mp3`), the muted background loop (`film-loop.mp4`) and the lightsaber and Wilhelm easter eggs. |
| `framer/PhonePeSonicCaseStudy.tsx` | Generated Framer code component that renders the same page inside the Framer site. Don't edit it by hand. |
| `tools/build_framer.py` | Generates the Framer component from `index.html`. |
| `tools/qa/` | QA scripts: Playwright layout audit across screen widths, element screenshots, contact sheets, a video autoplay check and a background-cutout helper. |
| `source/` | Raw project material. None of it is loaded by the page. |

### `source/`

| Folder | Contents |
| --- | --- |
| `presentation/` | Final course presentation (PDF). |
| `ad-film/` | The original PhonePe *Remittances* ad and the final re-scored cut (`.mov`). |
| `earcons/final/` | Lossless WAV masters of the three chosen earcons. |
| `earcons/explorations/` | WAV exports of the earcon explorations (notification, message received, money received). |
| `foley-recordings/` | Full-length field recordings from the sound hunt (coins, notes, cards, locks, temple bells, books, cycle bell, PVC pipe, droplet, whoosh and others). |
| `sfx/` | Original Wilhelm scream and lightsaber files used for the easter eggs. |
| `photos/` | The original photos and screenshots: H4n Pro recorder, GarageBand session, PhonePe logo, sampler objects and ad stills. |
| `design-references/` | References and review screenshots used while designing the page: the Rerouting Devotion hero, heading type settings, the pill and meta-row styles, and before shots. |

## Running it locally

```bash
python3 -m http.server 8765
# open http://localhost:8765
```

The hero title uses **Clash Display** (Semibold), loaded from Fontshare. The body text is Figtree from Google Fonts.

## Updating the Framer page

The Framer site renders this page through a code component, so `index.html` is the single source of truth.

1. Edit `index.html` and commit and push it.
2. Run `python3 tools/build_framer.py <commit-sha>` with the SHA of that commit. This rewrites `framer/PhonePeSonicCaseStudy.tsx`:
   - The CSS is scoped to the component.
   - Media queries become container queries, so the layout follows the component's width.
   - Asset paths point to `cdn.jsdelivr.net/gh/BbsvgFace/Phonepe-sonic@<sha>/`.
3. Commit and push the regenerated `.tsx`.
4. In Framer (project "Portfolio 2.0", page `/phonepe-sonic-branding`), replace the contents of the code file `PhonePeSonicCaseStudy.tsx` with the new `.tsx`, then publish.

The Framer page has Desktop, Tablet (810px) and Phone (390px) breakpoints. The site's own nav and footer sit around the component, so the page's built-in nav and footer are left out of the Framer version.

## Deploying elsewhere

It's a plain static site. On Vercel, use the "Other" framework preset. `.vercelignore` keeps `source/`, `tools/` and `framer/` out of the deployment.

## Credits

- The PhonePe ad film, its footage, original soundtrack and the PhonePe brand belong to PhonePe and are used here for an academic project.
- Foley recordings, earcons, the re-score and the case study are by Bhargav Ram.
