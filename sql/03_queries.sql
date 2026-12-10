-- 1. List all documents, newest first.
SELECT id, title, status, created_at
FROM documents
ORDER BY created_at DESC, id DESC;

-- 2. Show each document with the username of its creator.
SELECT documents.id, documents.title, users.username AS creator, documents.status
FROM documents
JOIN users ON users.id = documents.user_id
ORDER BY documents.title;

-- 3. Show each document with its category.
SELECT documents.title, categories.name AS category
FROM documents
JOIN categories ON categories.id = documents.category_id
ORDER BY categories.name, documents.title;

-- 4. Show every document and its tags; documents without tags are retained.
SELECT documents.title, COALESCE(string_agg(tags.name, ', ' ORDER BY tags.name), 'No tags') AS tags
FROM documents
LEFT JOIN document_tags ON document_tags.document_id = documents.id
LEFT JOIN tags ON tags.id = document_tags.tag_id
GROUP BY documents.id, documents.title
ORDER BY documents.title;

-- 5. Find documents in a category (change the category name as needed).
SELECT documents.title, documents.status
FROM documents
JOIN categories ON categories.id = documents.category_id
WHERE categories.name = 'Billing'
ORDER BY documents.title;

-- 6. Find documents carrying a tag (change the tag name as needed).
SELECT documents.title, documents.status
FROM documents
JOIN document_tags ON document_tags.document_id = documents.id
JOIN tags ON tags.id = document_tags.tag_id
WHERE tags.name = 'troubleshooting'
ORDER BY documents.title;

-- 7. Count documents per user, including users who have not written any.
SELECT users.username, COUNT(documents.id) AS document_count
FROM users
LEFT JOIN documents ON documents.user_id = users.id
GROUP BY users.id, users.username
ORDER BY document_count DESC, users.username;

-- 8. Count documents per category, including empty categories.
SELECT categories.name, COUNT(documents.id) AS document_count
FROM categories
LEFT JOIN documents ON documents.category_id = categories.id
GROUP BY categories.id, categories.name
ORDER BY document_count DESC, categories.name;

-- 9. List published documents with their creators and categories.
SELECT documents.title, users.username AS creator, categories.name AS category
FROM documents
JOIN users ON users.id = documents.user_id
JOIN categories ON categories.id = documents.category_id
WHERE documents.status = 'published'
ORDER BY documents.title;

-- 10. Find users who have not created any documents.
SELECT users.id, users.username, users.email
FROM users
LEFT JOIN documents ON documents.user_id = users.id
WHERE documents.id IS NULL
ORDER BY users.username;

-- 11. Count documents by publication status.
SELECT status, COUNT(*) AS document_count
FROM documents
GROUP BY status
ORDER BY status;

-- 12. Show recently updated documents with their category.
SELECT documents.title, categories.name AS category, documents.updated_at
FROM documents
JOIN categories ON categories.id = documents.category_id
ORDER BY documents.updated_at DESC
LIMIT 10;
