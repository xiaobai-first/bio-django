# Bioinformatics on Django

A Django application with sequence manipulation and statistics tools: reverse complement, GC content, consensus, base distribution, transcription, translation, Hamming distance, parametric Fibonacci, motif search, dominant-phenotype probability, FASTQ summary, FASTQ filtering, NanoQC, and NanoPlot. Stored sequences can be listed publicly; uploads require a signed-in user.

## Requirements

- Python 3.12 or newer
- pip

The app uses Django 5.2 LTS. SQLite is the default database. Set `DATABASE_URL` to use PostgreSQL.

## Local setup

```bash
git clone https://github.com/xiaobai-first/bio-django.git
cd bio-django
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Edit `.env` and set `SECRET_KEY` to a long random value. For local development you can leave `DEBUG=1`.

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/). Use the Theme control in the header to choose Teal, Paper, Slate, or Clay, and to set a custom accent color. The choice is saved in the browser.

`DEBUG` is off unless the environment sets it. `SECRET_KEY` must come from the environment. `ALLOWED_HOSTS` is a comma-separated list and defaults to `localhost,127.0.0.1`. Published hosts under `.apps.grok.bot` and the hosting provider suffix `.vercel.app` are also allowed. Do not commit `.env`.

## Tests

```bash
python manage.py test
```

The suite covers each tool's `process.py` functions and the main pages, including invalid input.

## Production notes

- Set `DEBUG=0` (or leave it unset), a unique `SECRET_KEY`, and the real hostnames in `ALLOWED_HOSTS`.
- Run `python manage.py collectstatic --noinput` and `python manage.py migrate`.
- `Procfile` starts gunicorn. Heroku also needs `runtime.txt` (Python 3.12) and the Postgres addon if you use `DATABASE_URL`.

## Tools

| Path | Tool |
|---|---|
| `/reversecomplement` | Reverse complement |
| `/computegc` | GC content |
| `/consensussequence` | Consensus sequence |
| `/basedistribution` | Base distribution |
| `/transcriber` | DNA to RNA transcription |
| `/translator` | Coding sequence translation |
| `/hammingdistance` | Hamming distance |
| `/paramfibo` | Parametric Fibonacci |
| `/parsemotif` | Motif search |
| `/probabilitydom` | Dominant phenotype probability |
| `/fastqsummary` | FASTQ summary |
| `/fastqfilter` | FASTQ filter |
| `/nanoqc` | NanoQC FASTQ quality control |
| `/nanoplot` | NanoPlot FASTQ plots and summary |

FASTQ Summary, FASTQ Filter, NanoQC, and NanoPlot accept pasted FASTQ and uploads named `.fastq`, `.fq`, `.txt`, `.fastq.gz`, or `.fq.gz`. Gzip-compressed uploads are decompressed before parsing. A file that is not valid gzip is rejected.
| `/db` | Sequence listing |
