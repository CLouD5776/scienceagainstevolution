# Handover: Science Against Evolution (SAGE) site

For any AI or person picking this up cold. Last verified: 24 December 2026.

## What this is

A static archive of *Disclosure*, the Science Against Evolution newsletter
(October 1996 to December 2021, 303 issues, plus two 2022 articles), written
mainly by "Do-While Jones". The newsletter has ended, so the job is
**preservation**: keep it readable, linked and searchable. Do not rewrite the
author's words or arguments. Fix files, links and markup only.

The repository is **public**. Do not commit private notes, working reports or
personal data.

## How it is deployed

- Host: Cloudflare Pages, project `scienceagainstevolution`. Pushing to `main`
  deploys. Site: https://scienceagainstevolution.pages.dev (also served at
  www.scienceagainstevolution.com and scienceagainstevolution.co.uk).
- Only files listed in `tools/public_files.json` are published. **A new file
  that is not added to that list will not appear on the site.** This file,
  `tools/` and `*.bak` are not published.
- The live site matches the output of `tools/build_public_release.py`. The exact
  build command is set in the Cloudflare dashboard and was not checked.
- Cloudflare serves `index.html` as a folder's default page, **not**
  `index.htm`. Paths are case-sensitive. Cloudflare's limit is 25 MiB per file.

Test a build locally (the output folder must be new or empty):

    python3 tools/build_public_release.py --site-dir . \
      --public-manifest tools/public_files.json \
      --output /tmp/sage-public --max-file-bytes 26214400
    python3 -m http.server 8765 --directory /tmp/sage-public

## File map

| Pattern | What it is |
|---|---|
| `v12i3f.htm` | Article: volume 12, issue 3. Last letter is the type: `f` feature, `e` email, `n` evolution in the news, `a` about us, `c` calendar, `b` book review (a loose convention) |
| `220701.htm`, `220824.htm` | The two 2022 articles |
| `vol12-3.pdf` | Whole newsletter issue as a PDF |
| `images/v12i3g1.jpg` | Figure 1 for volume 12, issue 3 |
| `news96.htm` to `news21.htm` | Yearly contents pages, reached from `newsletters.htm` |
| `links96.htm` to `links21.htm` | "Web Site of the Month" columns by year |
| `topics*.htm` | Index by subject |
| `john*.htm`, `chris1.htm`, `email.htm` | Early email debate |
| `dwj/` | The author's personal pages |
| Other `*.pdf` | Papers cited by the articles |
| `search.html`, `search_index.json` | Browser-side search and its prebuilt index |

Volume 1 issue 1 is October 1996; each volume starts in October.

There are three home pages. `index.html` is the current one, `index.shtml` is
nearly the same, and `index.htm` is a much older version kept as history.

## Project shorthand in the commit history

- **SAGE**: this project. SAGE24, SAGE31 and so on appear to be numbered work rounds.
- **LNRB**: "Leave No Reference Behind", the effort to find a working link or
  PDF for every cited source.
- **Gate / Batch / row**: approval stages and items in worklists kept outside
  this repo. Their exact definitions are not recorded here.

## Fixed on 24 December 2026

- **Search** handles several words, and lists pages containing all of them first.
- **Home links** on 916 pages go to `index.html`; "Do-While Jones" bylines go to
  `dwj/index.htm`. `index.htm` and `index.shtml` themselves were left as they were.
- **106 of 153 lost pictures** were rebuilt from PDFs in this repo by
  `tools/restore_images.py`. `tools/restored_images.json` records the source of each.
  Three (`v19i12g1`, `v20i1g2`, `v21i5g3`) come from the paper the article cites,
  not the newsletter, so the original crop may have differed. `v21i5g2` is a black
  and white rendering because its colour table was lost.

## Known defects

1. **47 pictures are still missing**: the files are Wayback Machine pages with
   picture names. The owner has already searched the Wayback Machine, so do not
   repeat that. The owner holds originals of `v10i1g1.jpg` and `v10i1g2.jpg`. List
   the rest with:

       git ls-files -z | xargs -0 file --mime-type | grep -iE '\.(jpg|gif|png|pdf): *text/html'

   Parts of `v22i3g1`, `v22i4g2`, `v23i10g2`, `v23i11g2` and `v24i2g4` survive in
   cut-off PDFs, but the pictures are incomplete, so they were not used.
2. **Newsletter PDFs.** 13 do not open: 12-7, 18-9, 21-5, 21-8, 22-3, 22-4,
   23-7, 23-8, 23-9, 23-10, 23-11, 24-2, 26-1. 23-12 opens but is truncated.
   27 more are linked but absent, and accepted as missing: 15-8 to 15-12, 16-1,
   16-3, 17-4, 17-5, 17-6, 17-8 to 17-12, 18-1, 18-3, 19-6, 19-8, 19-10 to 19-12,
   20-1 to 20-3, 20-10, 21-2. The HTML articles for every issue are present.
3. **`v26i1n.htm` line 60**: a quoted abstract is crushed into a broken `<a>` tag
   and is invisible. The source is `zietsch-genomic-evidence-consistent-2021.pdf`.
   `v7i1f.htm` line 96 has a smaller case.
4. **`new.xml`** (the RSS feed) is a saved Wayback Machine page, not a feed.
5. **`berkman.som.pdf`** is a copy of `berkman-plutzer-2011.pdf`; the name
   suggests it should be the supplementary material.
6. Missing media: nine files in `music/` and `video/`, `dwj/LCSP.pdf`,
   `dwj/ACSP.pdf`, `HardRock.pdf`, `TreeDatabase.xls`, `v23i3.xls`, `v23i3xls.pdf`.
7. 23 email links lack `mailto:`. The addresses probably no longer work.
8. **On hold, do not guess:** in-page links with no matching target in `v5i6f`,
   `v8i1e`, `v17i2f`, `v20i5f`, `v20i6e`, `v21i10f`, `v26i1n` and `v26i2f`. The
   owner decides what each one meant.

## Traps

- Every damaged file above has been that way since the first commit, so git
  history holds no good copy. The newsletter PDFs have been used already; the
  owner's own files are the best remaining source.
- When downloading from the Wayback Machine, use the raw form
  (`/web/<timestamp>id_/<url>`) and check the file type and size afterwards.
  Several broken PDFs are exactly 1,048,576 bytes: downloads cut off at 1 MiB.
- After editing article text, `search_index.json` needs rebuilding. The script
  named in `search.html` (`build_search_index.py`) is **not in this repo**.
- `S0092867400803104.htm` is a saved publisher page. Its 13 broken references
  are expected.
- Do not swap a cited news story for a related paper. Match title, author,
  journal and year.
- A 403 or timeout on an external link does not prove it is dead; many
  publishers block automated checks.
