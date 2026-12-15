# Knowledge Base / Support Docs Database

Week 1 of a capstone project: a PostgreSQL database and small Python connection
check for a knowledge base. The database is created and queried with raw SQL;
this project does not use Django, Django models, or an ORM.

## Project architecture

```text
knowledge-base-api/
├── app/
│   └── db_connection.py       # Loads .env and tests a psycopg2 connection
├── diagrams/
│   └── erd.dbml               # Editable dbdiagram.io ERD source
├── sql/
│   ├── schema.sql             # Tables, keys, and constraints
│   ├── seed.sql               # Repeat-safe sample records
│   ├── queries.sql            # Five analytical SQL queries
│   ├── 01_create_tables.sql   # Compatibility schema script
│   ├── 02_insert_data.sql     # Compatibility seed script
│   ├── 03_queries.sql         # Compatibility query script
│   └── 04_indexes.sql         # Additional query-supporting indexes
├── .env.example               # Safe template; copy to .env locally
├── .gitignore                 # Excludes secrets and virtual environments
├── requirements.txt
└── README.md
```

`venv/` or `.venv/` is created locally and is not committed. The ERD source is
DBML: open `diagrams/erd.dbml` in [dbdiagram.io](https://dbdiagram.io/), then
export a PNG if an image is needed for a report.

## Objectives and technologies

- Design a normalized relational schema with primary/foreign keys and
  constraints.
- Implement database setup, sample data, queries, and indexes in raw SQL.
- Load PostgreSQL credentials from `.env` using `python-dotenv`.
- Verify a database connection with Python and `psycopg2`.

Technologies: PostgreSQL, SQL, Python 3, psycopg2, python-dotenv, Git, and
GitHub.

## Database design

| Table | Purpose |
| --- | --- |
| `users` | User identities and password-hash storage |
| `categories` | One named category for organizing each document |
| `documents` | Knowledge-base content and its author, category, and status |
| `tags` | Reusable labels for filtering related documents |
| `document_tags` | Join table linking documents to tags |

### Keys, relationships, and deletion rules

- Every table has a primary key; `document_tags` uses the pair
  `(document_id, tag_id)` as its composite primary key. A primary key uniquely
  identifies a row. The composite key also prevents attaching the same tag to
  the same document twice.
- `documents.user_id` references `users.id`: one user can create many
  documents (1:N). Deleting a user with documents is restricted so authored
  content is not accidentally lost.
- `documents.category_id` references `categories.id`: one category can contain
  many documents (1:N). Deleting a category in use is restricted.
- A document can have many tags, and a tag can belong to many documents (M:N).
  `document_tags` implements this relationship. Deleting a document or tag
  cascades only to its join-table rows, not to other documents or tags.
- Email and category/tag names are unique. Required values are `NOT NULL`;
  `CHECK` constraints reject blank names/titles and statuses outside `draft`,
  `published`, and `archived`. `DEFAULT` values supply identifiers, timestamps,
  and the initial `draft` status.
- `SERIAL` supplies integer identifiers using PostgreSQL sequences.
  `TIMESTAMPTZ` stores timestamps with timezone awareness.
- `updated_at` is initialized when a document is inserted. Raw SQL updates
  should set it to `CURRENT_TIMESTAMP`; a later application layer or trigger
  can automate that update policy.

The database has a NOT NULL category on each document. If "uncategorized"
content is a product requirement later, make `category_id` nullable deliberately
and document the behavior before applying a migration.

### ERD and DBML

The ERD source is [`diagrams/erd.dbml`](diagrams/erd.dbml). In dbdiagram.io it
shows each column and type, primary/unique keys, foreign keys, one-to-many
edges, and the many-to-many link through `document_tags`. A reference such as
`documents.user_id > users.id` means multiple documents can point to one user.

## SQL overview

Run the scripts in order:

1. `schema.sql` creates parent tables before dependent tables, then
   defines constraints and deletion behavior.
2. `seed.sql` adds five users, five categories, ten tags, twenty
   documents, and their tag links. Unique-key conflict handling and a
   `NOT EXISTS` check allow the sample data script to be rerun without adding
   duplicate seed rows.
3. `queries.sql` contains five analytical queries, including `GROUP BY` and
   `HAVING`.
4. `04_indexes.sql` adds indexes for foreign-key lookups, status filtering,
   reverse tag lookups, and recent-document ordering. Primary keys and unique
   constraints already create indexes, so those are not duplicated here.

The seed password strings are deliberately nonfunctional placeholders. They
are not real password hashes and must never be used for authentication.

### Understanding JOINs

A `JOIN` combines matching rows. For example, joining `documents.user_id` to
`users.id` returns a document together with its creator's username. A `LEFT
JOIN` preserves every row from its left-side table, even when there is no
match: the count queries therefore include users/categories with zero
documents, and the no-documents query checks for a `NULL` document ID.
Document tags require joining `documents` to `document_tags`, then to `tags`.

### Constraints and indexes

Constraints protect data no matter which client writes it. For example, the
status `CHECK` rejects a typo such as `publshed`, and a foreign key prevents a
document from referring to a missing user. An index is a lookup structure that
can speed up filtering, joining, or ordering, with extra storage and write
overhead. PostgreSQL automatically indexes primary and unique keys, but does
not automatically index the referencing foreign-key columns; the additional
indexes are selected for the query patterns shown here.

## Ubuntu/Linux installation

### 1. Install PostgreSQL and Python tools

```bash
sudo apt update
sudo apt install postgresql postgresql-contrib python3 python3-venv python3-pip
sudo systemctl enable --now postgresql
```

### 2. Create the database role and database

Open the PostgreSQL shell as its administrative system user:

```bash
sudo -u postgres psql
```

At the `psql` prompt, set a private password in place of `change-this-password`
and create a database owned by the application role:

```sql
CREATE ROLE kb_app WITH LOGIN PASSWORD 'change-this-password';
CREATE DATABASE knowledge_base OWNER kb_app;
\q
```

Use your own strong password and keep it only in the local `.env` file.

### 3. Create and activate a virtual environment

From the project directory:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

```bash
cp .env.example .env
```

Edit `.env` and set `DB_PASSWORD` to the password selected for `kb_app`.
Available settings are `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, and
`DB_PASSWORD`. `DB_HOST` defaults to `localhost` and `DB_PORT` defaults to
`5432`; the database name, user, and password are required.

The root `.gitignore` excludes `.env`, `venv/`, and `.venv/`. Do not commit
credentials. `.env.example` contains placeholders only.

### 5. Execute the SQL scripts

With PostgreSQL running, execute the scripts from the project root:

```bash
psql -h localhost -U kb_app -d knowledge_base -v ON_ERROR_STOP=1 -f sql/schema.sql
psql -h localhost -U kb_app -d knowledge_base -v ON_ERROR_STOP=1 -f sql/seed.sql
psql -h localhost -U kb_app -d knowledge_base -v ON_ERROR_STOP=1 -f sql/queries.sql
psql -h localhost -U kb_app -d knowledge_base -v ON_ERROR_STOP=1 -f sql/04_indexes.sql
```

`psql` prompts for the role password. The schema-creation and index scripts
are intended for a fresh database and should each be run once. The sample-data
script can be rerun safely. Query results appear in the terminal.

### 6. Test the Python connection

Run from the project root with the virtual environment active:

```bash
python -m app.db_connection
```

On success it prints `PostgreSQL connection successful.` Configuration and
connection errors are reported explicitly. The check runs `SELECT 1` and
closes its connection in a `finally` block.

## Git and GitHub

Initialize and inspect the repository, then create a GitHub repository and add
its URL as the remote:

```bash
git init -b main
git add .gitignore .env.example README.md requirements.txt app sql diagrams
git status --short
git commit -m "Build knowledge base database foundation"
git remote add origin https://github.com/YOUR-USER/knowledge-base-api.git
git push -u origin main
```

Check `git status` before committing and ensure `.env` and the virtual
environment are absent from the staged files.

## Scope note

This is the Week 1 database foundation only. Django models, REST endpoints,
authentication flows, and application-level authorization belong to later
capstone stages.
