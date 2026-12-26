"""Management command to seed sample categories, tags, authors, and documents."""

from datetime import timedelta
import random

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone
from django.utils.text import slugify

from documents.models import Category, Document, Tag


SEED_CATEGORIES = [
    (
        'Getting Started',
        'Onboarding guides, environment setup walkthroughs, and foundational concepts.',
    ),
    (
        'Django Framework',
        'Models, views, templates, URL routing, middleware, and ORM best practices.',
    ),
    (
        'PostgreSQL Database',
        'Schema design, indexing strategies, query tuning, and backup workflows.',
    ),
    (
        'REST APIs',
        'API design conventions, serialization patterns, pagination, and versioning.',
    ),
    (
        'Security & Authentication',
        'Access control, secret management, CSRF protection, and secure coding standards.',
    ),
    (
        'Deployment & DevOps',
        'Linux servers, process managers, CI/CD pipelines, monitoring, and logging.',
    ),
]

SEED_TAGS = [
    'django',
    'python',
    'postgresql',
    'sql',
    'orm',
    'migrations',
    'admin',
    'performance',
    'security',
    'testing',
    'deployment',
    'beginner',
]

SAMPLE_AUTHOR_PROFILES = [
    ('seed_author_amina', 'Amina', 'Hassan', 'amina@example.com'),
    ('seed_author_david', 'David', 'Okafor', 'david@example.com'),
    ('seed_author_priya', 'Priya', 'Nair', 'priya@example.com'),
    ('seed_author_lucas', 'Lucas', 'Meyer', 'lucas@example.com'),
    ('seed_author_mei', 'Mei', 'Lin', 'mei@example.com'),
]

TITLE_TOPICS = {
    'Getting Started': [
        'Setting Up Your Local Django Workspace',
        'Virtual Environments on Ubuntu',
        'Understanding the Django Project Layout',
        'Managing Environment Variables Safely',
        'Quickstart Checklist for New Developers',
    ],
    'Django Framework': [
        'Django ORM Query Optimization Guide',
        'Building Reusable Django Templates',
        'Writing Clean Django Admin Configurations',
        'Working with Django Migrations Safely',
        'Understanding Django Middleware Flow',
    ],
    'PostgreSQL Database': [
        'Designing Normalized PostgreSQL Tables',
        'Indexing Foreign Keys in PostgreSQL',
        'Reading EXPLAIN ANALYZE Output',
        'Configuring PostgreSQL Roles and Permissions',
        'Handling Transactions and Deferrable Constraints',
    ],
    'REST APIs': [
        'Structuring Consistent API Error Responses',
        'Pagination Strategies for Large Datasets',
        'Filtering and Sorting Endpoints Cleanly',
        'Versioning Public Knowledge Base APIs',
        'Documenting API Contracts for Teams',
    ],
    'Security & Authentication': [
        'Protecting Secrets Outside Version Control',
        'Preventing SQL Injection with Django ORM',
        'Understanding CSRF and Session Security',
        'Role-Based Permissions Best Practices',
        'Auditing Dependencies in Python Projects',
    ],
    'Deployment & DevOps': [
        'Running Django Behind Gunicorn and Nginx',
        'Managing Static Files in Production',
        'Zero-Downtime Database Migration Habits',
        'Monitoring Application Logs and Alerts',
        'Automating Checks in CI Pipelines',
    ],
}

BODY_SNIPPETS = [
    (
        'This knowledge base article walks through practical steps used by backend '
        'engineers maintaining the kb_api service. Follow the checklist carefully '
        'and verify each change in a local development environment before rollout.'
    ),
    (
        'Key recommendations include keeping configuration in environment variables, '
        'measuring SQL query counts with Django tools, and verifying PostgreSQL '
        'indexes against realistic workloads.'
    ),
    (
        'Common pitfalls happen when related objects are accessed repeatedly inside '
        'loops without select_related or prefetch_related. Review query plans early '
        'to prevent performance regressions as the document catalog grows.'
    ),
    (
        'Always validate database schema changes with makemigrations and migrate, '
        'and keep automated tests covering core models, filters, and admin workflows.'
    ),
]


class Command(BaseCommand):
    help = (
        'Idempotently seed the database with sample categories, tags, '
        'and 1,000 knowledge base documents without deleting existing records.'
    )

    def add_arguments(self, parser):
        parser.add_argument(
            '--documents',
            type=int,
            default=1000,
            help='Target number of seeded documents to ensure exist (default: 1000).',
        )

    def handle(self, *args, **options):
        target_documents = options['documents']
        if target_documents < 1:
            self.stderr.write(self.style.ERROR('--documents must be a positive integer.'))
            return

        rng = random.Random(42)

        with transaction.atomic():
            categories, categories_created = self._seed_categories()
            tags, tags_created = self._seed_tags()
            authors, authors_created = self._resolve_authors()
            docs_created, tag_links_created = self._seed_documents(
                target_documents=target_documents,
                categories=categories,
                tags=tags,
                authors=authors,
                rng=rng,
            )

        self.stdout.write('')
        self.stdout.write(self.style.SUCCESS('Database seeding completed.'))
        self.stdout.write(
            f'  Categories: {len(categories)} total ({categories_created} created)'
        )
        self.stdout.write(
            f'  Tags:       {len(tags)} total ({tags_created} created)'
        )
        self.stdout.write(
            f'  Authors:    {len(authors)} available ({authors_created} sample created)'
        )
        self.stdout.write(
            f'  Documents:  {Document.objects.count()} total ({docs_created} created)'
        )
        self.stdout.write(
            f'  Tag links:  {Document.tags.through.objects.count()} total '
            f'({tag_links_created} created)'
        )

    def _seed_categories(self) -> tuple[list[Category], int]:
        existing = {cat.name: cat for cat in Category.objects.all()}
        to_create = [
            Category(name=name, description=description)
            for name, description in SEED_CATEGORIES
            if name not in existing
        ]
        if to_create:
            Category.objects.bulk_create(to_create, ignore_conflicts=True)
        all_seed_names = [name for name, _ in SEED_CATEGORIES]
        categories = list(Category.objects.filter(name__in=all_seed_names).order_by('name'))
        return categories, len(to_create)

    def _seed_tags(self) -> tuple[list[Tag], int]:
        existing = set(Tag.objects.values_list('name', flat=True))
        to_create = [Tag(name=name) for name in SEED_TAGS if name not in existing]
        if to_create:
            Tag.objects.bulk_create(to_create, ignore_conflicts=True)
        tags = list(Tag.objects.filter(name__in=SEED_TAGS).order_by('name'))
        return tags, len(to_create)

    def _resolve_authors(self) -> tuple[list, int]:
        User = get_user_model()
        existing_users = list(User.objects.order_by('id'))

        if len(existing_users) >= 5:
            return existing_users, 0

        if len(existing_users) > 0:
            self.stdout.write(
                self.style.WARNING(
                    f'Only {len(existing_users)} existing user(s) found in the database '
                    '(fewer than 5). Reusing existing users without creating new accounts.'
                )
            )
            return existing_users, 0

        # No users exist at all, and Document.author is a required ForeignKey.
        # Create 5 inactive sample authors with unusable passwords so no insecure
        # passwords are ever stored or used for login.
        created_count = 0
        sample_users = []
        for username, first_name, last_name, email in SAMPLE_AUTHOR_PROFILES:
            user = User(
                username=username,
                first_name=first_name,
                last_name=last_name,
                email=email,
                is_active=False,
            )
            user.set_unusable_password()
            sample_users.append(user)

        User.objects.bulk_create(sample_users, ignore_conflicts=True)
        created_count = User.objects.filter(
            username__in=[p[0] for p in SAMPLE_AUTHOR_PROFILES]
        ).count()
        self.stdout.write(
            self.style.WARNING(
                'No existing users were found in auth_user. Created 5 inactive sample '
                'author accounts with unusable passwords (cannot log in) so documents '
                'can satisfy the required author ForeignKey.'
            )
        )
        return list(User.objects.order_by('id')), created_count

    def _seed_documents(
        self,
        target_documents: int,
        categories: list[Category],
        tags: list[Tag],
        authors: list,
        rng: random.Random,
    ) -> tuple[int, int]:
        existing_slugs = set(Document.objects.values_list('slug', flat=True))
        now = timezone.now()

        docs_to_create: list[Document] = []
        planned_timestamps: dict[str, tuple] = {}
        planned_tag_ids: dict[str, list[int]] = {}
        tag_id_pool = [tag.id for tag in tags]

        for index in range(1, target_documents + 1):
            category = categories[(index - 1) % len(categories)]
            topics = TITLE_TOPICS[category.name]
            base_title = topics[(index // len(categories)) % len(topics)]
            title = f'{base_title} (Guide #{index:04d})'
            slug = slugify(f'{category.name}-{base_title}-{index:04d}')

            # Guarantee deterministic uniqueness across repeated runs.
            if slug in existing_slugs:
                continue

            author = authors[(index - 1) % len(authors)]
            is_published = rng.random() < 0.75
            # Ensure roughly 10% of documents have zero views for ORM practice.
            views = 0 if rng.random() < 0.10 else rng.randint(1, 2500)

            days_ago = rng.randint(0, 365)
            seconds_offset = rng.randint(0, 86399)
            created_at = now - timedelta(days=days_ago, seconds=seconds_offset)
            updated_at = min(now, created_at + timedelta(days=rng.randint(0, 30)))

            paragraphs = rng.sample(BODY_SNIPPETS, k=3)
            body = (
                f'Topic: {category.name}\n'
                f'Reference ID: KB-{index:04d}\n\n'
                + '\n\n'.join(paragraphs)
            )

            docs_to_create.append(
                Document(
                    title=title,
                    slug=slug,
                    body=body,
                    author=author,
                    category=category,
                    is_published=is_published,
                    views=views,
                )
            )
            planned_timestamps[slug] = (created_at, updated_at)
            planned_tag_ids[slug] = rng.sample(tag_id_pool, k=rng.randint(1, 4))

        if not docs_to_create:
            return 0, 0

        # Insert documents in batches for performance.
        Document.objects.bulk_create(docs_to_create, batch_size=500, ignore_conflicts=True)

        # Fetch persisted documents to apply varied created_at/updated_at values
        # (auto_now_add/auto_now override timestamps during INSERT) and M2M tags.
        created_docs = list(
            Document.objects.filter(slug__in=planned_timestamps.keys()).only('id', 'slug')
        )
        for doc in created_docs:
            created_at, updated_at = planned_timestamps[doc.slug]
            doc.created_at = created_at
            doc.updated_at = updated_at

        Document.objects.bulk_update(
            created_docs,
            fields=['created_at', 'updated_at'],
            batch_size=500,
        )

        # Bulk-insert ManyToMany tag relations via the auto-created through table.
        through_model = Document.tags.through
        through_rows = [
            through_model(document_id=doc.id, tag_id=tag_id)
            for doc in created_docs
            for tag_id in planned_tag_ids[doc.slug]
        ]
        through_model.objects.bulk_create(through_rows, batch_size=1000, ignore_conflicts=True)

        return len(created_docs), len(through_rows)
