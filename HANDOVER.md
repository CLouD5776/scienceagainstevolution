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
  www.scienceagainstevolution.com).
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
nearly the same, and `index.htm` is a much older version.

## Project shorthand in the commit history

- **SAGE**: this project. SAGE24, SAGE31 and so on appear to be numbered work rounds.
- **LNRB**: "Leave No Reference Behind", the effort to find a working link or
  PDF for every cited source.
- **Gate / Batch / row**: approval stages and items in worklists kept outside
  this repo. Their exact definitions are not recorded here.

## Known defects

Nothing below has been fixed yet. Suggested order:

1. **Search fails for two or more words.** The form sends spaces as `+`;
   `getParam` in `search.html` does not turn them back into spaces. Fix: replace
   `+` with a space before `decodeURIComponent`.
2. **153 image files are really HTML**, 151 of them Wayback Machine pages, across
   86 pages. 95 belong to issues whose newsletter PDF opens, and sampled PDFs
   (19-4, 20-5, 24-4, 25-7) did contain the missing figures. Recover with
   `pdfimages -png vol24-4.pdf out`, ignore the logo, and match each by eye.
   List the bad files:

       git ls-files -z | xargs -0 file --mime-type | grep -iE '\.(jpg|gif|png|pdf): *text/html'

3. **Newsletter PDFs.** 13 do not open: 12-7, 18-9, 21-5, 21-8, 22-3, 22-4,
   23-7, 23-8, 23-9, 23-10, 23-11, 24-2, 26-1. 23-12 opens but is truncated.
   27 more are linked but absent: 15-8 to 15-12, 16-1, 16-3, 17-4, 17-5, 17-6,
   17-8 to 17-12, 18-1, 18-3, 19-6, 19-8, 19-10 to 19-12, 20-1 to 20-3, 20-10,
   21-2. The HTML articles for every issue are present.
4. **86 "Do-While Jones" byline links 404**, because they point to `dwj` and that
   folder has no `index.html`. Fix: add `dwj/index.html` (and list it in the manifest).
5. **Home links go to the wrong page.** 457 pages link to the old `index.htm`,
   464 to `index.shtml`, and only one to `index.html`.
6. **`v26i1n.htm` line 60**: a quoted abstract is crushed into a broken `<a>` tag
   and is invisible. The source is `zietsch-genomic-evidence-consistent-2021.pdf`.
   `v7i1f.htm` line 96 has a smaller case.
7. **`new.xml`** (the RSS feed) is a saved Wayback Machine page, not a feed.
8. **`berkman.som.pdf`** is a copy of `berkman-plutzer-2011.pdf`; the name
   suggests it should be the supplementary material.
9. Missing media: nine files in `music/` and `video/`, `dwj/LCSP.pdf`,
   `dwj/ACSP.pdf`, `HardRock.pdf`, `TreeDatabase.xls`, `v23i3.xls`, `v23i3xls.pdf`.
10. 23 email links lack `mailto:`. The addresses may no longer work.

## Traps

- Every damaged file above has been that way since the first commit, so git
  history holds no good copy. Look in newsletter PDFs, the Wayback Machine or
  the owner's own files.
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
