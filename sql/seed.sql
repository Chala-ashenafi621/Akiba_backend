-- Seed users, categories, and tags. Unique values make these inserts repeat-safe.
INSERT INTO users (username, email, password_hash)
VALUES
    ('maya', 'maya@example.com', 'not-a-real-password-hash'),
    ('noah', 'noah@example.com', 'not-a-real-password-hash'),
    ('amina', 'amina@example.com', 'not-a-real-password-hash'),
    ('leo', 'leo@example.com', 'not-a-real-password-hash'),
    ('support_admin', 'admin@example.com', 'not-a-real-password-hash')
ON CONFLICT (email) DO NOTHING;

INSERT INTO categories (name, description)
VALUES
    ('Getting Started', 'Account setup and first steps for new customers.'),
    ('Billing', 'Subscriptions, invoices, and payment questions.'),
    ('Troubleshooting', 'Guides for diagnosing and resolving common problems.'),
    ('Account Security', 'Password, sign-in, and account protection guidance.'),
    ('Integrations', 'Connecting the knowledge base to other services.')
ON CONFLICT (name) DO NOTHING;

INSERT INTO tags (name)
VALUES
    ('accounts'),
    ('payments'),
    ('security'),
    ('setup'),
    ('mobile'),
    ('email'),
    ('troubleshooting'),
    ('integrations'),
    ('api'),
    ('django')
ON CONFLICT (name) DO NOTHING;

-- Seed 20 documents. The author/category lookups avoid assuming generated IDs,
-- and the NOT EXISTS check prevents duplicate sample documents on reruns.
INSERT INTO documents (title, content, user_id, category_id, status)
SELECT sample.title, sample.content, users.id, categories.id, sample.status
FROM (
    VALUES
        ('Create your first account',
         'Choose Sign up, enter your email address, and follow the verification link.',
         'maya', 'Getting Started', 'published'),
        ('Set up your profile',
         'Add a display name and review your notification preferences.',
         'noah', 'Getting Started', 'published'),
        ('Understand your monthly invoice',
         'Invoices list the subscription period, plan, taxes, and payment total.',
         'amina', 'Billing', 'published'),
        ('Update a payment method',
         'Open Billing settings and replace the saved card before the next renewal.',
         'maya', 'Billing', 'published'),
        ('Troubleshoot a failed payment',
         'Confirm the billing address, check with your bank, and retry the payment.',
         'leo', 'Troubleshooting', 'published'),
        ('Reset a forgotten password',
         'Request a password reset email and use its single-use link promptly.',
         'amina', 'Account Security', 'published'),
        ('Protect your account with two-step verification',
         'Enable two-step verification in Security settings and store recovery codes safely.',
         'noah', 'Account Security', 'draft'),
        ('Fix email verification problems',
         'Check spam folders, confirm the address, and request a new verification email.',
         'leo', 'Troubleshooting', 'published'),
        ('Connect a calendar integration',
         'Open Integrations, choose a calendar provider, and authorize access.',
         'maya', 'Integrations', 'draft'),
        ('Use the support app on mobile',
         'Sign in to the mobile app with the same account used on the web.',
         'amina', 'Getting Started', 'published'),
        ('Manage subscription renewal',
         'Review renewal dates and plan options on the Billing page.',
         'noah', 'Billing', 'archived'),
        ('Configure integration notifications',
         'Choose which integration events should create support notifications.',
         'leo', 'Integrations', 'draft'),
        ('Call the API with an access token',
         'Send the access token in the Authorization header and rotate credentials regularly.',
         'maya', 'Integrations', 'published'),
        ('Handle API rate limits',
         'When a request is rate limited, wait for the Retry-After period before retrying.',
         'leo', 'Troubleshooting', 'published'),
        ('Build a Django authentication flow',
         'Configure Django login, logout, and password reset views before adding custom forms.',
         'noah', 'Getting Started', 'published'),
        ('Secure Django session settings',
         'Use secure cookies and a strong secret key in production Django deployments.',
         'amina', 'Account Security', 'draft'),
        ('Write PostgreSQL JOIN queries',
         'Use INNER JOIN for matching rows and LEFT JOIN when rows without matches must remain.',
         'maya', 'Troubleshooting', 'published'),
        ('Tune slow PostgreSQL lookups',
         'Inspect query plans and add indexes only for measured, repeated access patterns.',
         'leo', 'Troubleshooting', 'draft'),
        ('Test API error responses',
         'Test invalid authentication, missing fields, and server failures in your API suite.',
         'noah', 'Troubleshooting', 'published'),
        ('Deploy Django behind a reverse proxy',
         'Configure allowed hosts, proxy headers, static files, and HTTPS redirect settings.',
         'amina', 'Integrations', 'draft')
) AS sample(title, content, username, category_name, status)
JOIN users ON users.username = sample.username
JOIN categories ON categories.name = sample.category_name
WHERE NOT EXISTS (
    SELECT 1
    FROM documents AS existing
    WHERE existing.title = sample.title
      AND existing.user_id = users.id
);

-- Resolve document/tag associations by their human-readable unique names.
INSERT INTO document_tags (document_id, tag_id)
SELECT documents.id, tags.id
FROM (
    VALUES
        ('Create your first account', 'accounts'),
        ('Create your first account', 'setup'),
        ('Set up your profile', 'accounts'),
        ('Understand your monthly invoice', 'payments'),
        ('Update a payment method', 'payments'),
        ('Troubleshoot a failed payment', 'payments'),
        ('Troubleshoot a failed payment', 'troubleshooting'),
        ('Reset a forgotten password', 'security'),
        ('Protect your account with two-step verification', 'security'),
        ('Fix email verification problems', 'email'),
        ('Fix email verification problems', 'troubleshooting'),
        ('Connect a calendar integration', 'integrations'),
        ('Use the support app on mobile', 'mobile'),
        ('Manage subscription renewal', 'payments'),
        ('Configure integration notifications', 'integrations'),
        ('Call the API with an access token', 'api'),
        ('Call the API with an access token', 'security'),
        ('Handle API rate limits', 'api'),
        ('Handle API rate limits', 'troubleshooting'),
        ('Build a Django authentication flow', 'django'),
        ('Build a Django authentication flow', 'security'),
        ('Secure Django session settings', 'django'),
        ('Secure Django session settings', 'security'),
        ('Write PostgreSQL JOIN queries', 'troubleshooting'),
        ('Tune slow PostgreSQL lookups', 'troubleshooting'),
        ('Test API error responses', 'api'),
        ('Test API error responses', 'troubleshooting'),
        ('Deploy Django behind a reverse proxy', 'django'),
        ('Deploy Django behind a reverse proxy', 'integrations')
) AS sample(document_title, tag_name)
JOIN documents ON documents.title = sample.document_title
JOIN tags ON tags.name = sample.tag_name
ON CONFLICT (document_id, tag_id) DO NOTHING;
