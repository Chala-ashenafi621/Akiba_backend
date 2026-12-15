-- 1. Count documents created by each user.
SELECT users.username, COUNT(documents.id) AS document_count
FROM users
LEFT JOIN documents ON documents.user_id = users.id
GROUP BY users.id, users.username
ORDER BY document_count DESC, users.username;

-- 2. Count documents in each category.
SELECT categories.name, COUNT(documents.id) AS document_count
FROM categories
LEFT JOIN documents ON documents.category_id = categories.id
GROUP BY categories.id, categories.name
ORDER BY document_count DESC, categories.name;

-- 3. Which tags are used most frequently?
SELECT tags.name AS tag_name, COUNT(document_tags.document_id) AS document_count
FROM tags
LEFT JOIN document_tags ON document_tags.tag_id = tags.id
GROUP BY tags.id, tags.name
ORDER BY document_count DESC, tags.name;

-- 4. Which users have created more than three documents?
SELECT users.username, COUNT(documents.id) AS document_count
FROM users
JOIN documents ON documents.user_id = users.id
GROUP BY users.id, users.username
HAVING COUNT(documents.id) > 3
ORDER BY document_count DESC, users.username;

-- 5. How many documents are associated with each tag?
SELECT tags.name AS tag_name, COUNT(document_tags.document_id) AS document_count
FROM tags
LEFT JOIN document_tags ON document_tags.tag_id = tags.id
GROUP BY tags.id, tags.name
ORDER BY document_count DESC, tags.name;
