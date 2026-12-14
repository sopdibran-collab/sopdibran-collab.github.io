# AGENTS.md

## Cursor Cloud specific instructions

This repository is the static website of Sopjani-tech Sàrl (HVAC company in Romont, Switzerland; site language: French, fr-CH). There is no backend, no database and no package manager.

- **Single source of truth:** `build_site.py` (Python 3 standard library only) generates every HTML page, `css/main.css`, `js/main.js`, `sitemap.xml` and `robots.txt`. The committed HTML files are build output: never edit them by hand. Change `build_site.py`, then regenerate.
- **Build:** run `python3 build_site.py` from the repository root. It prints `Site generated successfully.` Regenerating updates the `<lastmod>` dates in `sitemap.xml` to today's date; this is expected. Running the script also creates an untracked `__pycache__/` directory: ignore it.
- **Preview:** run `python3 -m http.server 8000` from the repository root, then open `http://localhost:8000/`.
- **Checks:** there is no lint or test tooling. Closest check: `python3 -m py_compile build_site.py`, then a build that leaves no unexpected diff on a second run.
- **Contact form:** `FORM_ENDPOINT` in `build_site.py` is `https://formsubmit.co/ajax/info@sopjanitech.ch` (FormSubmit AJAX endpoint). The form posts there and redirects to `/merci/` on success. FormSubmit requires a one-time activation by e-mail confirmation on info@sopjanitech.ch; until it is done, sending fails and the visitor sees an error message asking them to call or e-mail. Test a real submission after any change to the form.
- **Copy rule (strict):** do not change any visible text, `<title>`, `<meta name="description">`, Open Graph or Twitter text, `alt` text, FAQ question or answer, or JSON-LD text unless Dibran Sopjani has validated a locked text for it. Never invent facts: no response time, no free quote, no brands, no certifications, no memberships, no laws or articles that Expert Métiers CH has not confirmed. Use "vous" and avoid "nous"; never use "on".
- **URLs:** do not change any URL, canonical, sitemap entry or redirect without an explicit request.
- **Hours:** the constant `HOURS` (working hours 7h00–17h00) stays unchanged until Dibran decides; emergency repair is announced only as « dépannage », with no availability or response-time promise (decision of 14.12.2026).
- **Deployment:** GitHub Pages (`CNAME` → `sopjanitech.ch`); generated files are committed directly. Do not merge a pull request without the Bi go.
